"""LTC4368-2 front end, optional fused distribution tap. SPDX-License-Identifier: MIT."""

from primary import BRIDGES, ROOT, Board, Item, interconnect, screws


def entry() -> Board:
   """Assemble the input protection board and route its two power stages."""
   parts = [
      Item("J1", "MKDS", "48V IN", "Phoenix Contact", "1715721", "RAW RTN", 29.46, 6, 180),
      Item("F1", "SF2410", "15A", "Bourns", "SF-2410F1500T-2", "RAW FUSED", 34.6, 18.05),
      Item("U2", "DDF8", "LM74500-Q1", "Texas Instruments", "LM74500QDDFRQ1", "FUSED RTN unconnected-(U2-NC-Pad3) PUMP FUSED REV_G unconnected-(U2-NC-Pad7) unconnected-(U2-NC-Pad8)", 45.6, 10.6),
      Item("Q3", "D2PAK", "150V N", "Infineon", "IPB048N15N5LFATMA1", "REV_G VIN FUSED", 45, 25.7, 270),
      Item("C4", "C1206", "100n 100V", "Murata", "GRM31CR72A104KA01L", "PUMP FUSED", 45.6, 13.55),
      Item("C5", "C1206", "100n 100V", "Murata", "GRM31CR72A104KA01L", "FUSED RTN", 39, 10.45, 180),
      Item("C6", "C1206", "100n 100V", "Murata", "GRM31CR72A104KA01L", "BUS48 RTN", 43.5, 74.8),
      Item("D1", "SMC", "51V TVS", "Littelfuse", "SMCJ51A", "VIN RTN", 19.6, 23, 180),
      Item("C1", "C1206", "100n 100V", "Murata", "GRM31CR72A104KA01L", "VIN RTN", 19.6, 29, 180),
      Item("U1", "MS10", "LTC4368-2", "Analog Devices", "LTC4368IMS-2#PBF", "VIN UV OV RTN RTN ENABLE FAULT_N BUS48 SENSE GATE", 16, 46),
      Item("Q1", "D2PAK", "100V N", "Infineon", "IPB020N10N5LFATMA1", "GATE VIN SOURCE", 32, 33, 90),
      Item("Q2", "D2PAK", "100V N", "Infineon", "IPB020N10N5LFATMA1", "GATE SENSE SOURCE", 37.08, 55, 270),
      Item("RS1", "WSLP", "2m 1%", "Vishay", "WSLP25122L000FEA", "SENSE BUS48", 37.08, 70, 270),
      Item("R1", "R0805", "40.2k 0.1%", "Yageo", "RT0805BRD0740K2L", "VIN UV", 9, 39, 270),
      Item("R2", "R0805", "499R 0.1%", "Yageo", "RT0805BRD07499RL", "UV RTN", 9, 43.4, 270),
      Item("R3", "R0805", "100k 0.1%", "Yageo", "RT0805BRD07100KL", "VIN OV", 4, 39, 270),
      Item("R4", "R0805", "976R 0.1%", "Yageo", "RT0805BRD07976RL", "OV RTN", 4, 43.4, 270),
      Item("R5", "R0805", "10k", "Yageo", "RC0805FR-0710KL", "MON5 ENABLE", 4, 51),
      Item("R6", "R0805", "10k", "Yageo", "RC0805FR-0710KL", "ENABLE RTN", 8.5, 51),
      Item("R7", "R0805", "22k", "Yageo", "RC0805FR-0722KL", "GATE RAMP", 21, 39.5, 90),
      Item("C2", "C1210", "39n 5% C0G", "Knowles", "1210J1K00393JCTVM2", "RAMP RTN", 21, 34, 90),
      Item("TP1", "TP", "FAULT_N", "", "", "FAULT_N", 21.2, 50),
      Item("C3", "Radial", "10u 100V", "Panasonic", "EEU-FC2A100", "BUS48 RTN", 27, 89, 180),
      Item("R8", "R2512", "4.7k 1W", "Yageo", "RC2512FR-074K7L", "BUS48 RTN", 23, 76.8, 180),
      Item("J2", "MKDS", "AMP", "Phoenix Contact", "1715721", "BUS48 RTN", 39.62, 101),
      Item("F2", "Nano2", "2A slow", "Littelfuse", "0454002.MR", "BUS48 AUX48", 22, 82, 180),
      Item("J3", "VH", "AUX", "JST", "B2P-VH-FB-B", "AUX48 RTN", 14, 94),
      Item("U3", "DBV5B", "INA293B3", "Texas Instruments", "INA293B3IDBVR", "CURRENT RTN MON5 SENSE BUS48", 21, 66),
      Item("U4", "DBV6", "TLV3012B", "Texas Instruments", "TLV3012BIDBVR", "TRIP RTN AVERAGE REF REF MON5", 12.3, 62),
      Item("U5", "DBZ3", "LM4040A50", "Texas Instruments", "LM4040A50IDBZR", "MON5 RTN RTN", 4, 65.7),
      Item("Q4", "NMOS3", "2N7002P", "Nexperia", "2N7002P,215", "KILL RTN UV", 14.25, 52, 90),
      Item("R9", "R0805", "44.2k 0.1%", "Yageo", "RT0805BRD0744K2L", "CURRENT AVERAGE", 15.5, 65.05, 180),
      Item("R10", "R0805", "100k 0.1%", "Yageo", "RT0805BRD07100KL", "TRIP AVERAGE", 8.1, 62, 270),
      Item("R11", "R2512", "10k 1W", "Yageo", "RC2512FK-0710KL", "VIN MON5", 3.35, 58, 270),
      Item("R12", "R0805", "1k 0.1%", "Yageo", "RT0805BRD071KL", "TRIP KILL", 10.9, 55.45, 90),
      Item("R13", "R0805", "100k 0.1%", "Yageo", "RT0805BRD07100KL", "KILL RTN", 14.25, 55.75),
      Item("C7", "C1206", "2.2u 50V X7R", "KEMET", "C1206C225K5RACTU", "AVERAGE RTN", 10, 66.7, 180),
      Item("C8", "C1206", "100n 100V", "Murata", "GRM31CR72A104KA01L", "MON5 RTN", 18.4, 60.4),
      Item("C9", "C1206", "100n 100V", "Murata", "GRM31CR72A104KA01L", "MON5 RTN", 18.1, 69.2, 180),
      *screws([(4.5, 4.5), (49.5, 4.5), (4.5, 103.5), (49.5, 103.5)]),
   ]
   b = Board("Entry48", 54, 108, parts)
   _route_input(b)
   _route_output(b)
   _route_monitor(b)
   return b


