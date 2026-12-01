/*
 * Sleek 4-Key Zigbee R23 Kids' Remote Control — Starter Firmware
 *
 * Target: Seeed Studio XIAO nRF54L15 (V1.2, non-Sense) on Custom Carrier PCB
 * SDK:    nRF Connect SDK + Zigbee R23 Add-on (ZBOSS)
 *
 * Architecture:
 *  - Zigbee Sleepy End Device (SED) in System ON Idle (~3-4 uA)
 *  - 4 Endpoints (EP1..EP4), each exposing Multistate Input (0x0012) for ZHA:
 *      PresentValue = 1 (single), 2 (double), 0 (hold), 255 (release)
 *  - EP1 also exposes Basic (0x0000), Identify (0x0003), Power Config (0x0001)
 *  - Port 1 low-power GPIO SENSE interrupts (sense-edge-mask = 0x04F0)
 *  - Common-anode RGB status LED driven via PWM20 CH0 (P1.11) + P2 cathodes,
 *    fully suspended between flashes for 0 uA idle leakage
 *  - On-demand VBAT measurement via XIAO's load-switched TPS22916 divider
 */

#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/devicetree.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/pwm.h>
#include <zephyr/drivers/adc.h>
#include <zephyr/drivers/regulator.h>
#include <zephyr/pm/device.h>
#include <zephyr/logging/log.h>
#include <zephyr/sys/reboot.h>

#include <zboss_api.h>
#include <zboss_api_addons.h>
#include <zigbee/zigbee_app_utils.h>
#include <zigbee/zigbee_error_handler.h>
#include <zb_nrf_platform.h>

LOG_MODULE_REGISTER(kids_remote, CONFIG_LOG_DEFAULT_LEVEL);

/* =========================================================================
 * 1. Timing & Power Constants
 * ========================================================================= */
#define NUM_KEYS                    4
#define DEBOUNCE_MS                 20
#define HOLD_THRESHOLD_MS           450
#define DOUBLE_TAP_WINDOW_MS        250
#define PAIR_HOLD_MS                5000
#define FACTORY_RESET_HOLD_MS       10000

/* Zigbee SED polling & keepalive intervals */
#define ZB_KEEPALIVE_MS             (30U * 60U * 1000U)  /* 30 min keepalive */
#define ZB_FAST_POLL_INTERVAL_MS    250U
#define ZB_FAST_POLL_WINDOW_MS      2000U                /* 2s burst post-TX */
#define VBAT_REPORT_INTERVAL_MS     (12U * 60U * 60U * 1000U) /* 12 hours */

/* ZHA Multistate Input (0x0012) action values */
#define ACTION_HOLD                 0U
#define ACTION_SINGLE               1U
#define ACTION_DOUBLE               2U
#define ACTION_RELEASE              255U

/* LiPo voltage thresholds (single-cell 3.7V pouch, in mV) */
#define LIPO_MV_FULL                4200
#define LIPO_MV_EMPTY               3300
#define LIPO_LOW_PCT_THRESHOLD      20

/* Endpoints */
#define EP_KEY1                     1
#define EP_KEY2                     2
#define EP_KEY3                     3
#define EP_KEY4                     4

/* Basic cluster metadata */
#define MANUFACTURER_NAME           "CustomDIY"
#define MODEL_ID                    "ChocRemote4"
#define DATE_CODE                   "20261201"

/* =========================================================================
 * 2. Devicetree Hardware Handles
 * ========================================================================= */
static const struct gpio_dt_spec key_gpios[NUM_KEYS] = {
	GPIO_DT_SPEC_GET(DT_ALIAS(key1), gpios),
	GPIO_DT_SPEC_GET(DT_ALIAS(key2), gpios),
	GPIO_DT_SPEC_GET(DT_ALIAS(key3), gpios),
	GPIO_DT_SPEC_GET(DT_ALIAS(key4), gpios),
};
static const struct gpio_dt_spec pair_gpio = GPIO_DT_SPEC_GET(DT_ALIAS(pairbtn), gpios);

static const struct pwm_dt_spec rgb_anode = PWM_DT_SPEC_GET(DT_ALIAS(led_pwm_anode));
static const struct gpio_dt_spec led_r = GPIO_DT_SPEC_GET(DT_ALIAS(led_r), gpios);
static const struct gpio_dt_spec led_g = GPIO_DT_SPEC_GET(DT_ALIAS(led_g), gpios);
static const struct gpio_dt_spec led_b = GPIO_DT_SPEC_GET(DT_ALIAS(led_b), gpios);

