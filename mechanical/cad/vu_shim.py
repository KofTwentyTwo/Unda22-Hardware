"""Create the 1:1 VU compliant shim cut profile in millimetres, one per movement."""

import json
from pathlib import Path

import ezdxf

ROOT = Path(__file__).resolve().parents[2]
PARAMETERS = json.loads((ROOT / "design/industrial/u-case-1.json").read_bytes())["meters"]
ezdxf.options.write_fixed_meta_data_for_testing = True
drawing = ezdxf.new("R2010", units=ezdxf.units.MM)
for dim in ("shimOuter", "shimOpening"):
   x, y = PARAMETERS[dim]
   drawing.modelspace().add_lwpolyline([(-x / 2, -y / 2), (x / 2, -y / 2), (x / 2, y / 2), (-x / 2, y / 2)], close=True)
drawing.saveas(ROOT / "manufacturing/u-case/1-bay/VU-shim.dxf")
