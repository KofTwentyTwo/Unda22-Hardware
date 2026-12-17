// Unda22 manual. Coordinates on the front plane are millimetres.
// Front and oblique views share panel geometry. Control positions are studies.
(() => {
  const rep=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('');
  const g=(x,y,data,a='')=>'<g transform="translate('+x+' '+y+')" '+a+'>'+data+'</g>';
  const box=(x,y,w,h,r=.6,a='')=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" '+a+'/>';
  const c=(x,y,r,a='')=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" '+a+'/>';
  const line=(d,w=.44,fill='none',opts='')=>'<path d="'+d+'" stroke-width="'+w+'" fill="'+fill+'" '+opts+'/>';
  const type=(x,y,t,z=3,anchor='middle',opts='')=>'<text x="'+x+'" y="'+y+'" font-family="Scale, monospace" font-size="'+z+'" fill="currentColor" stroke="none" text-anchor="'+anchor+'" '+opts+'>'+t+'</text>';
  const ink='fill="currentColor"',paper='var(--sheet,#f6f4ed)',face='fill="'+paper+'"';
  const std=window.UNDA_SERIES_A;
  const {pitch,width:single,height,rackPitch,ends}=window.UNDA_U_CASE;
  const {reveal:trim,bridge,lip}=std.glass;
  const K=std.dial,B=std.button,J=std.phones;
  const screenWidth=single-2*trim, screenHeight=std.glass.height;
  const meterWidth=(screenWidth-bridge)/2, axis=std.panel.axis;
  // Keep the existing face artwork centered on the rail, without scaling the glass or controls.
  const offset=(height-std.panel.height)/2;
  const controls=std.panel.controlX;
  const w=k=>['player','power','amp','vent'].includes(k)?pitch+single:single;
  // All primary glass openings share two datums, even on the two-bay Player.
  function bezel(x=trim,width=screenWidth){
    return box(x,trim,width,screenHeight,1.2)+
      box(x+lip,trim+lip,width-2*lip,screenHeight-2*lip,.6,'stroke-width=".27"');
  }
  function wrap(kind,vb,contents,extra=''){
    return '<svg class="'+kind+'" xmlns="http://www.w3.org/2000/svg" viewBox="'+vb+'" aria-hidden="true" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" fill="none" stroke-width=".47" '+extra+'>'+contents+'</svg>';
  }
  function dial(x,y,iso){
    const r=K.gripDiameter/2;
    const shift=iso?-2:0;
    return g(x,y,
      type(0,17.8,'LEVEL',2.12)+c(0,0,r+.35,'stroke-width=".72" '+face)+
      (iso?rep(21,i=>line('M'+(r*Math.cos(i*Math.PI/24))+' '+(r*Math.sin(i*Math.PI/24))+'l-2 1.5',.28)):'')+
      g(shift,iso?1.5:0,c(0,0,r,face+' stroke-width=".72"')+
      rep(K.knurlCount,i=>line('M0 -'+r+'v1.1',.24,'none','transform="rotate('+i*360/K.knurlCount+')"'))+
      c(0,0,r-1.25)+c(0,0,r-1.85,'stroke-width=".25"')+
      line('M3.86 -4.19L7.30 -7.96',.86)));
  }
  function button(name){
    const icon={
      PLAY:line('M-1.3 -2.2v4.4l3.7-2.2Z',.35,'currentColor'),
      STAY:line('M-1.3 -2v4M1.3 -2v4',.9),
      MOVE:line('M1.5 -2v4',.9)+line('M1 0l-2.7-2v4z',.35,'currentColor'),
      MUTE:line('M-2.1 -.7h.7l1.1-.9v3.2l-1.1-.9h-.7z',.32,'currentColor')+line('M.55 -.88l1.76 1.76M.55 .88l1.76-1.76',.44),
      POWER:line('M-.9 -1.4a1.75 1.75 0 1 0 1.8 0M0 -2.2v2.3',.51)
    };
    return c(0,0,B.diameter/2,face)+c(0,0,B.diameter/2-B.faceInset-.32)+icon[name]+type(0,11.8,name,2.55);
  }
  function meter(x,angle){
    return bezel(x,meterWidth)+g(x,axis-14.25,
      line('M5 13.7q18-10 37 0',.5)+line('M31 9.5Q36 10.4 42 13.7',1.1)+
      rep(25,i=>line('M23.5 8.8 v-'+(i%3===0?2.3:1.2),.31,'none','transform="rotate('+(i*2.6-31.2)+' 23.5 44.8)"'))+
      ['–20','–7','–3','0','+3'].map((t,j)=>type([6,14,23.5,33,41][j],[10.5,7,5.6,7,10.5][j],t,2.55)).join('')+
      type(23.5,20,'VU',3.7)+line('M23.5 27.5 v-19.5',.67,'none','transform="rotate('+angle+' 23.5 27.5)"')+line('M20 27.5q3.5 -5 7 0z',.5,'currentColor'));
  }
  function signal(){
    return bezel()+
      rep(12,i=>line('M'+(9+5*i)+' 7v27',.16,'none','stroke-dasharray=".6 1.15"'))+
      rep(2,j=>line('M7 '+(13.7+14*j)+'H68',.2)+line(rep(144,i=>(i?'L':'M')+(7+.419*i).toFixed(2)+' '+(13.5+j*14+3.25*Math.sin(i*.142+j)+1.5*Math.sin(i*.71)+.98*Math.cos(i*1.92)).toFixed(2)),.54))+
      c(85.5,axis,13.3)+line('M71 20.5h29M85.5 7v27M76 11l19 19M76 30l19-19',.26)+
      line(rep(116,i=>(i?'L':'M')+(85.5+6.2*Math.sin(i*.2)+2.3*Math.cos(i*.65)).toFixed(2)+' '+(20.5-9.1*Math.sin(i*.2)+1.7*Math.cos(i*.47)).toFixed(2)),.25);
  }
  function front(k,iso=false){
    let fig='';
    switch(k){
      case 'vu':fig=meter(trim,-18)+meter(trim+meterWidth+bridge,19);break;
      case 'spectrum':fig=bezel()+
        rep(24,i=>{const h=[5,9,11,16,23,18,21,13,16,9,11,8,7,14,17,15,12,14,9,7,6,8,4,2][i];return box(8+i*3.91,32-h,2.25,h,.02,ink)+line('M'+(8+i*3.91)+' '+(30.4-h)+'h2.25',.63)});break;
      case 'scope':fig=signal();break;
      case 'core':fig=g(controls[0],axis,c(0,0,J.washerDiameter/2)+line('M7.26 .97L2.77 6.8L-4.47 5.81L-7.26 -.97L-2.77 -6.8L4.47 -5.81Z',.48,paper)+c(0,0,4.76)+c(0,0,J.sleeveID/2,ink)+type(0,11.8,'PHONES',2.55))+
        g(controls[1],axis,button('MUTE'))+
        g(controls[2],axis,box(-12.5,-6.5,25,13,1,ink)+type(0,1.55,'−18 dB',4.3,'middle','style="fill:'+paper+'"'))+
        dial(controls[3],axis,iso);break;
      case 'player':fig=bezel()+
        type(10,12,'BLUE HOUR',3.3,'start')+type(98,12,'120 BPM',3.1,'end')+
        c(54,18,7.5,ink)+c(54,18,8.45,'stroke-width=".27"')+line('M6 19l6-1 8 5 6-3 8 4 7 1 4 1 10 1 12-1 7-2 9-4 5 1 8-6 6 4M6 27h96',.49)+
        rep(4,i=>line('M'+(39+i*3)+' '+(28.5+1.5*i)+'h'+(30-i*6),.35))+
        g(pitch,0,rep(3,i=>g(controls[i],axis,button(['PLAY','STAY','MOVE'][i])))+dial(controls[3],axis,iso));break;
      case 'amp':fig=type(12,22,'STEREO POWER AMPLIFIER',3.75,'start')+rep(2,i=>type(77+13*i,16,i?'R':'L',3.4)+c(77+13*i,axis,1.5))+rep(27,i=>box(104.1+i*3.8,11,1.8,19,.8,ink));break;
      case 'power':fig=g(controls[0],axis,button('POWER'))+rep(6,i=>c(84+i*10,axis,1.5)+type(84+i*10,28,i+1,2.5))+type(64,21.8,'DC',3.5)+type(178,21.7,'DC DISTRIBUTION',3.12);break;
      default:fig=rep(k==='vent'?52:24,i=>box(8+i*3.94,12,1.5,16,.65));break;
    }
    const {sideMargin:s,topMargin:t,rim,screwOffset:d,screwThrough:bore}=ends;
    const columns = k==='player' ? [d,single-d,pitch+d,w(k)-d] : [d,w(k)-d];
    const fixing = columns.map(x=>[d,height-d].map(y=>
      c(x,y,ends.headKeepout/2,face)+c(x,y,bore/2)).join('')).join('');
    return box(s,t,w(k)-2*s,height-2*t,ends.corner,face+' stroke-width=".6"')+
      box(s+rim,t+rim,w(k)-2*(s+rim),height-2*(t+rim),1.1,'stroke-width=".28"')+
      fixing+g(0,offset,fig);
  }
  function speaker(){
    return box(0,0,175,300,14,face+' stroke-width="2"')+box(8,8,159,284,10,'stroke-width="1.35"')+
      [0,1].map((k)=>g(87.5,k?201:79,
        (k?[73,70,66,57,55,22,20]:[45,43,31,24,16,13]).map((r,i)=>c(0,0,r,'stroke-width="'+(i===1?'2.5':'1.2')+'"')).join('')+
        rep(6,i=>g((k?68:38)*Math.cos(i*Math.PI/3),(k?68:38)*Math.sin(i*Math.PI/3),c(0,0,1.3,ink))))).join('');
  }

  function portrait(k,pair=true){
    if(k==='monitor')return wrap('speaker','-2 -2 '+(pair?385:179)+' 304',speaker()+(pair?g(206,0,speaker()):''));
    return wrap('unit','-1 -1 '+(w(k)+2)+' '+(height+2),front(k));
  }
  function frame(rows,n,rack){
    const rowHeight=rack?rackPitch:window.UNDA_DOCK.deskStep;
    const width=n*pitch, frameHeight=rows.length*rowHeight, ear=rack?21.3:2;
    // A rack centers the case in one U. On the desk the pads sit below each row.
    const rowInset=rack?(rowHeight-height)/2:0, gap=pitch-single;
    let art=rack?box(0,0,width+2*ear,frameHeight,1.25,'stroke-width="1"'):'';
    if(rack)art+=[0,width+ear].map((sx,j)=>g(sx,0,box(0,0,ear,frameHeight,1)+rep(rows.length*2,i=>{
      const h=rackPitch*Math.floor(i/2)+(i%2?38.1:6.35),x=j?12.55:8.75;
      return box(x-6,h-4,12,8,3)+c(x,h,3.65)+line('M'+x+' '+(h-2)+'v4m-2 -2h4',.7);
    }))).join('');

    rows.forEach((row,i)=>{
      let x=ear+gap/2;
      const y=i*rowHeight+rowInset;
      for(const k of row){
        art+=g(x,y,front(k));
        if(!rack)for(const pad of [19,w(k)-19])art+=box(x+pad-7.6,y+height,15.2,rowHeight-height,.45,ink);
        x+=w(k)+gap;
      }
    });
    return wrap('frame','-1 -1 '+(width+2*ear+2)+' '+(frameHeight+2),art,'style="width:'+((width+2*ear)*2.1)+'px"');
  }
  // Cabinet projection has a shortened depth axis. Dimension labels refer to the case.
  function cover(){
    const side=(y)=>g(0,y,line('M218 0L285.5 -48V-3.8L218 44.2Z',.8,paper)+line('M220 -1v43M283 -46v43',.32)+
      line('M221 10l61 -43.38M221 12l61 -43.38M221 31l61 -43.38M221 33l61 -43.38',.45));
    let art=box(8,132.9,24,4,1.1,ink)+box(185,132.9,24,4,1.1,ink)+line('M267 92v6l8-5v-6Z',.5,'currentColor');
    const rows=[['player'],['vu','scope'],['spectrum','core']];
    for(let r=2;r>=0;r--){
      const y=44.45*r;
      art+=side(y)+g(0,y,line('M0 0L67.5 -48H285.5L218 0Z',.8,paper)+line('M2 -1.5H220',.3)+
        rows[r].map((k,i)=>g(i*110,0,front(k,true))).join(''));
    }
    // Seams of the two stock kits and their 2 mm separation.
    art+=line('M8.5 0l67.5 -48M99.5 0l67.5 -48M108 0l67.5 -48M110 0l67.5 -48M118.5 0l67.5 -48M209.5 0l67.5 -48',.4);
    // Actual case width and depth, with extension lines kept clear of the outline.
    art+=line('M67.5 -50v-12M285.5 -50v-12M67.5 -58h86M199 -58h86.5M65.5 -56l4-4M283.5 -56l4-4',.36)+
      type(176.5,-56.15,'218 mm',6.2)+
      line('M219 132l9 12M287 83l9 12M226 141l20-14.2M273 107.6l20.5-14.6M226 143.3v-5M293.5 95.3v-5',.36)+
      g(259.75,117,type(0,1.85,'169.6 mm',5.2,'middle','transform="rotate(-35.42)"'))+
      line('M-3 0h-14M-3 44.2h-14M-13 0v6M-13 38.2v6M-15 2l4-4M-15 46.2l4-4',.36)+
      g(-13,22.1,type(0,1.7,'44.2 mm',5.3,'middle','transform="rotate(-90)"'))+
      line('M0 134v14M108 134v14M0 144h35M73 144h35M-2 146l4-4M106 146l4-4',.36)+type(54,146,'108 mm',6.1);
    return wrap('assembly','-21 -66 326 217',art);
  }
  function elevation(){
    const right=trim+screenWidth, dialX=pitch+controls[3];
    const art=front('player')+
      g(0,44.45,front('vu')+g(pitch,0,front('scope')))+
      g(0,88.9,front('spectrum')+g(pitch,0,front('core')))+
      '<g stroke="#9b3614">'+[trim,right,dialX].map(x=>
        line('M'+x+' -10V137',.63,'none','stroke-dasharray="2.4 1.1"')).join('')+
      line('M'+trim+' -7h'+screenWidth+' M3 -5l4-4M101 -5l4-4',.5)+'</g>'+
      type(single/2,-11.5,screenWidth+' mm',5.7)+type(dialX,-11.5,'LEVEL',4.4)+
      type(single/2,144,'5 mm sides',5.1)+type(dialX,144,'197 mm',5.1);
    return wrap('assembly','-6 -20 230 170',art);
  }
  window.UndaDrawing={portrait,frame,cover,elevation};
})();