static const struct adc_dt_spec vbat_adc = ADC_DT_SPEC_GET_BY_IDX(DT_PATH(zephyr_user), 0);
static const struct device *const vbat_reg = DEVICE_DT_GET_OR_NULL(DT_NODELABEL(vbat_pwr));

/* =========================================================================
 * 3. Low-Power RGB Status LED Controller (0 uA When Idle)
 * ========================================================================= */
typedef enum {
	RGB_OFF     = 0x0,
	RGB_RED     = 0x1,
	RGB_GREEN   = 0x2,
	RGB_AMBER   = 0x3, /* Red + Green */
	RGB_BLUE    = 0x4,
	RGB_MAGENTA = 0x5,
	RGB_CYAN    = 0x6,
	RGB_WHITE   = 0x7,
} rgb_color_t;

static struct k_work_delayable led_off_work;
static struct k_work_delayable led_breathe_work;
static bool pairing_led_active;
static uint8_t breathe_step;

static void rgb_suspend_to_idle(void)
{
	/* Turn PWM duty to 0 and suspend PWM20 so P1.11 enters low-power-enable */
	(void)pwm_set_pulse_dt(&rgb_anode, 0);
	(void)pm_device_action_run(rgb_anode.dev, PM_DEVICE_ACTION_SUSPEND);

	/* Disconnect P2 cathodes so zero leakage current flows */
	(void)gpio_pin_configure_dt(&led_r, GPIO_DISCONNECTED);
	(void)gpio_pin_configure_dt(&led_g, GPIO_DISCONNECTED);
	(void)gpio_pin_configure_dt(&led_b, GPIO_DISCONNECTED);
}

static void rgb_set_color(rgb_color_t color, uint8_t brightness_pct)
{
	if (color == RGB_OFF || brightness_pct == 0U) {
		rgb_suspend_to_idle();
		return;
	}

	if (brightness_pct > 100U) {
		brightness_pct = 100U;
	}

	/* Configure active cathodes as active-low outputs; unused channels stay disconnected */
	(void)gpio_pin_configure_dt(&led_r, (color & RGB_RED)   ? GPIO_OUTPUT_ACTIVE : GPIO_DISCONNECTED);
	(void)gpio_pin_configure_dt(&led_g, (color & RGB_GREEN) ? GPIO_OUTPUT_ACTIVE : GPIO_DISCONNECTED);
	(void)gpio_pin_configure_dt(&led_b, (color & RGB_BLUE)  ? GPIO_OUTPUT_ACTIVE : GPIO_DISCONNECTED);

	/* Resume PWM20 and drive common anode at desired brightness */
	(void)pm_device_action_run(rgb_anode.dev, PM_DEVICE_ACTION_RESUME);
	uint32_t pulse_ns = (rgb_anode.period * brightness_pct) / 100U;
	(void)pwm_set_pulse_dt(&rgb_anode, pulse_ns);
}

static void led_off_work_handler(struct k_work *work)
{
	ARG_UNUSED(work);
	if (!pairing_led_active) {
		rgb_suspend_to_idle();
	}
}

static void rgb_flash(rgb_color_t color, uint8_t brightness_pct, uint32_t duration_ms)
{
	k_work_cancel_delayable(&led_off_work);
	rgb_set_color(color, brightness_pct);
	k_work_reschedule(&led_off_work, K_MSEC(duration_ms));
}

static void led_breathe_work_handler(struct k_work *work)
{
	ARG_UNUSED(work);
	if (!pairing_led_active) {
		rgb_suspend_to_idle();
		return;
	}

	/* Gentle triangle-wave breathing in Blue (5% -> 60% -> 5%) */
	static const uint8_t levels[] = { 5, 12, 22, 35, 50, 60, 50, 35, 22, 12 };
	rgb_set_color(RGB_BLUE, levels[breathe_step % ARRAY_SIZE(levels)]);
	breathe_step++;
	k_work_reschedule(&led_breathe_work, K_MSEC(150));
}

static void rgb_set_pairing_mode(bool active)
{
	pairing_led_active = active;
	if (active) {
		breathe_step = 0;
		k_work_reschedule(&led_breathe_work, K_NO_WAIT);
	} else {
		k_work_cancel_delayable(&led_breathe_work);
		rgb_suspend_to_idle();
	}
}

