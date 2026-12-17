import pcbnew
from design import *
b=pcbnew.LoadBoard(str(Path(name+'.kicad_pcb').resolve()))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(str(Path(name+'.kicad_pcb').resolve()),b)
