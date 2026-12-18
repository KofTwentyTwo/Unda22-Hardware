(() => {
  'use strict';
  const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
  const icon=name=>'<svg aria-hidden="true" class="ic"><use href="#i-'+name+'"/></svg>';
  const products=window.UNDA_PRODUCTS, draw=window.UndaDrawing;
  const find=id=>products.find(p=>p.id===id);
  $('#coverdiagram').innerHTML=draw.cover();
  const alignment=$('#elevation'), cover=$('#coverdiagram'), obliqueLabel=cover.getAttribute('aria-label');
  alignment.onclick=()=>{
    const straight=alignment.getAttribute('aria-pressed')==='false';
    alignment.setAttribute('aria-pressed',String(straight));
    alignment.textContent=straight?'Show perspective':'Check alignment';
    cover.innerHTML=straight?draw.elevation():draw.cover();
    cover.setAttribute('aria-label',straight?'Front elevation. The Player screen, VU pair and Spectrum span the same 98 mm. The level knobs align at 197 mm from the left.':obliqueLabel);
    $('#alignment-note').hidden=!straight;
  };
  $('#fitdiagram').innerHTML='<svg aria-hidden="true" viewBox="-4 -1 252 140" fill="none" stroke="currentColor" stroke-width=".6"><rect x="0" y="19" width="218" height="44.2" rx="1"/><rect x="0" y="63.45" width="108" height="44.2" rx="1"/><rect x="110" y="63.45" width="108" height="44.2" rx="1"/><path stroke-width=".38" d="M0 1v16M218 1v16M0 8h94m30 0h94M-2 10l4-4m214 4 4-4M0 107v17m108-17v17m2-17v17m108-17v17M0 117h40m28 0h40m2 0h40m28 0h40M-2 119l4-4m104 4 4-4m-2 4 4-4m104 4 4-4M221 19h17m-17 44.2h17m-6-44.2v12m0 20v12.2m-2-42.2 4-4m-4 48.2 4-4"/><g font-family="Scale,monospace" font-size="7.1" text-anchor="middle" fill="currentColor" stroke="none"><text x="109" y="10.6">218</text><text x="54" y="119.5">108</text><text x="164" y="119.5">108</text><text x="232" y="43.3">44.2</text><text x="109" y="42">Player</text><text x="54" y="86">VU</text><text x="164" y="86">Core</text></g></svg>';
  // RMS envelope from the first three seconds of the Blue Hour study.
  const envelope=[2,2,2,3,4,3,4,5,5,5,6,7,7,8,6,19,16,15,12,9,10,10,9,9,10,9,9,9,9,7,18,13,15,11,11,11,8,7,8,9,8,8,7,8,6,20,18,11,13,12,9,9,9,10,9,9,10,9,9,7,20,18,14,14,10,10,9,9,9,9,9,10,8,9,6,18,14,16,11,11,12,9,9,8,9,9,8,8,7,6];
  $('.soundline').innerHTML='<svg viewBox="0 0 270 44" preserveAspectRatio="none" stroke="currentColor" stroke-width="1.9">'+envelope.map((amp,i)=>'<path d="M'+(3*i+1)+' '+(22-amp)+'v'+amp*2+'"/>').join('')+'</svg>';
  const button=$('#navbtn'), nav=$('#nav');
  function menu(show){
    nav.classList.toggle('visible',show);
    button.setAttribute('aria-expanded',String(show));
    button.setAttribute('aria-label',show?'Close menu':'Open menu');
    button.innerHTML=icon(show?'close':'menu');
    if(show)nav.querySelector('a').focus();
  }
  button.onclick=()=>menu(!nav.classList.contains('visible'));
  document.addEventListener('click',e=>{ if(!e.composedPath().includes(button)&&nav.classList.contains('visible')) menu(false) });
  document.addEventListener('keydown',e=>{ if(e.key==='Escape' && nav.classList.contains('visible')){menu(false);button.focus()} });
  document.addEventListener('focusin',e=>{
    if(nav.classList.contains('visible')&&!nav.contains(e.target)&&e.target!==button) menu(false);
  });
  const sections=all('main > section');
  function highlight(){
    const bottom=window.scrollY+window.innerHeight>=document.documentElement.scrollHeight-2;
    const current=bottom?sections.at(-1):sections.filter(s=>s.getBoundingClientRect().top<155).at(-1);
    all('#nav a').forEach(a=>a.hash==='#'+current?.id?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'));
  }
  addEventListener('scroll',highlight,{passive:true});
  addEventListener('resize',highlight);
  new ResizeObserver(highlight).observe(document.body);
  highlight();

  // The three transports share one recording. A click is always needed for the first play.
  const deck=window.undaPlayer, track=deck?.audio;
  const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
  const cues=all('[data-cue]');
  function transport(){
    const playing=!track.paused&&!track.ended, t=track.currentTime;
    const label=playing?'Pause Blue Hour':(t>0&&!track.ended?'Resume Blue Hour':'Play Blue Hour');
    const hero=$('#hero-play'),mini=$('.miniplayer');
    const glyph=playing?'#i-pause':'#i-play';
    if(hero.querySelector('use').getAttribute('href')!==glyph){
      for(const use of all('[data-play] use'))use.setAttribute('href',glyph);
    }
    hero.setAttribute('aria-label',label);
    $('#duration').textContent=t>0&&!track.ended?clock(t):'3:12';$('.soundline').style.setProperty('--played',(t/192*100)+'%');
    mini.setAttribute('aria-label',label);
    mini.hidden=!playing&&(t===0||track.ended);
    $('#clock').textContent=clock(t);
    cues.forEach((cue,i)=>{
      const from=Number(cue.dataset.cue),to=Number(cues[i+1]?.dataset.cue||192);
      if(t>=from&&t<to&&t>0)cue.setAttribute('aria-current','true');else cue.removeAttribute('aria-current');
      cue.style.setProperty('--progress',Math.min(1,Math.max(0,(t-from)/(to-from))));
    });
  }
  if(track){
    ['play','pause','ended','timeupdate','seeked'].forEach(ev=>track.addEventListener(ev,transport));
    all('[data-play]').forEach(b=>b.onclick=()=>track.paused?deck.play():deck.pause());
    cues.forEach(b=>b.onclick=()=>{deck.seek(Number(b.dataset.cue));deck.play()});
    track.addEventListener('error',()=>{
      $('#duration').textContent='Audio unavailable';
      hero.disabled=true;
      hero.setAttribute('aria-label','Recording unavailable');
    });
    transport();
  } else {
    all('[data-play],[data-cue]').forEach(b=>b.onclick=()=>{location.href='assets/blue-hour.mp3'});
  }
  all('[data-app]').forEach(b=>b.onclick=()=>$('#windows').showModal());
  if(location.protocol==='file:'){
    for(const [url,label] of [['.flac','Open 24-bit FLAC'],['.mp4','Open film file']]){
      const a=document.querySelector('a[download][href$="'+url+'"]');
      a.removeAttribute('download');
      for(const text of a.childNodes)if(text.nodeType===3&&text.textContent.trim())text.textContent=' '+label+' ';
    }
  }
  const film=$('#film'), movie=$('#concept-film');
  $('#watch-film').onclick=()=>{
    deck?.pause();
    $('#dock-clip')?.pause();
    if(track){movie.muted=track.muted;movie.volume=track.volume}
    film.showModal();
    movie.play().catch(()=>{}); // Native controls remain available when autoplay is restricted.
  };
  movie.addEventListener('play',()=>deck?.pause());
  track?.addEventListener('play',()=>movie.pause());
  film.addEventListener('close',()=>movie.pause());
  all('dialog').forEach(d=>{
    d.querySelector('[data-close]').onclick=()=>d.close();
    d.addEventListener('click',e=>{
      const r=d.getBoundingClientRect();
      if(e.target===d&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)) d.close();
    });
  });

  const filters={play:['player','core','amp'],meters:['spectrum','vu','scope'],system:['power','monitor']};
  const slots=p=>p.slots?p.slots+' bay'+(p.slots===1?'':'s'):'Pair';
  function catalog(tag){
    all('[data-filter]').forEach(btn=>btn.setAttribute('aria-pressed',btn.dataset.filter===tag));
    $('#catalog').innerHTML=products.map((p,i)=>{
      if(tag!=='all'&&!filters[tag].includes(p.id))return '';
      return '<button class="product-card" data-open="'+p.id+'" aria-label="Explore Unda22 '+p.name+', '+p.category+'"><span class="product-id">0'+(i+1)+'</span><span class="product-visual '+['pair','one','two'][p.slots]+'">'+draw.portrait(p.id)+'</span><span class="product-desc"><span class="product-name">'+p.name+'</span><span class="product-type">'+p.category+'</span><span class="tag">'+(p.slots?(p.slots===1?'108':'218')+' × 44.2 × 169.6 mm':'Passive pair')+'</span></span>'+icon('plus')+'</button>';
    }).join('');
  }
  all('[data-filter]').forEach(b=>b.onclick=()=>catalog(b.dataset.filter));
  $('#catalog').onclick=event=>{const b=event.target.closest('[data-open]');if(b) details(find(b.dataset.open))};
  catalog('all');
  const productImages={"core":"headphones","vu":"vu-rails","scope":"scope-rails","spectrum":"spectrum-rails","player":"player-rails","amp":"amp-rails","power":"power-rails","monitor":"listening"};
  function details(p){
    const d=$('#product');
    const fold=(label,body,isOpen=false)=>'<details'+(isOpen?' open':'')+'><summary>'+label+icon('plus')+'</summary>'+body+'</details>';
    $('#product-body').innerHTML='<a class="large-visual" href="assets/gallery/'+productImages[p.id]+'.jpg" target="_blank" rel="noopener"><img alt="Unda22 '+p.name+' — open full size" width="3200" height="1800" src="assets/gallery/'+productImages[p.id]+'.jpg"></a>'+
      '<div class="product-info"><div class="eyebrow">'+p.category+'</div>'+
      '<h2 id="product-title">Unda22 '+p.name+'</h2><p>'+p.description+'</p>'+
      '<div class="features">'+p.controls.map(t=>'<span>'+t+'</span>').join('')+'</div>'+
      '<div class="actions"><button id="add-module" class="btn dark-btn">'+(selected.has(p.id)?'View in my system':'Add to my system')+icon('arrow')+'</button><button id="browse" class="text-link">Keep exploring</button></div>'+
      fold('Using it on its own','<p>'+p.standalone+'</p>',true)+fold('Adding it to a system','<p>'+p.expands+'</p>')+
      fold('Building your own','<p>'+p.build+'</p>')+fold('Engineering checks','<ul>'+p.decisions.map(q=>'<li>'+q+'</li>').join('')+'</ul>')+'</div>';
    $('#add-module').onclick=()=>{selected.add(p.id);d.close();plan();location.hash='planner';$('#planner').scrollIntoView()};
    $('#browse').onclick=()=>d.close();
    d.showModal();d.scrollTop=0;
  }
  const presets={headphones:['core'],desk:['player','vu','scope','spectrum','core'],full:products.map(p=>p.id)};
  let selected=new Set(presets.desk),view='desk',summary='';
  const order=['player','vu','scope','spectrum','core','amp','power'];
  function makeRows(ids,columns){
    const rows=[];
    // On a full-width carrier keep the amplifier clear of a device directly over it.
    if(columns===4&&ids.length===7) return [['player','vu','scope'],['vent','spectrum','core'],['amp','power']];
    const used=row=>row.reduce((n,id)=>n+find(id).slots,0);
    for(const id of ids){
      const row=rows.find(r=>columns-used(r)>=find(id).slots);
      if(row)row.push(id);else rows.push([id]);
    }
    return rows.map(r=>{
      let n=columns-used(r);
      while(n>0){r.push(n>1?'vent':'blank');n-=n>1?2:1}
      return r;
    });
  }
  $('#parts').innerHTML=products.map(p=>'<div><label class="line-item" for="pick-'+p.id+'"><input id="pick-'+p.id+'" type="checkbox" value="'+p.id+'"><span>'+p.name+'</span><span class="tag">'+slots(p)+'</span></label></div>').join('');
  function plan(){
    const has=k=>selected.has(k), ids=order.filter(has),n=ids.reduce((n,id)=>n+find(id).slots,0);
    const mode=Object.keys(presets).find(key=>presets[key].length===selected.size&&presets[key].every(has))||'own';
    $('#preset').value=mode;
    if(!selected.size)$('#preset').value='empty';
    all('#parts input').forEach(c=>c.checked=has(c.value));
    all('[data-frame]').forEach(b=>b.setAttribute('aria-pressed',String(view===b.dataset.frame)));
    const rack=view==='rack', columns=view==='desk'?Math.min(2,Math.max(1,n)):4;
    const {pitch,rackPitch}=window.UNDA_U_CASE;
    const rows=makeRows(ids,columns), height=Number((rows.length*(rack?rackPitch:window.UNDA_DOCK.deskStep)).toFixed(2));
    const sp=has('monitor')?draw.portrait('monitor',false):'';
    $('#drawing').innerHTML=selected.size?sp+(rows.length?draw.frame(rows,columns,rack):'')+sp:'Select a module to start.';
    const dimensions=n?(rack?'19″ rack  ·  '+rows.length+'U  ·  482.6 mm across ears':columns*pitch+' × '+height+' mm with pads'):'';
    const what=n?[n+' of '+rows.length*columns+' bays used',has('monitor')?'speaker pair beside the frame':''].filter(Boolean).join(' · '):has('monitor')?'Speaker pair · outside the frame':'';
    $('#readout').innerHTML='<span>'+dimensions+'</span>'+what;
    const layout=rows.map((row,i)=>'Row '+(i+1)+'   '+row.map(id=>find(id)?.name||'Vented blank').join('  |  '));
    $('#drawing').setAttribute('aria-label',[...layout,has('monitor')?'Left and right Monitor speakers':''].filter(Boolean).join('. ')||'Empty frame');
    const notes=[];
    if(has('monitor')&&!has('amp')) notes.push('Monitor needs a stereo power amp. Add Amp or use your own.');
    if(has('player'))notes.push(has('core')?'Player sends stereo audio to Core through the dock.':'Player makes the music offline.');
    if(has('core')&&!has('player'))notes.push('Connect your computer to Core over USB.');
    if(has('amp')){
      notes.push(has('core')?'Connect Core’s variable output to Amp.':has('player')?'Connect Player’s volume-controlled output to Amp.':'Use a volume-controlled source with Amp.');
      notes.push(has('monitor')?'Run a speaker cable from each channel of Amp to its Monitor.':'Connect Amp to your passive speakers.');
    }else if(has('player')&&!has('core'))notes.push('Connect powered speakers or a hi-fi amplifier.');
    const meters=['vu','spectrum','scope'].filter(has);
    if(meters.length){
      const feed=meters.length>1?'one fixed output per meter':'a fixed output';
      notes.push(has('core')?(has('power')?'The dock carries '+feed+' from Core. ':'Use '+feed+' on Core. ')+'Turning down the headphones leaves the meter level unchanged.':
        meters.length>1?'Use a buffered stereo feed for each meter.':'Connect a stereo line feed to the meter.');
    }
    if(has('power'))notes.push(ids.length===1?'Power distributes DC to the other modules.':'One external supply feeds Power. The dock carries separate DC feeds.'+(has('amp')?' Amp has its own branch.':''));
    else if(n)notes.push('Use individual adapters or add Power later.');
    if(view==='desk'&&has('power')&&has('amp')&&has('player'))notes.push('Three cables leave the stack. One supplies Power and one goes to each speaker.');
    if(n&&view==='rack')notes.push('Allow for a rack carrier, clearances and ventilation.');
    if(n>2&&columns===4&&has('power'))notes.push(rack?'A PCB bridge carries power and audio between the two docks. Match the board to the module order.':'Link the two docks with a bridge matched to the layout.');
    $('#connections').textContent=notes.join(' ')||'Select any combination to see the space it would need.';
    $('#save').disabled=!selected.size;
    const names=products.filter(p=>has(p.id)).map(p=>'Unda22 '+p.name+' — '+p.category);
    const dockDepth=columns===4&&n>2?'Allow 22.7 mm for the dock with the bridge cap.':'The dock adds 20.3 mm.';
    summary=['Unda22     /     Listening system',!n?'Monitor pair':view==='desk'?'Desk stack':view==='wide'?'Wide desk':'19-inch rack',dimensions,what,'',...names,'',...layout,'',...notes,'',n?'Case depth 169.6 mm over printed ends. '+dockDepth+' Rack fit needs testing. Allow extra space for controls, cables, feet and airflow. Confirm actual dimensions and electrical compatibility before a build.':'Allow for speaker placement and cable clearance.'].join('\r\n');
  }
  function choose(key){
    selected=new Set(presets[key]||[]);
    view=key==='full'?'rack':'desk';plan();
  }
  $('#preset').onchange=e=>choose(e.target.value);
  $('#parts').onchange=e=>{const c=e.target;if(c.checked)selected.add(c.value);else selected.delete(c.value);plan()};
  all('[data-frame]').forEach(b=>b.onclick=()=>{view=b.dataset.frame;plan()});
  $('#save').onclick=()=>{
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([summary],{type:'text/plain;charset=utf-8'}));
    a.download='Unda22-system.txt';document.body.appendChild(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),20000);
  };
  plan();
})();