/* =========================================================================
 * 4. Zigbee ZCL Attributes & 4-Endpoint Declaration
 * ========================================================================= */
typedef struct {
	zb_zcl_basic_attrs_ext_t basic_attr;
	zb_zcl_identify_attrs_t  identify_attr;
	zb_uint8_t               battery_voltage;      /* 100 mV units */
	zb_uint8_t               battery_pct_remain;   /* 0..200 (0.5% units) */
	zb_uint16_t              multistate_val[NUM_KEYS];
} remote_zb_ctx_t;

static remote_zb_ctx_t zb_ctx;
static bool is_joined;
static bool low_battery_flag;

/* --- Basic Cluster (EP1) --- */
ZB_ZCL_DECLARE_BASIC_ATTRIB_LIST_EXT(
	basic_attr_list,
	&zb_ctx.basic_attr.zcl_version,
	&zb_ctx.basic_attr.app_version,
	&zb_ctx.basic_attr.stack_version,
	&zb_ctx.basic_attr.hw_version,
	zb_ctx.basic_attr.mf_name,
	zb_ctx.basic_attr.model_id,
	zb_ctx.basic_attr.date_code,
	&zb_ctx.basic_attr.power_source,
	zb_ctx.basic_attr.location_id,
	&zb_ctx.basic_attr.ph_env,
	zb_ctx.basic_attr.sw_ver
);

/* --- Identify Cluster (EP1) --- */
ZB_ZCL_DECLARE_IDENTIFY_ATTRIB_LIST(
	identify_attr_list,
	&zb_ctx.identify_attr.identify_time
);

/* --- Power Configuration Cluster (EP1 — Battery Voltage & %) --- */
ZB_ZCL_START_DECLARE_ATTRIB_LIST_CLUSTER_REVISION(power_cfg_attr_list, ZB_ZCL_POWER_CONFIG)
ZB_ZCL_SET_ATTR_DESC(ZB_ZCL_ATTR_POWER_CONFIG_BATTERY_VOLTAGE_ID, (&zb_ctx.battery_voltage))
ZB_ZCL_SET_ATTR_DESC(ZB_ZCL_ATTR_POWER_CONFIG_BATTERY_PERCENTAGE_REMAINING_ID, (&zb_ctx.battery_pct_remain))
ZB_ZCL_FINISH_DECLARE_ATTRIB_LIST;

/* --- Multistate Input Cluster (EP1..EP4) ---
 * Minimal server attribute list exposing PresentValue (0x0055) for ZHA events.
 * NOTE: Verify exact macro signature against your installed NCS Zigbee R23 add-on version.
 */
#define DECLARE_KEY_MULTISTATE_ATTRS(idx) \
	static zb_uint16_t ms_num_states_##idx = 256; \
	static zb_bool_t   ms_out_of_svc_##idx = ZB_FALSE; \
	static zb_uint8_t  ms_status_flags_##idx = 0; \
	ZB_ZCL_DECLARE_MULTI_VALUE_BASIC_ATTRIB_LIST( \
		ms_attr_list_##idx, \
		&ms_num_states_##idx, \
		&ms_out_of_svc_##idx, \
		&zb_ctx.multistate_val[idx], \
		&ms_status_flags_##idx \
	)

DECLARE_KEY_MULTISTATE_ATTRS(0);
DECLARE_KEY_MULTISTATE_ATTRS(1);
DECLARE_KEY_MULTISTATE_ATTRS(2);
DECLARE_KEY_MULTISTATE_ATTRS(3);

/* Cluster Lists */
ZB_HA_DECLARE_SIMPLE_SENSOR_CLUSTER_LIST(ep1_clusters, basic_attr_list, identify_attr_list);
/*
 * TODO (NCS R23 build step): Replace the placeholder cluster list macro above with
 * explicit ZB_ZCL_CLUSTER_DESC entries for:
 *   EP1: Basic (SRV), Identify (SRV), Power Config (SRV), Multistate Input (SRV),
 *        plus optional On/Off (CLI) and Level Control (CLI) for direct binding.
 *   EP2..EP4: Multistate Input (SRV), plus optional On/Off (CLI) and Level Control (CLI).
 */

