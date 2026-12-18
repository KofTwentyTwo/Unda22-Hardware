"""Compare plotted files independently with the saved board, BOM and assembly tables.

Run in the board folder with KiCad 9 Python and Gerbonara 1.6.3. No source
regeneration. Use --write during export to refresh the deterministic report.
"""
import argparse
import csv
import json
import math
import warnings
from collections import Counter
from xml.etree import ElementTree
from importlib.metadata import version
from pathlib import Path

import pcbnew as pcb
from gerbonara import LayerStack
from gerbonara.graphic_objects import Flash, Line, Region

# KiCad document X/Y, profile width/depth and hole inset, in mm.
PROFILES = {
    "Core-A": (100, 65, 80, 70, 4),
    "Unda22-Power": (70, 70, 152, 62, 5),
    "Unda22-VU": (0, 0, 92, 99, 5),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def location(item):
    x, y = pcb.ToMM(item.GetPosition())
    return round(x, 5), round(-y, 5)


def index(rows, key):
    result = {r[key]: r for r in rows}
    require(len(result) == len(rows), f"Duplicate {key}")
    return result


def verify_assembly(fps, x0, y0, vu):
    bom = {}
    for row in table(Path("BOM.csv")):
        role = row["assembly" if vu else "Assembly"].lower()
        if role in ("exclude", "fixture"):
            continue
        refs = row["references" if vu else "Refs"].split()
        require(len(refs) == int(row["quantity" if vu else "Quantity"]), f"Quantity {refs}")
        for ref in refs:
            require(ref not in bom, f"Duplicate BOM ref {ref}")
            bom[ref] = row
    placement = index(table(Path("placement.csv" if vu else "Placement.csv")),
                      "reference" if vu else "Reference")
    require(fps.keys() == placement.keys() == bom.keys(), "BOM, placement or PCB references differ")
    smd = set()
    for ref, fp in fps.items():
        p, r = placement[ref], bom[ref]
        fid = fp.GetFPID()
        package = str(fid.GetLibItemName())
        expected = package if vu else f"{fid.GetLibNickname()}:{package}"
        for row in (p, r):
            require(row["package" if vu else "Footprint"] == expected, f"{ref} package")
            require(row["value" if vu else "Value"] == fp.GetValue(), f"{ref} value")
        role = p["assembly" if vu else "Assembly"].lower()
        require(role == r["assembly" if vu else "Assembly"].lower(), f"{ref} assembly")
        require(p["side" if vu else "Side"].lower() == "top" and fp.GetLayer() == pcb.F_Cu,
                f"{ref} side")
        angle = float(p["rotation_deg" if vu else "Angle degrees CCW"])
        require(angle == fp.GetOrientationDegrees(), f"{ref} rotation")
        x, y = location(fp)
        px = float(p["center_x_mm" if vu else "Origin X mm right"])
        py = float(p["center_y_mm" if vu else "Origin Y mm forward"])
        require(math.dist((x, y), (px + x0, -py - y0)) < 1e-5, f"{ref} position")
        if vu:
            pads = [tuple(map(float, a.split())) for a in p["pads_xy_mm"].split("|")]
            require(pads == [(u, -v) for u, v in map(location, fp.Pads())], f"{ref} VU pad positions")
        else:
            require(p["Part number"] == r["Part number"], f"{ref} MPN")
        if role != "bare":
            require(r["manufacturer" if vu else "Manufacturer"] and r["mpn" if vu else "Part number"],
                    f"{ref} missing manufacturer or ordering number")
        if any(pad.GetAttribute() == pcb.PAD_ATTRIB_SMD for pad in fp.Pads()):
            smd.add(ref)
            require(role == ("fit" if vu else "smt"), f"{ref} missing SMT fit")
        elif not vu:
            bare = ref.startswith(("H", "TP")) or (x0 == 100 and ref == "J6")
            require(role == ("bare" if bare else "manual"), f"{ref} missing manual fit")
    if vu:
        raw = Path("checks/connectivity.xml").read_bytes()
        require(b"<!" not in raw, "Unexpected XML declaration")
        components = ElementTree.fromstring(raw).findall("./components/comp")
        for item in components:
            ref = item.attrib["ref"]
            require((item.findtext('fields/field[@name="MPN"]') or "") == bom[ref]["mpn"], f"VU MPN {ref}")
    require(Path("SMT.csv").is_file(), "Missing machine placement")
    if smd:
        machine = index(table(Path("SMT.csv")), "Ref")
        require(machine.keys() == smd, "SMT references differ")
        for ref, row in machine.items():
            fp = fps[ref]
            require(row["Side"] == "top" and row["Val"] == fp.GetValue()
                    and row["Package"] == str(fp.GetFPID().GetLibItemName())
                    and float(row["Rot"]) == fp.GetOrientationDegrees()
                    and math.dist((float(row["PosX"]), float(row["PosY"])), location(fp)) < 1e-5,
                    f"{ref} SMT side, rotation, position, package or value")
    return len(smd)


def verify_job(folder, name, revision):
    job = json.loads((folder / f"{name}-job.gbrjob").read_text())
    spec = job["GeneralSpecs"]
    require(spec["ProjectId"]["Name"] == name and spec["ProjectId"]["Revision"] == revision,
            "Gerber job identity")
    require(spec["Finish"] == "ENIG" and spec["BoardThickness"] == 1.6 and spec["LayerNumber"] == 2,
            "Gerber finish or thickness")
    stack = job["MaterialStackup"]
    require([(i["Name"], i["Thickness"]) for i in stack if i["Type"] == "Copper"]
            == [("F.Cu", .035), ("B.Cu", .035)], "Copper stack")
    require([i["Material"] for i in stack if i["Type"] == "Dielectric"] == ["FR4"], "Dielectric")
    require(abs(sum(i.get("Thickness", 0) for i in stack) - 1.6) < 1e-6, "Stack height")
    files = {f"{name}-job.gbrjob", f"{name}-PTH.drl", f"{name}-NPTH.drl"}
    for layer in job["FilesAttributes"]:
        files.add(layer["Path"])
        data = (folder / layer["Path"]).read_text()
        # KiCad uses different spellings for the job and X2 file attributes.
        function = layer["FileFunction"].replace("SolderPaste", "Paste").replace("SolderMask", "Soldermask")
        if function == "Profile":
            function = "Profile,NP"
        require(f"%TF.FileFunction,{function}*%" in data
                and data.rstrip().endswith("M02*"), f"Wrong or incomplete layer {layer['Path']}")
        if layer["FileFunction"] != "Profile":
            require(f"%TF.FilePolarity,{layer['FilePolarity']}*%" in data, f"Polarity {layer['Path']}")
    require({f.name for f in folder.iterdir()} == files, "Unexpected or missing fabrication file")


def rectangle(stack, x, y, w, h):
    corners = [(x, -y), (x + w, -y), (x + w, -y - h), (x, -y - h)]
    expected = {frozenset((a, b)) for a, b in zip(corners, corners[1:] + corners[:1])}
    edges = stack.outline.objects
    require(len(edges) == 4 and all(isinstance(e, Line) for e in edges)
            and {frozenset(((e.x1, e.y1), (e.x2, e.y2))) for e in edges} == expected,
            "Closed centerline profile")


def flashes(layer):
    return [o for o in layer.objects if isinstance(o, Flash)]


def flash_map(layer):
    objects = flashes(layer)
    result = {(round(o.x, 5), round(o.y, 5)): o for o in objects}
    require(len(result) == len(objects), "Duplicate aperture flash")
    return result


def check_bounds(flash, pad, side, mask=False):
    # The three designs use orthogonal pads and axis-aligned apertures.
    (x0, y0), (x1, y1) = flash.bounding_box()
    extents = (x1 - x0, y1 - y0)
    size = pcb.ToMM(pad.GetSize())
    angle = pad.GetOrientationDegrees()
    require(angle % 90 == 0, f"Unsupported pad angle {angle}")
    if angle % 180:
        size = size[::-1]
    layer = pcb.F_Mask if side == "top" else pcb.B_Mask
    margin = pcb.ToMM(pad.GetSolderMaskExpansion(layer)) if mask else 0
    target = tuple(k + 2 * margin for k in size)
    kind = "mask" if mask else "copper"
    require(math.dist(extents, target) < 1e-5, f"{side} {kind} size at {location(pad)}")


def check_drill(layer, expected, kind):
    expected = expected.copy()
    objects = flashes(layer)
    require(len(objects) == len(layer.objects) == len(expected), f"{kind} drill count")
    # KiCad rounds decimal Excellon coordinates to the nearest 1 micrometre.
    for obj in objects:
        matches = [pt for pt in expected if math.dist(pt, (obj.x, obj.y)) < .00071]
        require(len(matches) == 1, f"{kind} coordinate {obj.x}, {obj.y}")
        pt = matches[0]
        require(abs(expected.pop(pt) - obj.tool.diameter) < 1e-5, f"{kind} diameter {pt}")


def polygon_edges(points):
    """Compare the entire closed copper perimeter independent of vertex order."""
    path = [(round(x * 1e6), round(y * 1e6)) for x, y in points]
    require(len(path) >= 3, "Empty filled outline")
    if path[0] != path[-1]:
        path.append(path[0])
    return tuple(sorted(tuple(sorted((a,b))) for a,b in zip(path, path[1:])))


def check_tracks(board, layer, side):
    """Reconcile each linear stroke, width, X2 net and filled region with the saved board."""
    layer_id = pcb.F_Cu if side == "top" else pcb.B_Cu
    routes, fills, plotted_routes, plotted_fills = Counter(), Counter(), Counter(), Counter()
    for item in board.GetTracks():
        if item.GetLayer() != layer_id or isinstance(item, pcb.PCB_VIA):
            continue
        endpoints = tuple(sorted(((p.x, -p.y) for p in (item.GetStart(), item.GetEnd()))))
        routes[(item.GetNetname(), item.GetWidth(), endpoints)] += 1
    for zone in board.Zones():
        if zone.GetIsRuleArea() or not zone.IsOnLayer(layer_id):
            continue
        shapes = zone.GetFilledPolysList(layer_id)
        for i in range(shapes.OutlineCount()):
            line = shapes.COutline(i)
            require(shapes.HoleCount(i) == 0, "Unfractured pour requires review")
            points = [pcb.ToMM(line.CPoint(j)) for j in range(line.PointCount())]
            fills[polygon_edges([(x,-y) for x,y in points])] += 1
    for item in layer.objects:
        if isinstance(item, Line):
            points = ((item.x1,item.y1),(item.x2,item.y2))
            ends = tuple(sorted((round(x*1e6),round(y*1e6)) for x,y in points))
            plotted_routes[(item.attrs[".N"][0], round(item.aperture.diameter*1e6), ends)] += 1
        elif isinstance(item, Region):
            require(item.polarity_dark and item.outline[0] == item.outline[-1], "Unexpected region")
            plotted_fills[polygon_edges(item.outline)] += 1
        else:
            require(isinstance(item, Flash), "Unexpected copper primitive")
    require(routes == plotted_routes, f"{side} plotted tracks")
    require(fills == plotted_fills, f"{side} plotted copper region")


def check():
    source, = Path.cwd().glob("*.kicad_pcb")
    name = source.stem
    x0, y0, w, h, inset = PROFILES[name]
    settings = json.loads(source.with_suffix(".kicad_pro").read_text())["board"]["design_settings"]
    require(not settings["drc_exclusions"], "Unexpected DRC exclusions")
    severity = settings["rule_severities"]
    require("ignore" not in severity.values() and all(severity.get(key) in ("warning", "error")
            for key in ("footprint_filters_mismatch", "footprint_type_mismatch", "missing_courtyard",
                        "npth_inside_courtyard", "pth_inside_courtyard")), "Disabled DRC checks")
    trace, gap, edge = {"Core-A": (.32, .20, .50), "Unda22-Power": (.50, .25, .50),
                        "Unda22-VU": (.30, .20, .40)}[name]
    limits = dict(min_clearance=gap, min_track_width=trace, min_copper_edge_clearance=edge,
                  min_hole_clearance=.35, min_hole_to_hole=.45, min_silk_clearance=.15,
                  min_text_height=1., min_text_thickness=.15, min_via_annular_width=.20,
                  solder_mask_to_copper_clearance=.10)
    for key, minimum in limits.items():
        require(settings["rules"][key] >= minimum, f"Relaxed project rule {key}")
    board = pcb.LoadBoard(str(source))
    revision = board.GetTitleBlock().GetRevision()
    if name in ("Core-A", "Unda22-Power"):
        require(revision == "A1", "Unexpected PCB revision")
    folder = Path("fabrication")
    verify_job(folder, name, revision)
    with warnings.catch_warnings(record=True) as notes:
        warnings.simplefilter("always")
        stack = LayerStack.open(folder)
        list(stack.drill_layers)
    for note in notes:
        require("G90 header statement found after end of header" in str(note.message), str(note.message))
    rectangle(stack, x0, y0, w, h)
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    require(len(fps) == len(board.GetFootprints()), "Duplicate PCB reference")
    smt_count = verify_assembly(fps, x0, y0, name == "Unda22-VU")
    pth, npth, vias, smd, pins, pads = {}, {}, set(), set(), {}, {}
    for ref, fp in fps.items():
        for pad in fp.Pads():
            xy = location(pad)
            require(xy not in pads, f"Coincident pads {xy}")
            pads[xy] = pad
            if name == "Core-A" and ref == "U1":
                require(tuple(pcb.ToMM(pad.GetSize())) == (1.55, .60)
                        and pcb.ToMM(pad.GetSolderMaskExpansion(pcb.F_Mask)) == .07,
                        "TI D0008A land or mask")
            if pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH:
                npth[xy] = pcb.ToMM(pad.GetDrillSize().x)
                continue
            pins[xy] = (ref, pad.GetNumber(), pad.GetNetname())
            if pad.GetAttribute() == pcb.PAD_ATTRIB_SMD:
                smd.add(xy)
            else:
                pth[xy] = pcb.ToMM(pad.GetDrillSize().x)
                if name == "Unda22-Power" and ref == "Q1":
                    require(pth[xy] == 1.6 and min(pcb.ToMM(pad.GetSize())) >= 2.2,
                            "Q1 lead clearance or annular ring")
    for tr in board.GetTracks():
        if isinstance(tr, pcb.PCB_VIA):
            vias.add(location(tr))
            pth[location(tr)] = pcb.ToMM(tr.GetDrillValue())
    require(npth == {(u, -v): 3.2 for u in (x0+inset, x0+w-inset)
                     for v in (y0+inset, y0+h-inset)}, "Mounting pattern or NPTH size")
    check_drill(stack.drill_pth, pth, "PTH")
    check_drill(stack.drill_npth, npth, "NPTH")
    for side in ("top", "bottom"):
        check_tracks(board, stack.graphic_layers[side, "copper"], side)
        copper = flash_map(stack.graphic_layers[side, "copper"])
        mask = flash_map(stack.graphic_layers[side, "mask"])
        expected = set(pth) | (smd if side == "top" else set())
        require(copper.keys() == expected, f"{side} copper flashes")
        require(mask.keys() == (expected - vias) | set(npth), f"{side} mask openings")
        for xy in mask:
            check_bounds(mask[xy], pads[xy], side, mask=True)
        for xy in expected - vias:
            check_bounds(copper[xy], pads[xy], side)
            attrs = copper[xy].attrs
            require((*attrs[".P"][:2], attrs[".N"][0]) == pins[xy], f"{side} X2 net at {xy}")
        if side == "top":
            paste = flash_map(stack.graphic_layers[side, "paste"])
            require(paste.keys() == smd, "Paste flashes")
            for xy in smd:
                require(paste[xy].bounding_box() == copper[xy].bounding_box(), f"Stencil size {xy}")
    return [
        f"{name} rev {revision} | KiCad {pcb.GetBuildVersion()} and Gerbonara {version('gerbonara')}",
        f"{w} x {h} mm centerline. Two 35 um outer layers on FR4, 1.6 mm stack and ENIG in job.",
        f"{len(fps)} references reconciled to BOM and placement, including {smt_count} surface mount parts.",
        f"{len(pins)} X2 pad identities and net names match CAD. Both copper layers and mask openings checked.",
        f"{len(pth)} plated drills (vias = {len(vias)}), {len(npth)} NPTH and {len(smd)} top paste apertures checked.",
        f"{len(board.GetTracks()) - len(vias)} track strokes and every filled polygon perimeter matched CAD.",
        f"{len(notes)} G90 post-header advisories. Absolute mode precedes drill data. All coordinates matched.",
        "Limited file comparison. Supplier CAM, finished dimensions, assembly fit and test remain open.",
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh checks/CAM.txt")
    args = parser.parse_args()
    report = "\n".join(check()) + "\n"
    print(report, end="")
    path = Path("checks/CAM.txt")
    if args.write:
        path.write_text(report, encoding="utf-8")
    else:
        require(path.read_text(encoding="utf-8") == report, "Stale CAM report")
