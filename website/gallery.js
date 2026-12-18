(() => {
  const groups={
  "System": [
    [
      "stack",
      "Stack",
      "Player spans two silver rail kits. The meters and Core line up below it on a 110 mm pitch."
    ],
    [
      "headphones",
      "Core",
      "A quarter-inch socket, one mute button, the level readout and a ribbed 24.62 mm dial."
    ],
    [
      "alignment",
      "Front",
      "The display and both meter windows share the same outer edges. Both dials sit on one vertical line."
    ],
    [
      "full",
      "Full system",
      "Amp and Power take the two lower rows. The long grooves are part of the aluminum side rails."
    ],
    [
      "quarter-inch",
      "Headphones",
      "The 6.35 mm socket is secured with a washer and a hex nut. Mute sits one button away."
    ]
  ],
  "Desk dock": [
    [
      "desk-closed",
      "Cover on",
      "One graphite cover follows the center seam. With Player as the source, only three cables leave the stack. One feeds Power and one runs to each speaker."
    ],
    [
      "desk-open",
      "Cover off",
      "A single circuit board connects all five rows. The desk pads set the spacing between rows at 47.65 mm."
    ],
    [
      "desk-detail",
      "Board detail",
      "The dock meets each module beside the seam. Separate paths carry power and stereo audio. Core’s USB-C port stays within reach."
    ],
    [
      "desk-front",
      "Front",
      "Player spans the top row. The three meters sit beside Core, with Amp and Power below."
    ]
  ],
  "Rack bridge": [
    [
      "rack-closed",
      "Covers on",
      "Two vertical covers and the Unda22 cap conceal the boards. The speaker terminals, power inlet and vent stay clear."
    ],
    [
      "rack-open",
      "Covers off",
      "A 250 × 20 mm circuit board links the two docks across the top row. Power and audio cross the gap without patch cables."
    ],
    [
      "rack-removed",
      "Bridge off",
      "Lift off the bridge to see the two sockets, 220 mm apart. Each upright board serves two bays."
    ],
    [
      "rack-detail",
      "Bridge detail",
      "The board extends 15 mm past each socket center. The rack frame supports the modules."
    ],
    [
      "rack-front",
      "Front",
      "The same seven modules fit across four bays in a 19-inch rack. Three rows take 3U, with a vent above Amp."
    ]
  ],
  "Connections": [
    [
      "ports",
      "Bare panels",
      "A reversible plate puts each meter’s socket beside the center seam. Core keeps USB-C accessible for a computer."
    ],
    [
      "adapter",
      "Single meter",
      "Off the stack, a small adapter gives a meter its own stereo input and DC socket."
    ],
    [
      "outputs",
      "Speaker cables",
      "Left and right use paired plugs on 19 mm centers. The low-voltage power inlet sits below and to one side."
    ]
  ],
  "Listening spaces": [
    [
      "residence",
      "Dorm room",
      "Start with Core and your favorite headphones."
    ],
    [
      "workbench",
      "Engineering desk",
      "VU and Scope above Spectrum and Core. The headphone dial sits at the lower right."
    ],
    [
      "bookcase",
      "Bookshelf",
      "Player and Amp share a shelf. The music keeps playing with the computer closed."
    ],
    [
      "listening",
      "Listening room",
      "The stack sits between two passive Monitor speakers."
    ],
    [
      "album",
      "Writing desk",
      "Player keeps the music and the artwork in view while you work."
    ]
  ],
  "Workshop": [
    [
      "assembly",
      "Board and tray",
      "The stereo meter driver slides in on a printed tray. Both side rails guide it into position."
    ],
    [
      "fit-core",
      "Core parts",
      "Printed panels capture a 159 mm tray. Try the two gauges first."
    ],
    [
      "fit-paired",
      "Player front",
      "A single face spans two 108 mm bodies. The dock links the two halves behind the panel."
    ],
    [
      "fit-fronts",
      "All fronts",
      "The two VU windows and the bridge between them span the same 98 mm as the screen above."
    ],
    [
      "fit-controls",
      "Controls",
      "Core and Player share one dial design. Their buttons use the same fit as Power."
    ],
    [
      "fit-power",
      "Power tray",
      "A continuous 218 mm case gives the 152 mm distribution board room to span both bays."
    ]
  ]
};
  const groupNav=document.querySelector('#photo-sets');
  const viewNav=document.querySelector('#photo-nav');
  const photo=document.querySelector('#photo');
  const caption=document.querySelector('#photo-copy');
  const full=document.querySelector('#photo-full');
  const label=document.querySelector('#photo-label');
  function control(text,onClick){
    const btn=document.createElement('button');
    btn.type='button';
    btn.textContent=text;
    btn.onclick=onClick;
    return btn;
  }
  function stopClip(){
    const movie=document.querySelector('#dock-clip');
    if(movie){movie.pause();movie.remove()}
    full.hidden=false;
  }
  function clip(){
    stopClip();
    const movie=document.createElement('video');
    movie.id='dock-clip';
    movie.controls=movie.muted=movie.playsInline=true;
    movie.src='assets/rear-dock.mp4';
    movie.setAttribute('aria-label','Fitting the desk and rack covers, nine seconds, silent');
    movie.setAttribute('aria-describedby','photo-copy');
    label.textContent='Desk + rack / 0:09';
    caption.textContent='First the desk cover slides over the five-row board. In the rack, two covers slide over the upright boards and the cap closes over the bridge.';
    full.hidden=true;
    full.after(movie);
    for(const btn of viewNav.children)btn.setAttribute('aria-pressed',String(btn.hasAttribute('data-clip')));
    movie.play().catch(()=>{ /* The player also provides manual controls. */ });
  }
  function show(group,index){
    stopClip();
    const [src,name,copy]=groups[group][index];
    photo.src=full.href='assets/gallery/'+src+'.jpg';
    photo.alt=name+'. '+copy;
    full.setAttribute('aria-label','Open full-resolution view of '+group+' / '+name);
    label.textContent=group+' / '+name;
    caption.textContent=copy;
    Array.from(viewNav.children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  }
  function choose(group){
    Array.from(groupNav.children).forEach(b=>b.setAttribute('aria-pressed',String(b.textContent===group)));
    viewNav.replaceChildren(...groups[group].map((entry,i)=>control(entry[1],()=>show(group,i))));
    if(group==='Desk dock'||group==='Rack bridge'){
      const play=control('Fit covers · 0:09',clip);
      play.dataset.clip='';
      viewNav.append(play);
    }
    show(group,0);
  }
  for(const group of Object.keys(groups))groupNav.append(control(group,()=>choose(group)));
  const destinations={'#rear-dock':'Desk dock','#rack-bridge':'Rack bridge'};
  function fromAddress(){
    if(destinations[location.hash])choose(destinations[location.hash]);
  }
  for(const [hash,group] of Object.entries(destinations)){
    for(const link of document.querySelectorAll('a[href="'+hash+'"]')){
      link.addEventListener('click',event=>{
        if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
        choose(group);
        groupNav.querySelector('[aria-pressed=true]').focus({preventScroll:true});
      });
    }
  }
  addEventListener('hashchange',fromAddress);
  choose(destinations[location.hash]||'System');
})();