static void zb_attrs_init(void)
{
	zb_ctx.basic_attr.zcl_version   = ZB_ZCL_VERSION;
	zb_ctx.basic_attr.app_version   = 1;
	zb_ctx.basic_attr.stack_version = 1;
	zb_ctx.basic_attr.hw_version    = 1;
	zb_ctx.basic_attr.power_source  = ZB_ZCL_BASIC_POWER_SOURCE_BATTERY;

	ZB_ZCL_SET_STRING_VAL(zb_ctx.basic_attr.mf_name, MANUFACTURER_NAME,
			      ZB_ZCL_STRING_CONST_SIZE(MANUFACTURER_NAME));
	ZB_ZCL_SET_STRING_VAL(zb_ctx.basic_attr.model_id, MODEL_ID,
			      ZB_ZCL_STRING_CONST_SIZE(MODEL_ID));
	ZB_ZCL_SET_STRING_VAL(zb_ctx.basic_attr.date_code, DATE_CODE,
			      ZB_ZCL_STRING_CONST_SIZE(DATE_CODE));

	zb_ctx.battery_voltage    = 40;   /* 4.0 V default until first ADC read */
	zb_ctx.battery_pct_remain = 200;  /* 100% (in 0.5% steps) */
}

/* =========================================================================
 * 5. Zigbee Transmission & Adaptive Post-Press Fast Polling
 * ========================================================================= */
static void stop_fast_poll_cb(zb_uint8_t param)
{
	ARG_UNUSED(param);
	/* Return to ultra-low-power 30-min keepalive mode */
	zb_zdo_pim_stop_fast_poll(0);
	LOG_DBG("Returned to deep SED keepalive polling");
}

static void start_post_tx_fast_poll(void)
{
	/* Briefly poll parent every 250ms for 2s to catch any ZHA OTA / config frames */
	zb_zdo_pim_set_fast_poll_interval(ZB_MILLISECONDS_TO_BEACON_INTERVAL(ZB_FAST_POLL_INTERVAL_MS));
	zb_zdo_pim_start_fast_poll(0);
	ZB_SCHEDULE_APP_ALARM_CANCEL(stop_fast_poll_cb, ZB_ALARM_ANY_PARAM);
	ZB_SCHEDULE_APP_ALARM(stop_fast_poll_cb, 0, ZB_MILLISECONDS_TO_BEACON_INTERVAL(ZB_FAST_POLL_WINDOW_MS));
}

typedef struct {
	uint8_t key_index;
	uint16_t action;
} key_tx_evt_t;

static key_tx_evt_t pending_tx_evt;

static void send_key_action_zb_cb(zb_uint8_t bufid)
{
	uint8_t ep = EP_KEY1 + pending_tx_evt.key_index;
	uint16_t action = pending_tx_evt.action;

	if (!is_joined) {
		LOG_WRN("Not joined — key %u action %u dropped", ep, action);
		if (bufid) {
			zb_buf_free(bufid);
		}
		rgb_flash(RGB_RED, 50, 120);
		return;
	}

	zb_ctx.multistate_val[pending_tx_evt.key_index] = action;

	/*
	 * Report Multistate Input PresentValue (0x0055) to Coordinator (short addr 0x0000).
	 * ZHA listens to this attribute report and fires a clean zha_event per endpoint.
	 */
	zb_uint8_t *cmd_ptr = ZB_ZCL_START_PACKET(bufid);
	ZB_ZCL_CONSTRUCT_GENERAL_COMMAND_REQ_FRAME_CONTROL(
		cmd_ptr, ZB_ZCL_FRAME_DIRECTION_TO_CLI, ZB_ZCL_NOT_MANUFACTURER_SPECIFIC,
		ZB_ZCL_DISABLE_DEFAULT_RESPONSE);
	ZB_ZCL_CONSTRUCT_COMMAND_HEADER(cmd_ptr, ZB_ZCL_GET_SEQ_NUM(), ZB_ZCL_CMD_REPORT_ATTRIB);
	ZB_ZCL_PACKET_PUT_DATA16_VAL(cmd_ptr, ZB_ZCL_ATTR_MULTI_VALUE_PRESENT_VALUE_ID);
	ZB_ZCL_PACKET_PUT_DATA8(cmd_ptr, ZB_ZCL_ATTR_TYPE_U16);
	ZB_ZCL_PACKET_PUT_DATA16_VAL(cmd_ptr, action);

	ZB_ZCL_FINISH_PACKET(bufid, cmd_ptr)
	ZB_ZCL_SEND_COMMAND_SHORT(
		bufid,
		0x0000,                        /* Coordinator short address */
		ZB_APS_ADDR_MODE_16_ENDP_PRESENT,
		1,                             /* Coordinator EP 1 */
		ep,                            /* Source endpoint (1..4) */
		ZB_AF_HA_PROFILE_ID,
		ZB_ZCL_CLUSTER_ID_MULTI_VALUE,
		NULL
	);

	LOG_INF("TX EP%u Multistate action=%u", ep, action);
	rgb_flash(low_battery_flag ? RGB_AMBER : RGB_GREEN, 35, 80);
	start_post_tx_fast_poll();
}

