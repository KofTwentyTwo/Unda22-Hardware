#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# No XSPICE models or machine-specific startup files.
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p build
dir=$(mktemp -d build/sim-XXXXXXXX)
echo '* No external models' > "$dir/spinit"
export SPICE_SCRIPTS="$PWD/$dir"
# Stack the published static line/load/temperature entries and half of the
# typical ripple as a sensitivity case. No additional 50 mV debit in this case.
sed '/^V2 /s/11\.75$/11.589/' distribution.cir > "$dir/stack.cir"
# Board redesign study only. 12 V with a 0.240 V total error allowance.
sed '/^V2 /s/11\.75$/11.760/' distribution.cir > "$dir/post.cir"
# Faster effective 1.30 V/ms ramp into C1 at +20% and Core C2.
sed -e '/^V2 /s/11\.75$/12.45/' -e 's/220\.1u/264.11u/g' -e '/^X22 /s/cap=100u/cap=120u/' -e '/^Vshape /s/21m/10.58m/' distribution.cir > "$dir/start.cir"
ngspice -n -v | grep 'ngspice-'
for deck in distribution.cir "$dir/stack.cir" "$dir/post.cir" "$dir/start.cir"; do
   log="$dir/$(basename -- "$deck").log"
   ngspice -n -b "$deck" > "$log" 2>&1 || { cat "$log" >&2; exit 1; }
   if grep -iE 'warning|error|failed|abort' "$log" >&2; then exit 1; fi
   test "$(grep -cE '^p[12]_' "$log")" = 16
   echo "$(basename -- "$deck")   V or A, negative current leaves a source"
   grep -E '^p[12]_' "$log"
done
ngspice -n -b permit.cir > "$dir/permit.log" 2>&1 || { cat "$dir/permit.log" >&2; exit 1; }
if grep -iE 'warning|error|failed|abort' "$dir/permit.log" >&2; then exit 1; fi
fields='^(run_max|run_delay|irq_delay|low_request|low_stop|high_led_a|resume_led_a) '
test "$(grep -cE "$fields" "$dir/permit.log")" = 7
echo "permit.cir   V, s and LED A"
grep -E "$fields" "$dir/permit.log"
