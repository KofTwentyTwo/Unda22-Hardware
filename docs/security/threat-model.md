# Threat model for engineering builds

## Product and actors

Maintainers review editable designs and firmware. Contributors provide changes.
An assembler consumes a defined revision and may suggest process substitutions.
A user can connect a host, an adapter, an audio source or an accessory.

## Data flow and boundaries

Trusted revision → isolated CAD build → reviewed drawing, CAM files and parts list
→ supplier → inspected sample → controlled dummy-load test. Supplier previews and
returned files cross an untrusted boundary. A downloaded tool, library, archive
or plug-in can change connectivity or execute code. Build from declared inputs
in isolation and compare the actual exported copper, drills, netlist and BOM.

## External interfaces

Treat USB, signal inputs, accessory identification, debug and future update paths
as untrusted. Reject incompatible hardware and images before enabling outputs.
A reset, watchdog failure or interrupted update has to leave outputs muted.
Keep device credentials out of Git. No production programming path exists yet.

## Threats, controls and remaining risk

A reversed or offset interconnect, a second source or a conductor touching metal
can defeat the schematic assumptions. Key interfaces, review return paths, verify
unpowered isolation and require hardware shutdown independent of firmware.
Preserve hashes of original files and any supplier changes. Do not trust a
successful simulation as proof of safety or let automation order boards. Review
boot, recovery, service and analog fault behavior on each implemented target.

## Review log

Initial development scope, 2026-12-17. Follow [SECURITY.md](../../SECURITY.md)
for incident handling. Repeat on new ports, parsers, controllers or suppliers.
