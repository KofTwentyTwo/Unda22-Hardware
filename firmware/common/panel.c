#include "panel.h"

void u22_button_init(U22Button *key, bool pressed, uint32_t now_ms)
{
    key->raw = pressed;
    key->pressed = pressed;
    key->changed_at = now_ms;
}

bool u22_pressed(U22Button *key, bool pressed, uint32_t now_ms)
{
    if (key->raw != pressed) {
        key->raw = pressed;
        key->changed_at = now_ms;
    }
    if (key->pressed == pressed || now_ms - key->changed_at < U22_DEBOUNCE_MS) {
        return false;
    }
    key->pressed = pressed;
    return pressed;
}

void u22_decay(uint16_t display[U22_BANDS], const uint16_t input[U22_BANDS],
               uint16_t release_per_sec, uint16_t delta_ms)
{
    const uint32_t drop = ((uint32_t)release_per_sec * delta_ms + 500u) / 1000u;
    for (unsigned i = 0; i < U22_BANDS; ++i) {
        const uint16_t after = display[i] > drop ? (uint16_t)(display[i] - drop) : 0;
        display[i] = input[i] > after ? input[i] : after;
    }
}
