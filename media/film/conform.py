"""Conform 30 fps source renders to the 120 second Blue Hour film."""
from pathlib import Path
import subprocess as sp
import os, sys
base=Path(os.environ.get('UNDA_RENDER_WORK',Path(__file__).resolve().parent)).resolve()
source=base/'moving'
master=base/'pcb-edit'
edit=master/'sections'
edit.mkdir(exist_ok=True,parents=True)
args=['ffmpeg','-nostdin','-v','error','-y']
def command(cmd):
    sp.run(args+list(map(str,cmd)),check=True)
# Input zero is 08:16 in the original composition. Each number is a native 30 Hz frame.
cuts=[(720,'desk.png'),(825,'desk.jpg'),(960,'dorm'),(1050,'core.jpg'),(1260,'coreboard.jpg'),
      (1380,'bare'),(1440,'board.jpg'),(1590,'assembly.jpg'),(1770,'meter.jpg'),(1935,'spectrum'),
      (2070,'spectrum.jpg'),(2220,'scope.jpg'),(2370,'engineer.jpg'),(2550,'stage'),
      (2820,'solo.jpg'),(3000,'shelf.jpg'),(3150,'front.jpg'),(3300,'powerboard.jpg'),
      (3405,'power.jpg'),(3480,'desk.jpg'),(3615,'rack.jpg'),(3750,'amp.jpg'),(3900,'rack.jpg'),
      (4050,'listening.jpg'),(4170,'desk.jpg'),(4320,'finish')]
files=[]
for (start,key),(end,_) in zip(cuts,cuts[1:]):
    dur=end-start
    filename=edit/f'{start:04d}.mp4'
    files.append("file '"+filename.name+"'")
    if filename.is_file() and '--redo' not in sys.argv:
        old=sp.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames',
                   '-of','csv=p=0',filename],capture_output=True,text=True)
        if old.returncode==0 and old.stdout.strip()==str(dur):continue
    w='1920:1080';flt='scale='+w+':out_color_matrix=bt709:out_range=limited:flags=lanczos'
    if '.' in key:
        kind,suffix=key.split('.')
        footage=base/'film' if kind in ('coreboard','board','powerboard') else source
        if start in (3480,3615,3900):footage=base/'pcb-motion'
        if not all((footage/f'{kind}-{i:04d}.{suffix}').is_file() for i in range(start,end)):
            print('Awaiting',key,start,flush=True);continue
        inputs=['-f','image2','-framerate','30','-start_number',start,'-i',footage/f'{kind}-%04d.{suffix}']
    elif key in ('dorm','bare'):
        img=base/'u-stills'/'dorm-1020.png' if key=='dorm' else base/'stills'/'board-1410.png'
        if not img.is_file():continue
        inputs=['-loop','1','-framerate','30','-i',img]
    else:
        inputs=['-ss',f'{start/30:.6f}','-i',base/'long'/(key+'.mp4')]
        if key=='spectrum':
            flt="scale=1776:536:flags=lanczos,pad=1920:1080:72:194:0x05060a"
    if start==3150:flt='scale=1456:819:out_color_matrix=bt709:out_range=limited:flags=lanczos,pad=1920:1080:232:46:0x07080b'
    command(inputs+['-map','0:v:0','-an','-frames:v',dur,'-vf',flt+',setsar=1,format=yuv420p',
        '-r',30,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-c:v','libx264','-preset','veryfast','-crf',11,'-threads',8,'-g',30,'-map_metadata','-1',filename])
    frames=int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',filename]))
    assert frames==dur,(frames,dur)
    print('Conformed',start,key,dur,flush=True)
if any(not (edit/f'{start:04d}.mp4').exists() for start,_ in cuts[:-1]):
    sys.exit(0 if '--partial' in sys.argv else 'Missing source pictures')
(edit/'cut.txt').write_text('\n'.join(files)+'\n')
command(['-f','concat','-safe','0','-i',edit/'cut.txt','-ss','24','-t','120','-i',base/'long/audio.wav',
 '-map','0:v:0','-map','1:a:0','-t','120','-c:v','copy','-c:a','flac','-sample_fmt','s32','-map_metadata','-1',master/'clean.mkv'])
# Silent, unlettered assembly detail for the photo gallery.
command(['-i',edit/'3480.mp4','-i',edit/'3615.mp4',
 '-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0[clip]','-map','[clip]','-an',
 '-c:v','libx264','-preset','fast','-crf',17,'-pix_fmt','yuv420p',
 '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
 '-movflags','+faststart',master/'rear-dock.mp4'])
print('Cut complete')
