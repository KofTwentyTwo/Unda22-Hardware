"""Verify fixed Series A geometry and prove common control placement."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def require(test,why):
    if not test:raise ValueError(why)

def check(reg):
    p=reg['panel']
    g=reg['glass']
    k=reg['dial']
    b=reg['button']
    j=reg['phones']
    h=reg['housing']
    require(reg['units']=='mm' and reg['revision']=='A','Wrong dimension register')
    require((p['width'],p['height'],p['depth'],p['pitch'],p['rise'],p['axis'])==(108,41,150,110,44.45,20.5),'Grid')
    require(p['controlX']==[13,32,54.5,87] and p['controlX'][-1]+p['pitch']==197,'Shared columns')
    require(g['reveal']==5 and g['lip']==1 and g['bridge']==4 and
            g['height']+2*g['reveal']==p['height'] and g['width']+2*g['reveal']==p['width'],'Glass')
    require(reg['controls']=={'core':['J01','B01 MUTE','readout','K01'],
        'player':['B01 PLAY','B01 STAY','B01 MOVE','K01'],'power':['B01 POWER',None,None,None]},'Control substitution')
    require(k['id']=='K01' and k['gripDiameter']==24.62 and k['indexWidth']==1 and k['knurlCount']==40,'Use K01')
    require(k['stepDegrees']*(k['marks']-1)==300 and k['startDegrees']==-150 and k['marks']==25,'Scale')
    require(k['mpn']=='Alps Alpine RK09712200HA' and k['shaftLength']==20 and
            k['shaftAcrossFlat']==4.5 and k['bushingLength']==7,'Potentiometer')
    require(k['shaftDepth']+k['backClearance']-k['shaftLength']+k['shoulderSetback']>=1,
            'K01 shaft bottoms out')
    require(k['bushingLength']-k['shoulderSetback'] < -3,'Bushing projects through web')
    require(0 < k['shaftFlat']+k['shaftDiameter']/2-k['shaftAcrossFlat'] <= .06,'Key fit')
    require(k['hubLength']<k['shaftDepth'] and k['hubPocket']>k['hubDiameter'],'Hub')
    require(b['id']=='B01' and b['diameter']==10.56 and b['depth']==2.235 and b['pocketDiameter']==11.16,'Use B01')
    require(k['finish']==b['finish']=='graphite-matte-polymer' and reg['print']['body']=='extruded-aluminum','Material')
    require(0<j['localThickness']<=3.5 and p['controlX'][0]-j['reliefDiameter']/2>2,'Jack')
    require(p['depth']-p['thickness']-h['collar']-h['rear']==110 and h['collar']>=27,'Stock length')
    for s in h['stock'].values():
        for part in s['boards']:
            w,d,margin,hh=h['boards'][part]
            require(w<=s['outerWidth']-2*(s['wall']+h['slideGap']) and d<103 and margin>=4,'PCB fit')
            require(s['outerHeight']-2*s['wall']-h['slideGap']-8-1.6>hh,'Headroom')
    return True

if __name__=='__main__':
    src=ROOT/'design/industrial/series-a.json'
    reg=json.loads(src.read_text())
    check(reg)
    js=(ROOT/'website/series-a.js').read_text(encoding='utf8').strip().removesuffix(';')
    if json.loads(js.split('=',1)[1])!=reg:raise ValueError('Website design register differs')
    stock=json.loads((ROOT/'design/industrial/u-case-1.json').read_text())
    ui=(ROOT/'website/u-case.js').read_text(encoding='utf8').strip().removesuffix(';')
    if json.loads(ui.split('=',1)[1])!=stock:raise ValueError('Website rail drawing differs')
    dock=json.loads((ROOT/'design/industrial/dock.json').read_text(encoding='utf8'))
    view=(ROOT/'website/dock.js').read_text(encoding='utf8').strip().removesuffix(';')
    if json.loads(view.split('=',1)[1])!=dock:raise ValueError('Website dock differs')
    require(dock['caseHeight']==stock['height'] and dock['pitch']==stock['pitch'],'Dock pitch')
    require(abs(stock['height']+dock['pad']-dock['deskStep'])<1e-6,'Desktop spacing')
    if stock['width']!=reg['panel']['width'] or stock['pitch']!=reg['panel']['pitch']:
        raise ValueError('Stock rail pitch no longer matches control positions')
    require(abs(dock['outer']-dock['carrierBack']-dock['retainer']['lugEnd']-
                dock['retainer']['washer'])<1e-6,'Lug to carrier gap')
    require(abs(dock['rackStep']-stock['rackPitch'])<1e-6,'Rack pitch')
    require(dock['rackStep']-stock['height']-.1>=.14,'Rack tolerance')
    require(dock['bridge']['centers']==2*stock['pitch'],'Bridge centers')
    require(set(stock['tray']['boardRearByModule'])==set(reg['housing']['boards']),'Tray variants')
    tests=[('button','diameter',8),('glass','reveal',6),('dial','indexWidth',0),
           ('controls','power',['B02 POWER']),('panel','axis',21),('dial','stepDegrees',11.25),
           ('dial','shoulderSetback',3),('dial','shaftFlat',2.1),('dial','shaftDepth',9)]
    for key,field,bad in tests:
        modified=json.loads(src.read_text())
        modified[key][field]=bad
        try:check(modified)
        except ValueError:continue
        raise ValueError('Undetected change in '+field)
    print(f'Series A and U-Case registers agree. {len(tests)} negative control tests passed.')