def _route_input(b: Board) -> None:
   """Route the cold reversal blocker, unidirectional clamp and return path."""
   b.wire("RAW", 3.25, (32, 6), (32, 17.905), (32.145, 18.05))
   b.wire("FUSED", 2.4, (37.055, 18.05), (41.65, 18.05))
   b.wire("FUSED", 1.2, (41.65, 18.05), (42.46, 18.05))
   b.wire("FUSED", 0.32, (42.46, 18.05), (42.46, 9.625), (44.3, 9.625))
   b.wire("FUSED", 0.6, (40.6, 10.45), (42.46, 10.45))
   b.wire("PUMP", 0.28, (44.3, 11.575), (44.3, 12.4), (44, 12.7), (44, 13.55))
   b.wire("FUSED", 0.28, (46.9, 11.575), (46.9, 12.4), (47.2, 12.7), (47.2, 13.55))
   b.wire("FUSED", 0.24, (46.9, 11.575), (45.6, 11.575))
   b.via("FUSED", (45.6, 11.575))
   b.wire("FUSED", 0.35, (45.6, 11.575), (42.46, 14.715), (42.46, 18.05), layer="B")
   b.via("FUSED", (41, 13))
   b.wire("FUSED", 0.5, (41, 13), (42.46, 13))
   b.wire("FUSED", 0.5, (41, 13), (41, 16.59), (42.46, 18.05), layer="B")
   b.wire("REV_G", 0.3, (46.9, 10.925), (48.5, 10.925), (49.6, 12.025), (49.6, 15.99), (47.54, 18.05))
   b.wire("RTN", 0.25, (44.3, 10.275), (45.6, 10.275))
   b.via("RTN", (45.6, 10.275))
   b.via("RTN", (36, 10.45))
   b.wire("RTN", 0.6, (37.4, 10.45), (36, 10.45))
   b.wire("RTN", 0.55, (45.6, 10.275), (45.6, 9), (44, 7.4), (39.05, 7.4), (36, 10.45), (28.37, 10.45), (26.92, 9), layer="B")
   b.wire("VIN", 1.15, (45, 18.05), (45, 27.2))
   b.wire("VIN", 7, (45, 27.2), (32, 27.2))
   b.wire("BUS48", 0.85, (37.08, 74.8), (41.9, 74.8))
   b.wire("RTN", 0.8, (45.1, 74.8), (46.7, 74.8))
   b.via("RTN", (46.7, 74.8))
   b.wire("RTN", 1, (46.7, 74.8), (46.7, 82.62), (42.16, 87.16), layer="B")
   b.wire("VIN", 8.2, (32, 27.2), (32, 31.5))
   b.wire("VIN", 3, (23, 23), (27.8, 23), (32, 27.2))
   b.wire("VIN", 1.15, (32, 31.5), (32, 40.65))
   b.wire("VIN", 0.8, (23, 23), (23, 29), (21.2, 29))
   b.wire("VIN", 0.5, (23, 29), (23, 30.5), (13.25, 30.5), (13.25, 37), (4, 37), (4, 38.05))
   b.wire("VIN", 0.4, (9, 37), (9, 38.05))
   b.wire("VIN", 0.26, (13.25, 37), (13.25, 44.4), (13.85, 45))
   b.wire("VIN", 0.35, (4, 37), (1, 37), (1, 55.05), (3.35, 55.05))
   b.wire("RTN", 4, (26.92, 6), (26.92, 9), (16.2, 19.72), layer="B")
   b.wire("RTN", 10, (16.2, 19.72), (10, 25.92), (10, 74), (18, 82), (37, 82), (42.16, 87.16), (42.16, 92), layer="B")
   b.wire("RTN", 3.4, (42.16, 92), (42.16, 101), layer="B")
   for x, y in ((14.2, 22), (14.2, 24), (16.2, 25.6)):
      b.via("RTN", (x, y), 1.3, 0.6)
      b.wire("RTN", 1.25, (16.2, 23), (x, y))
   b.wire("RTN", 0.8, (18, 29), (16.2, 29), (16.2, 25.6))
   b.wire("RTN", 0.6, (21, 32.4), (14.7, 32.4))
   b.via("RTN", (14.7, 32.4))


