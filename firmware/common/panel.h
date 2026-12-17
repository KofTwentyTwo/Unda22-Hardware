/* Portable Rev A front panel logic. No GPIO or amplifier enable outputs. */
#ifndef UNDA22_PANEL_H
#define UNDA22_PANEL_H
#include <stdbool.h>
#include <stdint.h>

enum { U22_DEBOUNCE_MS = 20, U22_BANDS = 24 };
typedef struct {
    bool raw;
    bool pressed;
    uint32_t changed_at;
} U22Button;

/* Call at start with the actual input. A key held during boot causes no press. */
void u22_button_init(U22Button *key, bool pressed, uint32_t now_ms);
bool u22_pressed(U22Button *key, bool pressed, uint32_t now_ms);
/* Levels use unsigned Q0.16. Release is in full-scale units per second. */
void u22_decay(uint16_t display[U22_BANDS], const uint16_t input[U22_BANDS],
               uint16_t release_per_sec, uint16_t delta_ms);
#endif
