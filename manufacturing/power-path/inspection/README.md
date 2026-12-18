# POWER-01 disconnected span inspection

**Hold for physical review.** This blank record covers one [AmpDesk or AmpRack](../bridge/README.md)
and two AP-01 boards. Keep all sources, loads, electronics and signals disconnected.
Use only a separately authorized cold sample and the [fixture sequence](../interfaces/README.md).
No assembly torque has been established. Stop on any discrepancy, isolate the sample
and preserve the partial record before disturbing hardware.

## Create one private record

Verify the reviewed kit independently first. The checker binds the sheet to the
SHA-256 of the local `POWER-01.sha256` ledger. It cannot authenticate that ledger
or the physical evidence. From the checkout or kit root, set `record` to a new
private path outside the kit. Use Python 3.11+ and select exactly one span.

```sh
tool=manufacturing/power-path/inspection/check_span.py
span=AmpDesk  # or AmpRack
python3 -B "$tool" template "$span" "$record"
```

Edit only `observation` and `uncertainty` in the ordered UTF-8 CSV. Leave both blank
on the ledger row. Use the listed wording for visual observations. IDs start with
a letter or digit and contain up to 128 ASCII letters, digits or `._/-`.

- Retain the lot map, as-built dimensions, plating, optical inspection of both faces,
  fastener checks and preload procedure under the incoming and setup evidence IDs.
  Include instrument ranges, fixture checks, calibration certificates and uncertainty
  basis. Calibration dates are the first valid and first invalid UTC days.
- Read each board and seat serial in position. Assign a unique tracking ID to each
  post with its two screws. Check both ends and all six guides against the
  [drawing](../interfaces/interface.svg). Keep raw observations keyed to each row.
- Record both sweeps independently with UTC start and finish times. Use the same
  serials and hardware in the same positions. Retain separate removal evidence
  between sweeps and repeat every check after the single refit.

## Proposed cold limits

Enter readings and positive absolute uncertainties in the row unit as unsigned
decimals with up to 12 digits either side of the point. Keep the entire uncertainty
interval within 18–22 °C ambient and 7.873–8.127 mm at each post gap.

- Check W1 to W2 and each rail to isolated mounting metal at both ends. Include
  each ear screw and any separate fixture or chassis witness in the raw log.
  Enter the worst guarded result per row. The proposed low-voltage isolation
  screen borrows the [detached harness](../../../hardware/integration/README.md)
  limit of **R − U > 10 MΩ** (`Mohm`). Only a documented calibrated lower bound
  may use `>` followed by a number. Bare `OL` is insufficient.
- Use the [four-wire probe locations](../interfaces/README.md#electrical-hold-and-validation)
  at low level. Record positive resistance in both force directions for each
  complete post including both interfaces. Require **R + U ≤ 10 mΩ** (`mohm`)
  independently. Keep barrel and spreading contributions.
- For each W-to-W rail take the larger R + U across directions. The sum of
  these two bounds must be **≤80 mΩ** per sweep under the [passive allocation](../protection/README.md).
  Both rail readings already include the posts. Never add the four local
  readings to the loop or use a good loop to excuse a failed joint.

```sh
python3 -B "$tool" check "$span" "$record"
python3 -B -m unittest discover -s manufacturing/power-path/inspection
```

Nonzero means hold. Zero only checks the recorded fields and limits. Human
review of identity, contact condition, evidence and refit remains open. No
fabrication, power, current rating or release follows from this inspection.
