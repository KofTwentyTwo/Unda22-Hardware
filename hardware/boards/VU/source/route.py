"""Offline grid router for this board. Output is verified separately with KiCad DRC."""
from design import *
import heapq, json, math, time
G=5
W,H=92*G,99*G
N=W*H
via_r=.42
trace_r=.15
line=[0]*(N*2)
via=[0]*N
points={}
def mark(x,y,r,net,side=None,rect=None,pad=False):
    px=round(x*G)
    py=round(y*G)
    a,b=rect if rect else (0,0)
    dr=math.ceil((r+via_r+.31+max(a,b))*G)+1
    q=(r+trace_r+.27)**2
    z=(r+via_r+.28)**2
    for j in range(max(0,py-dr),min(H,py+dr+1)):
        d=max(0,abs(j/G-y)-b)**2
        for i in range(max(0,px-dr),min(W,px+dr+1)):
            k=i+W*j
            t=d+max(0,abs(i/G-x)-a)**2
            if t<q:
                if side!=1:
                    line[k]=net if line[k] in (0,net) else -1
                if side!=0:
                    line[k+N]=net if line[k+N] in (0,net) else -1
            if t<z:
                via[k]=net if not pad and via[k] in (0,net) else -1
def pid(a):
    return a['ref']+'.'+a['num']
for p in parts.values():
    for a in p['pads']:
        net=nets.index(a['net']) or -1
        rect=(a['w']/2,a['d']/2) if a['shape']!='circle' else None
        r=0 if rect else a['w']/2
        if net==-1:
            r=3.8
        mark(a['x'],a['y'],r,net,None if a['hole'] else 0,rect,True)
        points[pid(a)]=a
for j in range(H):
    for i in range(W):
        if min(i,j,W-i,H-j)<7:
            line[i+j*W]=line[i+j*W+N]=via[i+j*W]=-1
segments=[]
vias=[]
def seg(net,x,y,x1,y1,s):
    if (x,y)!=(x1,y1):
        segments.append([nets[net], *(round(k,5) for k in (x,y,x1,y1)),s,trace_r*2])
def drill(net,x,y):
    vias.append([nets[net],round(x,5),round(y,5)])
    mark(x,y,via_r,net,pad=True)
# Stitch each front-side ground pad to the return plane independently.
gn=nets.index('GND')
for a in pins['GND']:
    if a['hole']:
        continue
    x,y=a['x'],a['y']
    dx=1.70 if a['ref'].startswith('U') else -1.80
    assert not via[round((x+dx)*G)+round(y*G)*W],pid(a)
    seg(gn,x,y,x+dx,y,0)
    drill(gn,x+dx,y)
    for j in range(11):
        mark(x+dx*j/10,y,trace_r,gn,0)
dirs=[1,W+1,W,W-1,-1,-W-1,-W,1-W]
def path(a,b):
    net=nets.index(a['net'])
    sx,sy=round(a['x']*G),round(a['y']*G)
    ex,ey=round(b['x']*G),round(b['y']*G)
    start=sx+sy*W
    end=ex+ey*W
    seen={}
    prev={}
    heap=[]
    for s in ([0,1] if a['hole'] else [0]):
        k=start+s*N
        seen[k]=s
        heap.append((s,s,k,0))
        prev[k]=None
    while heap:
        _,dist,k,h=heapq.heappop(heap)
        if dist>seen[k]:
            continue
        if k%N==end and (k<N or b['hole']):
            break
        for d in dirs:
            l=k+d
            if line[l] not in (0,net):
                continue
            v=dist+(10 if d in (1,-1,W,-W) else 14)+(18 if h and h!=d else 0)+(1 if l>=N else 0)
            if seen.get(l,9999999)<=v:
                continue
            seen[l]=v
            prev[l]=k
            u=l%N
            ix,iy=abs(ex-u%W),abs(ey-u//W)
            heur=10*max(ix,iy)+4*min(ix,iy)
            heapq.heappush(heap,(v+heur,v,l,d))
        if via[k%N] in (0,net):
            l=k-N if k>=N else k+N
            v=dist+320
            if seen.get(l,9999999)>v:
                seen[l]=v
                prev[l]=k
                u=l%N
                ix,iy=abs(ex-u%W),abs(ey-u//W)
                heapq.heappush(heap,(v+10*max(ix,iy)+4*min(ix,iy),v,l,0))
    else:
        raise RuntimeError('unrouted '+pid(a)+' '+pid(b)+' '+a['net'])
    chain=[]
    while k is not None:
        chain.append(k)
        k=prev[k]
    last=None
    for i,k in enumerate(chain):
        u=k%N
        x,y,s=u%W/G,u//W/G,k//N
        mark(x,y,trace_r,net,s)
        if i in (0,len(chain)-1) or k-chain[i-1]!=chain[i+1]-k:
            if last:
                x0,y0,s0=last
                if s0==s:
                    seg(net,x0,y0,x,y,s)
                else:
                    drill(net,x,y)
            last=(x,y,s)
tasks=[]
for net,pp in pins.items():
    if net in ('','GND'):
        continue
    done,remain=[pp[0]],list(pp[1:])
    while remain:
        d,_,_,a,b=min((math.hypot(a['x']-b['x'],a['y']-b['y']),pid(a),pid(b),a,b) for a in done for b in remain)
        tasks.append((d,pid(a),pid(b)))
        done.append(b)
        remain.remove(b)
t=time.time()
for d,a,b in sorted(tasks,key=lambda t: (not points[t[1]]['net'].endswith(('LIM0','LIM1','LIM2','LIM3','LIM4','LIM5')), t)):
    path(points[a],points[b])
print('Routed',len(tasks),'pairs with',len(segments),'segments and',len(vias),'vias in',round(time.time()-t,2),'s')
Path('source/routes.json').write_text(json.dumps([segments,vias],indent=1))
