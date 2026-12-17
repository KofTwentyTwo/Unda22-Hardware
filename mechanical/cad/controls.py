"""K01 and B01 pre-production fit samples, in the front-panel coordinate system."""
import math

import cadquery as cq
import series_a as cad

K = cad.REG['dial']
B = cad.B
F = cad.FRONT


def socket(diameter, flat, back, depth):
    shaft = cad.axial(0, back-depth, 0, diameter/2, depth+.2)
    return shaft.cut(cad.block(12, depth+1, 6, 0, back-depth-.5, flat))


def build():
    cad.OUT = cad.ROOT/'mechanical/fit-study'
    # Four vertices per flute give a wide raised land and a printable valley.
    radius = K['gripDiameter']/2
    outline = []
    for i in range(K['knurlCount']):
        for fraction, recess in ((0,0), (.36,0), (.60,K['knurlDepth']), (.76,K['knurlDepth'])):
            a = (i+fraction)*math.tau/K['knurlCount']
            outline.append(((radius-recess)*math.cos(a), (radius-recess)*math.sin(a)))
    front = -K['depth']
    back = -K['backClearance']
    dial = cq.Workplane('XZ',origin=(0,back,0)).polyline(outline).close().extrude(back-front)
    dial = dial.cut(socket(K['shaftDiameter'],K['shaftFlat'],back,K['shaftDepth']))
    dial = dial.cut(cad.block(K['indexWidth'], .64, K['markTo']-K['markFrom'],
                              0, front-.16, K['markFrom']))
    cad.emit('controls','K01',dial)
    cap = cad.axial(0,-B['depth'],0,B['diameter']/2,F+B['depth']+.2)
    cap = cap.edges('<Y').fillet(B['faceInset'])
    cap = cap.union(cad.axial(0,F,0,B['flangeDiameter']/2,B['flangeThickness']))
    cad.emit('controls','B01',cap)
    coupon = cad.block(92,F,20,0,0,-10).edges('|Y').fillet(2)
    for i, extra in enumerate((-.2,0,.2)):
        coupon = coupon.cut(cad.axial(-36+16*i,-1,0,(B['pocketDiameter']+extra)/2,F+2))
        trial = socket(K['shaftDiameter']+extra,K['shaftFlat']+extra/2,F,F+1)
        coupon = coupon.cut(trial.translate((11+13*i,0,0)))
    # Mark the small-bore end with a notch.
    coupon = coupon.cut(cad.axial(-46,-1,0,2,F+2))
    cad.emit('controls','fit-strip',coupon)


if __name__ == '__main__':
    build()