def _route_output(b: Board) -> None:
   """Route the anti-series pair, sense and output paths, then add the legend."""
   # Drain-tab and short pin 2 are one node.
   b.wire("SOURCE", 1.2, (34.54, 40.65), (34.54, 47.35))
   b.wire("SOURCE", 3.10, (34.54, 42.3), (34.54, 45.7))
   b.wire("SENSE", 1.15, (37.08, 47.35), (37.08, 56.5))
   b.wire("SENSE", 7, (37.08, 56.5), (37.08, 62.5))
   b.wire("SENSE", 3.6, (37.08, 62.5), (37.08, 67.2))
   b.wire("BUS48", 3.6, (37.08, 72.8), (37.08, 78))
   b.wire("BUS48", 7, (37.08, 78), (37.08, 96))
   b.wire("BUS48", 3.4, (37.08, 96), (37.08, 101))
   b.wire("GATE", 0.28, (18.15, 45), (21, 45), (25.35, 40.65), (29.46, 40.65), (29.46, 44))
   b.wire("GATE", 0.28, (21, 45), (21, 40.45))
   b.wire("GATE", 0.45, (29.46, 44), (39.62, 44), layer="B")
   for x in (29.46, 39.62):
      b.via("GATE", (x, 44))
   b.wire("GATE", 0.4, (39.62, 44), (39.62, 47.35))
   b.wire("RAMP", 0.45, (21, 38.55), (21, 35.6))
   # Separate, adjacent sense traces terminate at the inner pad edges.
   b.wire("SENSE", 0.24, (18.15, 45.5), (22.5, 45.5), (24, 47), (24, 61), (30.2, 67.2), (37.08, 67.2))
   b.wire("BUS48", 0.24, (18.15, 46), (22.25, 46), (23.5, 47.25), (23.5, 61.25), (29.6, 67.35), (29.6, 69), (33.4, 72.8), (37.08, 72.8))
   b.wire("UV", 0.25, (9, 39.95), (9, 42.45), (10.45, 42.45), (11.6, 43.6), (11.6, 44.8), (12.3, 45.5), (13.85, 45.5))
   b.wire("OV", 0.25, (4, 39.95), (4, 42.45), (2.5, 42.45), (2.5, 46), (13.85, 46))
   b.wire("RTN", 0.24, (13.85, 46.5), (12.8, 46.5), (12.8, 47), (13.85, 47))
   b.wire("RTN", 0.36, (12.8, 47), (11, 47))
   b.wire("RTN", 0.35, (4, 44.35), (9, 44.35), (10.65, 44.35))
   b.wire("RTN", 0.35, (9.45, 51), (11, 51))
   for pt in ((11, 47), (10.65, 44.35), (11, 51)):
      b.via("RTN", pt)
   b.wire("ENABLE", 0.24, (18.15, 47), (17.1, 47), (15.6, 48.5), (7.55, 48.5), (7.55, 51), (4.95, 51))
   b.wire("FAULT_N", 0.24, (18.15, 46.5), (19.5, 46.5), (21.2, 48.2), (21.2, 50))
   b.wire("BUS48", 1, (37.08, 76.8), (25.95, 76.8))
   b.wire("BUS48", 1.5, (37.08, 82), (24.55, 82))
   b.wire("BUS48", 0.8, (37.08, 89), (28.25, 89))
   b.wire("RTN", 0.8, (20.05, 76.8), (14, 76.8))
   b.via("RTN", (14, 76.8))
   b.wire("AUX48", 1.4, (19.45, 82), (16, 82), (12.9, 85.1), (12.9, 92), (12.02, 92.88), (12.02, 94))
   b.wire("RTN", 2, (15.98, 94), (18, 87), (18, 82), layer="B")
   b.wire("RTN", 1, (25.75, 89), (25.75, 82), layer="B")
   for txt, x, y in [
      ("UNDA22", 14, 7),
      ("ENTRY 48", 14, 10),
      ("02   HOLD", 14, 13),
      ("J1", 39, 6),
      ("-      +", 29.46, 10),
      ("F1 15A", 27, 16),
      ("Q3", 50, 33),
      ("U2", 44, 6),
      ("1", 43, 8),
      ("C6", 44, 78),
      ("D1   K", 20, 19),
      ("C1", 24.4, 28),
      ("Q1", 41, 33),
      ("Q2", 46, 56),
      ("1", 14, 43),
      ("U1", 16, 42),
      ("C2", 25, 34),
      ("R7", 18, 39),
      ("R1", 9, 35),
      ("R3", 4, 35),
      ("R2", 9, 47),
      ("R4", 4, 47),
      ("R5", 4, 48.5),
      ("R6", 8.5, 48.5),
      ("FAULT", 20, 53),
      ("RS1", 43, 70),
      ("R8", 23, 73.5),
      ("F2  2A", 15, 80),
      ("C3   +", 27, 94),
      ("J3  AUX", 14, 101),
      ("+    -", 14, 97),
      ("+       -", 39.62, 97),
      ("J2  AMP", 40, 105),
      ("NO POWER", 7, 74),
      ("HOLD", 7, 77),
   ]:
      b.legend(txt, x, y)


