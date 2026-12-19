#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# No XSPICE models or machine-specific startup files.
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p build
dir=$(mktemp -d build/sim-XXXXXXXX)
echo '* No external models' > "$dir/spinit"
export SPICE_SCRIPTS="$PWD/$dir"
# Keep the failed SD1 set spread and the same harness as a regression control.
sed '/^V2 /s/12\.030$/11.589/' distribution.cir > "$dir/stack.cir"
read -r cold hot < <(python3 -B trim.py --limits)
sed "/^V2 /s/12\\.030$/$cold/" distribution.cir > "$dir/low.cir"
sed "/^V2 /s/12\\.030$/$hot/" distribution.cir > "$dir/high.cir"
# Counterexample using the published 5% transient deviation at nominal 12 V.
# Force all breakers on to expose impact, without implying a specific duration.
sed '/^V2 /s/12\.030$/11.480/' distribution.cir > "$dir/step.cir"
# Faster effective 1.30 V/ms ramp into C1 at +20% and Core C2.
sed -e '/^V2 /s/12\.030$/12.45/' -e 's/220\.1u/264.11u/g' -e '/^X22 /s/cap=100u/cap=120u/' -e '/^Vshape /s/21m/10.58m/' distribution.cir > "$dir/start.cir"
ngspice -n -v | grep 'ngspice-'
for deck in distribution.cir "$dir/stack.cir" "$dir/low.cir" "$dir/high.cir" "$dir/step.cir" "$dir/start.cir"; do
   log="$dir/$(basename -- "$deck").log"
   ngspice -n -b "$deck" > "$log" 2>&1 || { cat "$log" >&2; exit 1; }
   if grep -iE 'warning|error|failed|abort' "$log" >&2; then exit 1; fi
   test "$(grep -cE '^p[12]_' "$log")" = 18
   echo "$(basename -- "$deck")   V or A, negative current leaves a source"
   grep '^V2 ' "$deck"
   grep -E '^p[12]_' "$log"
done
ngspice -n -b permit.cir > "$dir/permit.log" 2>&1 || { cat "$dir/permit.log" >&2; exit 1; }
if grep -iE 'warning|error|failed|abort' "$dir/permit.log" >&2; then exit 1; fi
fields='^(run_max|run_delay|irq_delay|low_request|low_stop|high_led_a|resume_led_a) '
test "$(grep -cE "$fields" "$dir/permit.log")" = 7
echo "permit.cir   V, s and LED A"
grep -E "$fields" "$dir/permit.log"
