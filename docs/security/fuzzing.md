# Planner input testing

Run `python3 tools/fuzz_planner.py` from the checkout root. Push and weekly
checks use the same deterministic corpus. It includes invalid names, duplicate
loads, empty rows, over-width rows, external monitors and all valid full-stack
permutations. An independent oracle checks widths, connector assignment, current
and presence of Power. A failure prints the offending arrangement. Reduce it to
a regression test in `software` and rerun both suites before merging.

The planning grid does not authorize an electrical configuration. Harness
losses, fault protection and housing clearances have separate checks.