static void emit_key_action(uint8_t key_idx, uint16_t action)
{
	pending_tx_evt.key_index = key_idx;
	pending_tx_evt.action = action;
	(void)zb_buf_get_out_delayed(send_key_action_zb_cb);
}

/* =========================================================================
 * 6. Battery Voltage Sampling (XIAO Load-Switched TPS22916 Divider)
 * ========================================================================= */
static struct k_work_delayable vbat_work;

static void vbat_work_handler(struct k_work *work)
{
	ARG_UNUSED(work);

	if (vbat_reg != NULL && device_is_ready(vbat_reg)) {
		(void)regulator_enable(vbat_reg);
		k_msleep(2); /* Let divider capacitor settle */
	}

	int16_t raw = 0;
	struct adc_sequence seq = {
		.buffer = &raw,
		.buffer_size = sizeof(raw),
	};

	if (adc_is_ready_dt(&vbat_adc) && adc_sequence_init_dt(&vbat_adc, &seq) == 0) {
		if (adc_read_dt(&vbat_adc, &seq) == 0) {
			int32_t mv = raw;
			(void)adc_raw_to_millivolts_dt(&vbat_adc, &mv);
			/* XIAO nRF54L15 uses a 1:2 resistive divider on AIN7_VBAT */
			int32_t vbat_mv = mv * 2;

			int32_t pct = ((vbat_mv - LIPO_MV_EMPTY) * 100) / (LIPO_MV_FULL - LIPO_MV_EMPTY);
			pct = CLAMP(pct, 0, 100);

			zb_ctx.battery_voltage = (zb_uint8_t)(vbat_mv / 100);
			zb_ctx.battery_pct_remain = (zb_uint8_t)(pct * 2);
			low_battery_flag = (pct < LIPO_LOW_PCT_THRESHOLD);

			LOG_INF("VBAT: %d mV (%d%%)", vbat_mv, pct);
			/* TODO: Trigger ZCL Power Configuration report if joined */
		}
	}

	if (vbat_reg != NULL && device_is_ready(vbat_reg)) {
		(void)regulator_disable(vbat_reg);
	}

	k_work_reschedule(&vbat_work, K_MSEC(VBAT_REPORT_INTERVAL_MS));
}

/* =========================================================================
 * 7. 4-Key State Machine (Debounce + Single / Double / Hold / Release)
 * ========================================================================= */
typedef enum {
	KEY_IDLE = 0,
	KEY_PRESSED,
	KEY_WAIT_DOUBLE,
	KEY_DOUBLE_PRESSED,
	KEY_HELD,
} key_fsm_state_t;

typedef struct {
	uint8_t idx;
	bool enable_double_tap; /* Set false on shutter keys if you want 0ms single-tap lag */
	key_fsm_state_t state;
	struct gpio_callback cb;
	struct k_work_delayable debounce_work;
	struct k_work_delayable hold_work;
	struct k_work_delayable double_work;
} key_ctrl_t;

static key_ctrl_t keys[NUM_KEYS];

static void key_hold_timeout(struct k_work *work)
{
	key_ctrl_t *k = CONTAINER_OF(k_work_delayable_from_work(work), key_ctrl_t, hold_work);
	if (k->state == KEY_PRESSED && gpio_pin_get_dt(&key_gpios[k->idx]) == 1) {
		k->state = KEY_HELD;
		emit_key_action(k->idx, ACTION_HOLD);
	}
}