def _route_monitor(b: Board) -> None:
   """Keep monitor power upstream of the switches and take both inputs at RS1."""
   # Split at the two sense tracks immediately outside the shunt lands.
   for net, tap, via in (("SENSE", (33.4, 67.2), (24.6, 66.95)), ("BUS48", (33.4, 72.8), (23.6, 65.05))):
      b.via(net, tap)
      b.via(net, via)
      b.wire(net, 0.24, (22.3, via[1]), via)
   b.wire("SENSE", 0.24, (24.6, 66.95), (24.85, 67.2), (33.4, 67.2), layer="B")
   b.wire("BUS48", 0.24, (23.6, 65.05), (23.6, 67.3), (24.2, 67.9), (28.5, 67.9), (33.4, 72.8), layer="B")
   b.wire("CURRENT", 0.26, (19.7, 65.05), (16.45, 65.05))
   b.wire("AVERAGE", 0.26, (14.55, 65.05), (13.1, 65.05), (11, 62.95), (8.1, 62.95))
   b.wire("AVERAGE", 0.26, (11.6, 66.7), (11.6, 63.55))
   b.wire("REF", 0.3, (13.6, 62), (13.6, 62.95))
   b.wire("TRIP", 0.28, (8.1, 61.05), (11, 61.05), (11, 56.5), (10.9, 56.4))
   b.wire("KILL", 0.28, (10.9, 54.5), (11.9, 54.5), (13.3, 53.1), (13.3, 55.75))
   # Pull UV down for the fast gate sink. SHDN alone uses the slow sink.
   b.wire("UV", 0.24, (13.85, 45.5), (15.9, 45.5))
   b.wire("UV", 0.24, (14.25, 50.9), (15.9, 50.9))
   for y in (45.5, 50.9):
      b.via("UV", (15.9, y))
   b.wire("UV", 0.24, (15.9, 45.5), (15.9, 50.9), layer="B")
   b.wire("MON5", 0.35, (3.35, 60.95), (3.35, 64.35), (2.95, 64.75))
   b.wire("MON5", 0.32, (3.35, 60.95), (6.1, 60.95), (6.1, 52.8), (3.05, 52.8), (3.05, 51))
   b.wire("MON5", 0.25, (6.1, 55.45), (12.1, 55.45), (12.1, 58.3), (13.6, 59.8), (13.6, 61.05))
   b.wire("MON5", 0.35, (13.6, 61.05), (14.25, 60.4), (18.35, 60.4), (18.35, 61.5), (19.45, 62.6), (21, 62.6), (21, 67.9), (19.7, 69.2), (19.7, 66.95))
   b.wire("RTN", 0.35, (2.95, 66.65), (4.1, 66.65), (5.05, 65.7), (6.5, 65.7))
   b.wire("RTN", 0.35, (6.5, 65.7), (7.5, 66.7), (8.4, 66.7))
   b.wire("RTN", 0.35, (11, 62), (9.5, 62))
   b.wire("RTN", 0.35, (15.2, 53.1), (15.2, 55.75), (15.2, 56.95), (14.7, 57.45))
   b.wire("RTN", 0.4, (20, 60.4), (21.65, 60.4))
   b.wire("RTN", 0.4, (19.7, 66), (18.4, 66))
   b.wire("RTN", 0.4, (16.5, 69.2), (14.7, 69.2))
   for pt in ((6.5, 65.7), (9.5, 62), (14.7, 57.45), (21.65, 60.4), (18.4, 66), (14.7, 69.2)):
      b.via("RTN", pt)
   b.wire("RTN", 1.2, (14.7, 57.45), (18.7, 57.45), (21.65, 60.4), layer="B")
   b.wire("RTN", 1.2, (18.4, 66), (14.7, 66), layer="B")
   for txt, x, y in [
      ("U3", 22.4, 69.7),
      ("1", 19.5, 63.5),
      ("U4", 13.6, 58),
      ("1", 10.9, 59.4),
      ("U5", 4, 69),
      ("1", 2.8, 63),
      ("Q4", 14, 49.2),
      ("1", 12, 52),
      ("R9", 15, 67.1),
      ("R10", 8, 59),
      ("R11", 3.4, 58),
      ("R12", 8.4, 55.3),
      ("R13", 17.8, 55.8),
      ("C7", 10, 69.3),
      ("C8", 19, 58.2),
      ("C9", 18, 71.5),
   ]:
      b.legend(txt, x, y, 0.9)


if __name__ == "__main__":
   entry().save(ROOT / "entry")
   for variant in BRIDGES:
      interconnect(variant).save(ROOT / "bridge")
