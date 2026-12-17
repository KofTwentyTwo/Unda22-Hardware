# Firmware

The [portable C module](common/panel.h) debounces B01 presses and applies a selectable release rate to 24 unsigned levels. A board support package would read the physical switches and provide measured bands. The 20 ms debounce interval and linear release are starting points for testing on hardware. The code does not generate audio, switch power or enable the headphone output.

Run the tests from the project root on a host with a C11 toolchain.

```sh
cc -std=c11 -Wall -Wextra -Werror firmware/common/panel.c firmware/tests/panel_test.c -o /tmp/unda22-panel
/tmp/unda22-panel
```

## Board bring-up still required

- Qualify a switch, pulling network and event sampling interval. Reject repeated actions while a key is held.
- Confirm ADC levels, conversion timing, noise and display refresh with Core and a fixed line feed.
- Keep Core's enable low by default. A hardware supervisor must handle startup, sudden loss of input power, relay sequencing, DC faults and recovery. Validate on dummy loads before considering headphones.
- Keep the dedicated Player on a Linux single-board computer. A board, controls, audio backend and recovery image are still to be selected. This directory contains no flashable images.
