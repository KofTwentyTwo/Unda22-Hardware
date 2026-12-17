"""Render native scene frames. Run in the film work directory."""
import sys
import subprocess as sp
from pathlib import Path

stills=[('dorm',1020,''),('board',1410,'bare')]
shots=[
 ('desk',720,825,'vu'),('desk',825,960,'hero2'),
 ('core',1050,1125,'jack'),('core',1125,1260,'level'),
 ('coreboard',1260,1380,''),('board',1440,1590,''),
 ('assembly',1590,1770,''),('meter',1770,1935,''),
 ('spectrum',2070,2220,''),('scope',2220,2370,''),
 ('engineer',2370,2550,''),('solo',2820,3000,''),
 ('shelf',3000,3150,''),('front',3150,3300,'guide'),
 ('powerboard',3300,3405,''),('power',3405,3480,''),
 ('amp',3750,3900,''),('rack',3900,4050,''),
 ('listening',4050,4170,''),('desk',4170,4320,'closing')]
def shoot(scene,frames,shot,still=False):
    opts=['--width','3840','--samples','48','--folder','stills','--quality','OPENIMAGEDENOISE'] if still else ['--width','1920','--samples','12','--folder','film']
    if shot:opts+=['--shot',shot]
    sp.run([sys.executable,'studio.py','--set',scene,'--frames',frames,*opts],check=True)
for scene,i,shot in stills:shoot(scene,str(i),shot,True)
for scene,a,b,shot in shots:shoot(scene,f'{a}:{b}',shot)
