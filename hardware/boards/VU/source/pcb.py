"""Write board, library and KiCad project. Refill zones with fill.py after generating."""
from design import *
import json
save_tables()
segments,vias=json.loads(Path('source/routes.json').read_text())
lib=Path('Unda22.pretty')
lib.mkdir(exist_ok=True)
Path('fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "Unda22")(type "KiCad")(uri "${KIPRJMOD}/Unda22.pretty")(options "")(descr "Unda22 VU Rev A")))\n')
Path('sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Unda22")(type "KiCad")(uri "${KIPRJMOD}/Unda22.kicad_sym")(options "")(descr "Unda22 VU Rev A")))\n')
Path(name+'.kicad_pro').write_text(json.dumps(dict(meta=dict(filename=name+'.kicad_pro',version=1),board=dict(design_settings=dict(rules=dict(min_clearance=.2,min_copper_edge_clearance=.4,min_track_width=.2,min_via_diameter=.7,min_through_hole_diameter=.3,min_via_annular_width=.15))),net_settings=dict(classes=[dict(name="Default",clearance=.2,track_width=.3,via_diameter=.84,via_drill=.4)],meta=dict(version=3))),indent=2))
def stroke(w=.15):
    return f'(stroke (width {w}) (type solid))'
def font(sz=.9,t=.14):
    return f'(effects (font (size {sz} {sz})(thickness {t})))'
def footprint(p,inlib=False):
    k=p['kind']
    ref=p['ref']
    w,d=p['w']/2,p['d']/2
    tx,ty=p['tx'],p['ty']
    if inlib:
        s=[f'(footprint "{k}" (version 20240108) (generator "pcbnew")(layer "F.Cu")']
    else:
        s=[f'(footprint "Unda22:{k}" (layer "F.Cu")(uuid "{uid("fp/"+ref)}")(at {xy(p["x"],p["y"])})']
    val=k if inlib else p['val']
    hide='(hide yes)' if k=='M3' else ''
    s.append(f'(property "Reference" "{"REF**" if inlib else ref}" (at {xy(tx,ty)}) (layer "F.SilkS") {hide} {font()})')
    s.append(f'(property "Value" "{val}" (at 0 {d+1.5})(layer "F.Fab")(hide yes){font()})')
    if not inlib:
        s.append(f'(path "/{uid("sym/"+ref)}")')
    s.append('(attr '+('smd' if k=='SOIC14' else 'through_hole')+')')
    def rect(a,b,c,e,layer='F.SilkS',t=.15):
        s.append(f'(fp_rect (start {xy(a,b)})(end {xy(c,e)}) {stroke(t)} (fill none)(layer "{layer}"))')
    def line(a,b,c,e,layer='F.SilkS'):
        s.append(f'(fp_line (start {xy(a,b)})(end {xy(c,e)}) {stroke()} (layer "{layer}"))')
    def circle(x,y,r,layer='F.SilkS'):
        s.append(f'(fp_circle (center {xy(x,y)})(end {xy(x+r,y)}) {stroke()} (fill none)(layer "{layer}"))')
    if k.startswith('C_Radial') or k in ('Probe','M3'):
        circle(0,0,w+.2)
        circle(0,0,w,'F.Fab')
        if k.startswith('C_Radial'):
            line(-w+.6,-1.9,-w+1.8,-1.9)
            line(-w+1.2,-2.5,-w+1.2,-1.3)
    else:
        rect(-w,-d,w,d,'F.Fab',.1)
        if k=='SOIC14':
            line(-1.55,-4.55,1.55,-4.55)
            line(-1.55,4.55,1.55,4.55)
            circle(-3.1,-4.8,.23)
        else:
            rect(-w-.1,-d-.1,w+.1,d+.1)
        if k.startswith('D_'):
            line(-w+.45,-d,-w+.45,d)
            line(-w+.75,-d,-w+.75,d)
        if k=='XH2':
            line(-3.3,-2.95,-3.3,2.2)
            line(3.3,-2.95,3.3,2.2)
            line(-3.3,2.2,3.3,2.2)
            line(-1.8,-2.9,-1.25,-2.2)
            line(-.7,-2.9,-1.25,-2.2)
    ew=max(w,max(abs(a['dx'])+a['w']/2 for a in p['pads']))
    ed=max(d,max(abs(a['dy'])+a['d']/2 for a in p['pads']))
    rect(-ew-.25,-ed-.25,ew+.25,ed+.25,'F.CrtYd',.05)
    for a in p['pads']:
        num=a['num']
        padtype='np_thru_hole' if k=='M3' else 'thru_hole' if a['hole'] else 'smd'
        layers='"*.Cu" "*.Mask"' if a['hole'] else '"F.Cu" "F.Paste" "F.Mask"'
        dr=f'(drill {a["hole"]})' if a['hole'] else ''
        rr='(roundrect_rratio .2)' if a['shape']=='roundrect' else ''
        net='' if inlib or not a['net'] else f'(net {nets.index(a["net"])} "/{a["net"]}")'
        s.append(f'(pad "{num}" {padtype} {a["shape"]}(at {xy(a["dx"],a["dy"])})(size {xy(a["w"],a["d"])}){dr}(layers {layers}) {rr}{net})')
    return '\n'.join(s)+')'
