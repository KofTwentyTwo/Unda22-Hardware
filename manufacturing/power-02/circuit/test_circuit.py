"""Exercise P2 connection, isolation and component contracts without CAD.

SPDX-License-Identifier: MIT
"""

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from schematic import BASE, FIELDS, NETS, design, read_bom
from verify import BOM_FIELDS, expected_connections, export_connections, inspect_bom


def terminals(net: str) -> set[str]:
   """List connected pin numbers to detect unexpected branches and bypasses."""
   return {f"{ref}.{pin}" for ref, nets in NETS.items() for pin, name in enumerate(nets.split(), 1) if name == net}


class CircuitTests(unittest.TestCase):
   """Protect the power path and manual interlock from plausible edits."""

   def test_project(self) -> None:
      """Regenerate the four editable KiCad files in memory."""
      generated = design()
      self.assertEqual(set(generated), {"AmpCut.kicad_pro", "AmpCut.kicad_sch", "Cut.kicad_sym", "sym-lib-table"})
      for name, data in generated.items():
         self.assertEqual((BASE / name).read_bytes(), data.encode("utf8"), name)
      self.assertEqual(len(expected_connections()), sum(len(pins.split()) for pins in NETS.values()))

   def test_sense(self) -> None:
      """Require the local reservoir ahead of the Kelvin shunt and both RC paths."""
      self.assertEqual(NETS["R1"], "PROT KP KM CUT_IN")
      self.assertEqual(terminals("KP"), {"R1.2", "U2.8"})
      self.assertEqual(terminals("KM"), {"R1.3", "U2.7"})
      self.assertEqual(terminals("PROT"), {"Q2.1", "Q2.2", "Q2.3", "R1.1", "U1.15", "D3.2", "R17.1", "C13.1", "C14.1", "C15.1", "C16.1"})
      self.assertEqual(terminals("CUT_IN"), {"R1.4", "Q3.5", "Q3.6", "Q3.7", "Q3.8", "R36.1"})
      self.assertEqual(terminals("LIMIT"), {"U2.3", "R2.1"})
      self.assertEqual(terminals("LIM_TRIM"), {"R2.2", "R24.1"})
      self.assertEqual(NETS["R24"], "LIM_TRIM RTN")

   def test_switches(self) -> None:
      """Keep the common drains upstream and the common sources at the driver."""
      for ref, source, gate, drain in (("Q1", "RAW", "DG", "MID"), ("Q2", "PROT", "HG", "MID"), ("Q3", "TS", "FAST_G", "CUT_IN"), ("Q4", "TS", "FAST_G", "SW_OUT")):
         self.assertEqual(NETS[ref].split(), [source] * 3 + [gate] + [drain] * 4)
      self.assertEqual(terminals("FAST_G"), {"U8.6", "R33.2", "Q3.4", "Q4.4"})
      self.assertEqual(terminals("TGUP"), {"U8.7", "R33.1"})
      self.assertEqual(terminals("TS"), {"Q3.1", "Q3.2", "Q3.3", "Q4.1", "Q4.2", "Q4.3", "U8.8", "C30.2", "R39.1"})
      self.assertEqual(terminals("BST"), {"U8.9", "C30.1", "D9.3"})
      self.assertEqual(NETS["U8"], "VDRV - RTN FAST_IN RTN FAST_G TGUP TS BST - RTN")
      self.assertEqual(NETS["D9"], "VDRV - BST")

   def test_receiver(self) -> None:
      """Forbid a hidden return bond or a capacitor bypassing the receiver choke."""
      self.assertEqual([NETS[r] for r in FIELDS], ["RAW RTN", "TX RTN", "RX RX_RTN", "LOAD RX_RTN"])
      self.assertEqual(terminals("TX"), {"L1.2", "X2.1", "D7.1", "C26.1"})
      self.assertEqual(terminals("RX"), {"L2.1", "X3.1", "D8.1", "C27.1"})
      self.assertEqual(terminals("LOAD"), {"L2.2", "X4.1", "D5.2", "R35.1"})
      self.assertEqual(terminals("RX_RTN"), {"X3.2", "X4.2", "D5.1", "D5.3", "R35.2", "D8.2", "C27.2"})
      for name, pins in NETS.items():
         nets = set(pins.split()) - {"-"}
         if nets.intersection({"RX", "LOAD", "RX_RTN"}):
            self.assertLessEqual(nets, {"RX", "LOAD", "RX_RTN"}, name)
      self.assertEqual(NETS["L1"], "SW_OUT TX -")
      self.assertEqual(NETS["L2"], "RX LOAD -")

   def test_clamps(self) -> None:
      """Check TVS polarity, dual anodes and the three series snubbers."""
      for ref, node in (("D2", "RAW"), ("D7", "TX"), ("D8", "RX"), ("D11", "SW_OUT")):
         self.assertEqual(NETS[ref], node + (" RX_RTN" if ref == "D8" else " RTN"))
      for ref, node in (("D3", "PROT"), ("D4", "SW_OUT"), ("D5", "LOAD")):
         rtn = "RX_RTN" if ref == "D5" else "RTN"
         self.assertEqual(NETS[ref].split(), [rtn, node, rtn])
      for r, c, node in (("R36", "C28", "CUT_IN"), ("R37", "C29", "SW_OUT"), ("R39", "C31", "TS")):
         start, junction = NETS[r].split()
         self.assertEqual((start, NETS[c]), (node, junction + " RTN"))
         self.assertEqual(terminals(junction), {r + ".2", c + ".1"})

   def test_enable(self) -> None:
      """Trace the asynchronous path separately from the delayed upstream command."""
      self.assertEqual(terminals("FAULT_N"), {"R12.2", "U2.6", "U6.1", "U6.6", "U11.1", "U7.2"})
      self.assertEqual(terminals("SAFE_N"), {"U7.3", "U7.5", "U4.13"})
      self.assertEqual(terminals("ARM_OK"), {"U4.9", "U4.1"})
      self.assertEqual(terminals("RUN"), {"U4.5", "U7.4"})
      self.assertEqual(terminals("FAST_CMD"), {"U7.6", "U10.3", "R26.1"})
      self.assertEqual(terminals("FAST_IN"), {"U8.4", "R26.2", "R27.1"})
      self.assertEqual(terminals("READY"), {"U10.1", "R25.2", "R13.1"})
      self.assertEqual(terminals("EN"), {"R13.2", "R14.1", "U1.4", "U1.6", "U1.7"})
      self.assertEqual(terminals("KILL"), {"R19.2", "U4.6", "U1.5"})
      self.assertEqual(NETS["U10"], "READY RTN FAST_CMD - AUX_MON V5")
      self.assertEqual(NETS["U11"], "FAULT_N RTN V5 - DRV_MON V5")

   def test_driver_bias(self) -> None:
      """Check supply independence and both diode directions."""
      self.assertEqual(NETS["U9"], "VDRV FB - RTN DRV_IN - - DRV_IN RTN")
      self.assertEqual(terminals("DRV_PRE"), {"R32.2", "R38.2", "D6.2"})
      self.assertEqual(terminals("DRV_IN"), {"D6.1", "D10.1", "C20.1", "U9.5", "U9.8"})
      self.assertEqual(terminals("VDRV"), {"U9.1", "U8.1", "R28.1", "R30.1", "D9.1", "D10.2", "C21.1", "C22.1", "C23.1"})
      self.assertEqual(NETS["R32"], "RAW DRV_PRE")
      self.assertEqual(NETS["R38"], NETS["R32"])

   def test_selected_parts(self) -> None:
      """Disallow silent substitutions of the two chokes or programming parts."""
      parts = read_bom()
      expected = {"L1": "7443640680B", "L2": "7443640680", "R2": "TNPW080520K0BEEA", "R24": "TNPW0805866RBEEA", "R32": "CRCW2512200RFKEG", "R38": "CRCW2512200RFKEG", "C31": "CGA6P2C0G1H104J250AA", "U8": "LTC7001IMSE#PBF", "U9": "TPS7A1601DGNR"}
      for ref, mpn in expected.items():
         self.assertEqual(parts[ref]["MPN"], mpn)
      for ref in ("R36", "R37", "R39"):
         self.assertEqual(parts[ref]["MPN"], "WSL2512R1000FEA")

   def test_corrupt_source(self) -> None:
      """Reject duplicated, missing, unsourced and miscounted references."""
      original = (BASE / "BOM.csv").read_text(encoding="utf8")
      with TemporaryDirectory() as temp:
         path = Path(temp) / "bad.csv"
         for before, after in (("Q3 Q4,4", "Q3 Q3,4"), ("Q3 Q4,4", "Q3,3"), ("Q3 Q4,4", "Q3 Q4,3"), ("https://", "http://")):
            path.write_text(original.replace(before, after, 1), encoding="utf8")
            with self.assertRaises(ValueError):
               read_bom(path)

   def test_bad_export(self) -> None:
      """Reject a duplicate node and an altered KiCad part export."""
      net = ElementTree.Element("export")
      node = ElementTree.SubElement(ElementTree.SubElement(net, "nets"), "net", name="/TS")
      for _ in range(2):
         ElementTree.SubElement(node, "node", ref="Q4", pin="1", pintype="passive")
      with self.assertRaisesRegex(ValueError, "Duplicate pin"):
         export_connections(net)
      with TemporaryDirectory() as temp:
         path = Path(temp) / "export.csv"
         with path.open("w", encoding="utf8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("Refs", *BOM_FIELDS))
            for ref, item in read_bom().items():
               if ref not in FIELDS:
                  writer.writerow((ref, *(item[k] for k in BOM_FIELDS)))
         inspect_bom(path)
         path.write_text(path.read_text(encoding="utf8").replace("7443640680B,", "7443640680,"), encoding="utf8")
         with self.assertRaisesRegex(ValueError, "BOM differences"):
            inspect_bom(path)
