"""Extract render geometry from the routed design; keep KiCad originals intact."""
from pathlib import Path
import sys, os, tempfile, csv, subprocess
import pcbnew as k
src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
packages={
 'SOIC14':('Package_SO/SOIC-14_3.9x8.7mm_P1.27mm',0,0),
 'R_Axial_10':('Resistor_THT/R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal',-5.08,0),
 'D_DO35':('Diode_THT/D_DO-35_SOD27_P7.62mm_Horizontal',-3.81,0),
 'D_DO41':('Diode_THT/D_DO-41_SOD81_P10.16mm_Horizontal',-5.08,0),
 'C_Radial_8':('Capacitor_THT/CP_Radial_D8.0mm_P3.50mm',-1.75,0),
 'C_Radial_10':('Capacitor_THT/CP_Radial_D10.0mm_P5.00mm',-2.5,0),
 'C_Film_5':('Capacitor_THT/C_Rect_L7.0mm_W4.5mm_P5.00mm',-2.5,0),
 'C_Ceramic_2.5':('Capacitor_THT/C_Disc_D5.0mm_W2.5mm_P2.50mm',-1.25,0),
 'XH2':('Connector_JST/JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical',-1.25,.525),
 '3296W':('Potentiometer_THT/Potentiometer_Bourns_3296W_Vertical',2.54,0)
}
def model(p,file,x,y):
    lib,part=file.split('/')
    fp=Path(os.environ['KICAD9_3DMODEL_DIR'])/(lib+'.3dshapes')/(part+'.step')
    assert fp.exists(),fp
    md=k.FP_3DMODEL();md.m_Filename=str(fp)
    md.m_Offset.x=x;md.m_Offset.y=y;p.Models().push_back(md)
def render(name, file, origin):
    pcb=src/name/(file+'.kicad_pcb')
    with tempfile.TemporaryDirectory() as tmp:
        if name=='VU':
            placements={row['reference']:row for row in csv.DictReader((pcb.parent/'placement.csv').open())}
            board=k.LoadBoard(str(pcb))
            for p in board.GetFootprints():
                row=placements[p.GetReference()]
                assert abs(p.GetX()/1e6-float(row['center_x_mm']))<.01 and abs(p.GetY()/1e6-float(row['center_y_mm']))<.01
                if row['package'] in packages and not p.Models():model(p,*packages[row['package']])
            pcb=Path(tmp)/pcb.name
            k.SaveBoard(str(pcb),board)
        subprocess.run(['kicad-cli','pcb','export','glb','--user-origin',origin,'--force','--subst-models','--include-tracks','--include-pads','--include-zones','--include-silkscreen','--include-soldermask','--cut-vias-in-body','-o',str(out/(name+'.glb')),str(pcb)],check=True)
for name,file,origin in [('VU','Unda22-VU','0x0mm'),('Core','Core-A','100x65mm'),('Power','Unda22-Power','70x70mm')]:
    if len(sys.argv)==3 or name in sys.argv[3:]:render(name,file,origin)