out=[f'''(kicad_pcb (version 20240108)(generator "pcbnew")
(general (thickness 1.6))
(paper "A4")
(title_block (title "Unda22 | Stereo VU driver")(rev "A")(comment 1 "Bench prototype | 12 V DC"))
(layers (0 "F.Cu" signal)(31 "B.Cu" signal)(34 "B.Paste" user)(35 "F.Paste" user)(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")(38 "B.Mask" user)(39 "F.Mask" user)(44 "Edge.Cuts" user)(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")(48 "B.Fab" user)(49 "F.Fab" user))
(setup (pad_to_mask_clearance 0))''']
for i,net in enumerate(nets):
    out.append(f'(net {i} "{"/" if net else ""}{net}")')
for p in parts.values():
    out.append(footprint(p))
    (lib/(p['kind']+'.kicad_mod')).write_text(footprint(p,True))
out.append('(gr_rect(start 0 0)(end 92 99)(stroke(width .1)(type solid))(fill none)(layer "Edge.Cuts"))')
def text(txt,x,y,size=1,t=.16):
    out.append(f'(gr_text "{txt}" (at {xy(x,y)})(layer "F.SilkS"){font(size,t)})')
for ch,x in [('L',23),('R',69)]:
    text('LINE '+ch+'    G',x-1.8,9.4)
    text(ch+'    +    -',x-.5,95)
    text('LED +   -',x+(12 if ch=='L' else -12),95)
    text(ch,x-12,70,3.3,.48)
    text('ABS',x,71)
    text('DRV',x-16,79)
text('+12V   G',55,5.5,.85,.13)
for lab,y in [('V+',55),('0V',61),('MID',67)]:
    text(lab,49.4,y,.85,.13)
text('UNDA22',46,78,1.65,.28)
text('VU / A',46,91,1.3,.22)
for net,x,y,xx,yy,side,width in segments:
    out.append(f'(segment(start {xy(x,y)})(end {xy(xx,yy)})(width {width})(layer "{"B" if side else "F"}.Cu")(net {nets.index(net)}))')
for net,x,y in vias:
    out.append(f'(via(at {xy(x,y)})(size .84)(drill .4)(layers "F.Cu" "B.Cu")(net {nets.index(net)}))')
for side in ['B','F']:
    out.append(f'''(zone(net {nets.index("GND")})(net_name "/GND")(layer "{side}.Cu")(hatch edge .5)
        (connect_pads yes(clearance .3))(min_thickness .25)(fill yes(thermal_gap .35)(thermal_bridge_width .4))
        (polygon(pts(xy .6 .6)(xy 91.4 .6)(xy 91.4 98.4)(xy .6 98.4))))''')
    for x,y in [(5,5),(87,5),(5,94),(87,94)]:
        out.append(f'''(zone(net 0)(net_name "")(layer "{side}.Cu")(hatch edge .5)
            (connect_pads(clearance 0))(min_thickness .25)
            (keepout(tracks not_allowed)(vias not_allowed)(pads allowed)(copperpour not_allowed)(footprints allowed))
            (polygon(pts(xy {x-3.8} {y-3.8})(xy {x+3.8} {y-3.8})(xy {x+3.8} {y+3.8})(xy {x-3.8} {y+3.8}))))''')
Path(name+'.kicad_pcb').write_text('\n'.join(out)+')\n')