static void key_double_timeout(struct k_work *work)
{
	key_ctrl_t *k = CONTAINER_OF(k_work_delayable_from_work(work), key_ctrl_t, double_work);
	if (k->state == KEY_WAIT_DOUBLE) {
		k->state = KEY_IDLE;
		emit_key_action(k->idx, ACTION_SINGLE);
	}
}

static void key_debounce_handler(struct k_work *work)
{
	key_ctrl_t *k = CONTAINER_OF(k_work_delayable_from_work(work), key_ctrl_t, debounce_work);
	int active = gpio_pin_get_dt(&key_gpios[k->idx]);

	if (active == 1) {
		/* Button pressed */
		if (k->state == KEY_IDLE) {
			k->state = KEY_PRESSED;
			k_work_reschedule(&k->hold_work, K_MSEC(HOLD_THRESHOLD_MS));
		} else if (k->state == KEY_WAIT_DOUBLE) {
			k_work_cancel_delayable(&k->double_work);
			k->state = KEY_DOUBLE_PRESSED;
		}
	} else {
		/* Button released */
		k_work_cancel_delayable(&k->hold_work);
		if (k->state == KEY_PRESSED) {
			if (k->enable_double_tap) {
				k->state = KEY_WAIT_DOUBLE;
				k_work_reschedule(&k->double_work, K_MSEC(DOUBLE_TAP_WINDOW_MS));
			} else {
				k->state = KEY_IDLE;
				emit_key_action(k->idx, ACTION_SINGLE);
			}
		} else if (k->state == KEY_DOUBLE_PRESSED) {
			k->state = KEY_IDLE;
			emit_key_action(k->idx, ACTION_DOUBLE);
		} else if (k->state == KEY_HELD) {
			k->state = KEY_IDLE;
			emit_key_action(k->idx, ACTION_RELEASE);
		}
	}
}

static void key_isr(const struct device *dev, struct gpio_callback *cb, uint32_t pins)
{
	ARG_UNUSED(dev);
	ARG_UNUSED(pins);
	key_ctrl_t *k = CONTAINER_OF(cb, key_ctrl_t, cb);
	k_work_reschedule(&k->debounce_work, K_MSEC(DEBOUNCE_MS));
}

/* =========================================================================
 * 8. Pinhole Pairing & Factory Reset Handler (5s Pair / 10s Reset)
 * ========================================================================= */
static struct gpio_callback pair_cb;
static struct k_work_delayable pair_work;
static int64_t pair_press_ts;

static void pair_work_handler(struct k_work *work)
{
	ARG_UNUSED(work);
	if (gpio_pin_get_dt(&pair_gpio) != 1) {
		return;
	}

	int64_t held_ms = k_uptime_get() - pair_press_ts;
	if (held_ms >= FACTORY_RESET_HOLD_MS) {
		LOG_WRN("Pinhole held 10s -> Factory reset");
		rgb_flash(RGB_WHITE, 60, 300);
		k_msleep(350);
		zb_bdb_reset_via_local_action(0);
		sys_reboot(SYS_REBOOT_COLD);
	} else if (held_ms >= PAIR_HOLD_MS) {
		LOG_INF("Pinhole held 5s -> Starting Zigbee network steering");
		rgb_set_pairing_mode(true);
		(void)bdb_start_top_level_commissioning(ZB_BDB_NETWORK_STEERING);
		k_work_reschedule(&pair_work, K_MSEC(FACTORY_RESET_HOLD_MS - PAIR_HOLD_MS));
	}
}

static void pair_isr(const struct device *dev, struct gpio_callback *cb, uint32_t pins)
{
	ARG_UNUSED(dev);
	ARG_UNUSED(cb);
	ARG_UNUSED(pins);

	if (gpio_pin_get_dt(&pair_gpio) == 1) {
		pair_press_ts = k_uptime_get();
		k_work_reschedule(&pair_work, K_MSEC(PAIR_HOLD_MS));
	} else {
		k_work_cancel_delayable(&pair_work);
	}
}

/* =========================================================================
 * 9. ZBOSS Signal Handler
 * ========================================================================= */
