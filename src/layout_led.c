// SPDX-License-Identifier: MIT
#include <zephyr/kernel.h>
#include <zmk/event_manager.h>
#include <zmk/events/layer_state_changed.h>
#include <zmk/keymap.h>

// zmk-rgbled-widget v0.3 has no public one-shot color API. Use its existing
// queue so connection, battery and layer notifications share one LED writer.
extern struct k_msgq led_msgq;
struct layout_blink {
    uint8_t color;
    uint16_t duration_ms;
    uint16_t sleep_ms;
};

static void report_layout(struct k_work *work) {
    static bool was_mac;
    bool mac = zmk_keymap_layer_active(1);
    if (mac == was_mac) {
        return;
    }
    was_mac = mac;
    const struct layout_blink blue = {.color = BIT(2), .duration_ms = 150};
    struct k_msgq_attrs attrs;
    k_msgq_get_attrs(&led_msgq, &attrs);
    if (attrs.msg_size == sizeof(blue)) {
        k_msgq_put(&led_msgq, &blue, K_NO_WAIT);
    }
}

static K_WORK_DELAYABLE_DEFINE(layout_notice, report_layout);

static int layout_changed(const zmk_event_t *event) {
    const struct zmk_layer_state_changed *ev = as_zmk_layer_state_changed(event);
    if (ev && ev->layer == 1) {
        // &to first clears non-base layers, even when reselecting Mac.
        k_work_reschedule(&layout_notice, K_MSEC(40));
    }
    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(mona_layout_led, layout_changed);
ZMK_SUBSCRIPTION(mona_layout_led, zmk_layer_state_changed);
