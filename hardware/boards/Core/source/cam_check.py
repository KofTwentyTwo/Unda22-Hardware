"""Re-read actual Gerber and Excellon outputs with Gerbonara 1.6.3."""
import warnings
from gerbonara import LayerStack
from gerbonara.graphic_objects import Flash
from design import root,parts
with warnings.catch_warnings(record=True) as notes:
    warnings.simplefilter("always")
    board=LayerStack.open(root/"fabrication")
    drills=list(board.drill_layers)
    xys={(round(p.x1,4),round(p.y1,4)) for p in board.outline.objects}
    assert xys=={(100,-65),(100,-135),(180,-65),(180,-135)}
    def flashes(objs):return {(round(o.x,3),round(o.y,3)) for o in objs if isinstance(o,Flash)}
    def coords(side,layer):return flashes(board.graphic_layers[side,layer].objects)
    pth=flashes(board.drill_pth.objects)
    npth=flashes(board.drill_npth.objects)
    assert len(pth)==54 and npth=={(104,-69),(104,-131),(176,-69),(176,-131)}
    t=coords('top','copper')
    b=coords('bottom','copper')
    assert pth==t&b and not npth&(t|b)
    smt=t-pth
    assert len(smt)==49 and smt==coords("top","paste")
    assert smt.issubset(coords("top","mask"))
    for side in ('top','bottom'):
        for obj in board.graphic_layers[side,'copper'].objects:
            if isinstance(obj,Flash) and '.P' in obj.attrs:
                ref,pin=obj.attrs['.P'][:2]
                assert obj.attrs['.N'][0].lstrip('/')==parts[ref].nets[int(pin)-1],(ref,pin)
assert all("G90 header statement found after end of header" in str(n.message) for n in notes)
lines=['Gerbonara 1.6.3 independent CAM import',
       '80 x 70 mm centerline profile. Four mounting holes agree with the mechanical drawing.',
       '54 plated centers coincide with flashes on both copper layers. No plated pad at any mounting center.',
       '49 SMT centers match the paste file and correspond to top mask openings.',
       'All emitted X2 pad net names agree with the design.',
       f'Parser advisories for G90 after the Excellon header in {len(notes)} files. KiCad specifies absolute mode before the first drill hit. Parsed locations matched the copper layers.',
       'This alignment check does not replace a fabricator DFM review or electrical testing.']
(root/"checks/CAM.txt").write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