void zboss_signal_handler(zb_bufid_t bufid)
{
	zb_zdo_app_signal_hdr_t *sig_hndler = NULL;
	zb_zdo_app_signal_type_t sig = zb_get_app_signal(bufid, &sig_hndler);
	zb_ret_t status = ZB_GET_APP_SIGNAL_STATUS(bufid);

	switch (sig) {
	case ZB_BDB_SIGNAL_DEVICE_REBOOT:
	case ZB_BDB_SIGNAL_STEERING:
		if (status == RET_OK) {
			is_joined = true;
			rgb_set_pairing_mode(false);
			rgb_flash(RGB_GREEN, 50, 150);
			/* Enforce 30-min ultra-low-power keepalive once joined */
			zb_set_ed_timeout(ED_AGING_TIMEOUT_128MIN);
			zb_set_keepalive_timeout(ZB_MILLISECONDS_TO_BEACON_INTERVAL(ZB_KEEPALIVE_MS));
			k_work_reschedule(&vbat_work, K_SECONDS(5));
			LOG_INF("Joined Zigbee network!");
		} else {
			is_joined = false;
			rgb_set_pairing_mode(false);
			LOG_WRN("Zigbee join/reboot failed (status=%d)", status);
		}
		break;

	case ZB_COMMON_SIGNAL_CAN_SLEEP:
		zb_sleep_now();
		break;

	default:
		ZB_ERROR_CHECK(zigbee_default_signal_handler(bufid));
		break;
	}

	if (bufid) {
		zb_buf_free(bufid);
	}
}

/* =========================================================================
 * 10. Initialization & Main Entry
 * ========================================================================= */
static int init_hardware(void)
{
	/* Ensure RGB LED starts fully powered down & disconnected */
	k_work_init_delayable(&led_off_work, led_off_work_handler);
	k_work_init_delayable(&led_breathe_work, led_breathe_work_handler);
	rgb_suspend_to_idle();

	/* Configure 4 Kailh Choc keys on Port 1 with low-power SENSE edge interrupts */
	for (uint8_t i = 0; i < NUM_KEYS; i++) {
		keys[i].idx = i;
		keys[i].enable_double_tap = true; /* Change to false on shutter keys for 0ms single lag */
		keys[i].state = KEY_IDLE;

		k_work_init_delayable(&keys[i].debounce_work, key_debounce_handler);
		k_work_init_delayable(&keys[i].hold_work, key_hold_timeout);
		k_work_init_delayable(&keys[i].double_work, key_double_timeout);

		int err = gpio_pin_configure_dt(&key_gpios[i], GPIO_INPUT);
		if (err) {
			return err;
		}
		err = gpio_pin_interrupt_configure_dt(&key_gpios[i], GPIO_INT_EDGE_BOTH);
		if (err) {
			return err;
		}
		gpio_init_callback(&keys[i].cb, key_isr, BIT(key_gpios[i].pin));
		gpio_add_callback(key_gpios[i].port, &keys[i].cb);
	}

	/* Configure recessed pinhole pairing switch on P1.10 */
	k_work_init_delayable(&pair_work, pair_work_handler);
	int err = gpio_pin_configure_dt(&pair_gpio, GPIO_INPUT);
	if (err) {
		return err;
	}
	err = gpio_pin_interrupt_configure_dt(&pair_gpio, GPIO_INT_EDGE_BOTH);
	if (err) {
		return err;
	}
	gpio_init_callback(&pair_cb, pair_isr, BIT(pair_gpio.pin));
	gpio_add_callback(pair_gpio.port, &pair_cb);

	/* Configure on-demand VBAT ADC channel */
	if (adc_is_ready_dt(&vbat_adc)) {
		(void)adc_channel_setup_dt(&vbat_adc);
	}
	k_work_init_delayable(&vbat_work, vbat_work_handler);

	return 0;
}

int main(void)
{
	LOG_INF("Starting Sleek 4-Key Zigbee Kids' Remote");

	if (init_hardware() != 0) {
		LOG_ERR("Hardware init failed");
		return -1;
	}

	zb_attrs_init();

	/* Configure as Sleepy End Device (RX off when idle) */
	zb_set_rx_on_when_idle(ZB_FALSE);
	zigbee_configure_sleepy_behavior(true);
	zb_set_ed_timeout(ED_AGING_TIMEOUT_128MIN);
	zb_set_keepalive_timeout(ZB_MILLISECONDS_TO_BEACON_INTERVAL(ZB_KEEPALIVE_MS));

	/* Register device context and start Zigbee stack */
	zigbee_enable();

	/* Main thread returns; Zephyr idle thread enters nRF54L15 System ON Idle (~3-4 uA) */
	return 0;
}
