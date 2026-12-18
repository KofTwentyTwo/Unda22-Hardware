# DOCK-02 cold inspection

**Hold for physical review.** This procedure covers one unpowered DeskBridge 01
and two unmodified DockCoupon 01 boards. Keep supplies, modules, harnesses and
signal sources disconnected. Stop on any discrepancy, inaccessible contact,
force, damage or failed limit. Preserve the incomplete record, isolate the
sample and investigate. Keep each attempt and any rework history.

## Start a blank sheet

Use Python 3.11+ from the checkout or extracted kit root. Verify the complete
kit against the reviewed manifest first. Set `sha` to the independently
reviewed SHA-256 of `manufacturing/desk-bridge/DOCK-02.sha256` and `record` to
a **new** private CSV path outside the kit. These commands use shell variables.

```sh
tool=manufacturing/desk-bridge/inspection/cold_check.py
python "$tool" template "$record" --manifest-sha256 "$sha"
```

Keep the UTF-8 comma-separated sheet in order. Edit only `observation` and
`uncertainty`. Leave both empty on the manifest row. Use stable IDs starting
with a letter or digit, up to 128 ASCII letters, digits or `._/-`. Enter the
actual sample ID, operator ID, instrument serial and calibration certificate ID.
Use the first valid and first invalid UTC dates for calibration. Record the
as-built parts, fixture, settings, ambient conditions, lead compensation,
range checks and uncertainty basis under `setup_evidence`.

## Inspect and measure

1. Read each board serial in place. Use unique labels. From the installed
   rear, bridge J1 is upper and J2 lower at 47.65 mm pitch. Both coupons have
   J1. Compare the component-side [bridge](../DeskBridge/contacts.csv) and
   [coupon](../../../hardware/boards/DockCoupon/contacts.csv) maps. Check pin 1,
   posts, tabs, unused contacts, solder and isolation from fasteners.
2. Before each mating, inspect every joint and contact under magnification.
   Record `intact` separately for the solder and individual contact at each
   strapped pin on all four connector halves. Record defects as `failed` and
   stop. Retain individual inspection evidence. W6 joins 5 and 6. W9 joins
   15 and 16. A good pair reading can
   hide an open member and cannot prove individual engagement.
3. Support the boards independently and mate straight. On an open fixture,
   face the coupon backs with the upper board still up. In this mirrored view,
   the four rows on **each** coupon read left to right, top to bottom as
   `W7 W6 W5`, `W2 W1`, `W4 W3`, `W10 W9 W8`. Use a compensated low-level
   ohmmeter. Check all ten like-numbered paths first, then each distinct
   pair once from upper to lower. Keep the
   returns separate. Record each result immediately and check its limit.
4. Enter resistance R and positive absolute uncertainty U in the stated unit.
   Use plain unsigned decimals with up to 12 digits on either side of the
   point. Continuity requires **R + U < 1 Ω**. Isolation on the low-voltage
   range requires **R − U > 10 MΩ** (`Mohm`). For overrange isolation only,
   `>` followed by a number denotes a documented calibrated lower bound. Keep
   the raw display and proof of that bound. Bare `OL`, guessed full scale and
   equality at either guarded limit all require a hold.
5. Retain separate raw evidence IDs for each sweep, keyed to the sheet rows.
   Record completion in UTC to the second. After the first successful sweep,
   remove the probes, withdraw the supported bridge straight, document removal
   and refit under `refit_evidence`, and repeat steps 1–4 in the same positions.
   Re-read serials and record the second sweep independently.

## Check the completed record

```sh
python "$tool" check "$record" --manifest-sha256 "$sha"
python -B -m unittest discover -s manufacturing/desk-bridge/inspection
```

Nonzero means hold. The checker verifies the manifest digest, sheet structure,
recorded identities, dates and limits. A human must reconcile the physical
serials, calibration, raw evidence and actual refit. A successful check grants
no fabrication, power, load, fault-isolation or release approval. Regression
tests use only synthetic records in temporary storage.
