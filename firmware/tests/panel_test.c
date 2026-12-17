#include "../common/panel.h"
#include <assert.h>

int main(void)
{
    U22Button key;
    u22_button_init(&key, true, 0);
    assert(!u22_pressed(&key, true, 200));
    assert(!u22_pressed(&key, false, 300));
    assert(!u22_pressed(&key, false, 320));
    assert(!u22_pressed(&key, true, 332));
    assert(!u22_pressed(&key, false, 336));
    assert(!u22_pressed(&key, true, 340));
    assert(!u22_pressed(&key, true, 359));
    assert(u22_pressed(&key, true, 360));
    assert(!u22_pressed(&key, true, 1200));
    u22_button_init(&key, false, UINT32_MAX - 12);
    assert(!u22_pressed(&key, true, UINT32_MAX - 10));
    assert(u22_pressed(&key, true, 9));

    uint16_t bars[U22_BANDS] = {0};
    uint16_t inputs[U22_BANDS] = {0};
    inputs[0] = UINT16_MAX;
    inputs[23] = 10;
    u22_decay(bars, inputs, 30000, 10);
    assert(bars[0] == UINT16_MAX && bars[23] == 10);
    inputs[0] = inputs[23] = 0;
    u22_decay(bars, inputs, 30000, 10);
    assert(bars[0] == 65235 && bars[23] == 0);
    u22_decay(bars, inputs, UINT16_MAX, UINT16_MAX);
    for (int i = 0; i < U22_BANDS; ++i) {
        assert(bars[i] == 0);
    }
    return 0;
}
