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
    ],
    [
      "rack-rails",
      "19-inch rack",
      "Four bays across, with a vented panel above Amp. The same modules sit in a desk stack or a rack carrier."
    ]
  ],
  "Rear dock": [
    [
      "connected",
      "Connected",
      "With Player as the source, three cables leave the stack. One feeds Power. The other two run to the left and right speakers."
    ],
    [
      "open-dock",
      "Cover off",
      "The removable 61.6 mm cover spans the center seam. Two screws hold it in place."
    ],
    [
      "dock-detail",
      "Inside",
      "One carrier per row holds the plugs in line. Separate paths carry the DC feeds and audio. Amp has a dedicated power branch."
    ],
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
    movie.setAttribute('aria-label','Fitting the rear dock, nine seconds, silent');
    movie.setAttribute('aria-describedby','photo-copy');
    label.textContent='Rear dock / Assembly';
    caption.textContent='The cover slides over five row carriers. One supply lead and two speaker cables stay outside. USB-C remains accessible on Core.';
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
    full.setAttribute('aria-label','Open full-resolution view of '+name);
    label.textContent=group+' / '+name;
    caption.textContent=copy;
    Array.from(viewNav.children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  }
  function choose(group){
    Array.from(groupNav.children).forEach(b=>b.setAttribute('aria-pressed',String(b.textContent===group)));
    viewNav.replaceChildren(...groups[group].map((entry,i)=>control(entry[1],()=>show(group,i))));
    if(group==='Rear dock'){
      const play=control('Fit the cover  ·  0:09',clip);
      play.dataset.clip='';
      viewNav.append(play);
    }
    show(group,0);
  }
  for(const group of Object.keys(groups))groupNav.append(control(group,()=>choose(group)));
  document.querySelector('#visit-dock').addEventListener('click',()=>{
    choose('Rear dock');
    groupNav.querySelector('[aria-pressed=true]').focus({preventScroll:true});
  });
  function fromAddress(){
    if(location.hash==='#rear-dock')choose('Rear dock');
  }
  addEventListener('hashchange',fromAddress);
  choose('System');
  fromAddress();
})();
