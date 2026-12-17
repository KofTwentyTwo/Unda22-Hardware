(() => {
  const photos=[
  [
    "desk",
    "Listening desk",
    "Player, VU, Scope, Spectrum and Core share two columns. The control centers line up across the stack."
  ],
  [
    "dorm",
    "Dorm room",
    "Start with Core, a computer and the headphones you already own."
  ],
  [
    "jack",
    "Headphone jack",
    "The quarter-inch socket takes a nickel-plated washer and hex nut. A relief behind the faceplate makes room for its threaded sleeve."
  ],
  [
    "core",
    "Core driver",
    "The first board carries the headphone driver, fixed meter feed and mute relay. The USB converter and volume control are separate."
  ],
  [
    "vu",
    "VU driver",
    "Two analog channels, two calibration trims and two moving coils. The board layout is ready for a bench prototype."
  ],
  [
    "carrier",
    "Assembly",
    "A printed sled carries the board into a cut aluminum sleeve. The front controls sit in their own chamber."
  ],
  [
    "bench",
    "Engineering desk",
    "A compact two-by-two setup for comparing levels, frequencies, waveforms and stereo position."
  ],
  [
    "shelf",
    "Bookshelf",
    "Player and Amp would drive a pair of passive speakers without keeping a laptop open. Cooling still needs validation."
  ],
  [
    "power",
    "DC distribution",
    "One low-voltage input, five module feeds and a separate amplifier branch. This design needs an external supply."
  ],
  [
    "rack",
    "19-inch rack",
    "Four bays per row. A vented blank preserves space over Amp. Carrier mounting and clearance still need a physical test."
  ],
  [
    "room",
    "Listening room",
    "The five-row stack sits between the proposed passive Monitor speakers. The headphone dial stays where you expect it."
  ],
  [
    "elevation",
    "Front elevation",
    "One dial design. One button design. The main display surrounds start 5 mm in from the edges."
  ]
];
  const holder=document.querySelector('#photo-nav');
  const image=document.querySelector('#photo');
  const caption=document.querySelector('#photo-copy');
  const full=document.querySelector('#photo-full');
  const buttons=photos.map((item,i)=>{
    const button=document.createElement('button');
    button.textContent=item[1];
    button.type='button';
    button.addEventListener('click',()=>set(i));
    holder.appendChild(button);
    return button;
  });
  function set(i) {
    const [src,name,copy]=photos[i];
    image.src=full.href='assets/gallery/'+src+'.jpg';
    image.alt=name+'. '+copy;
    caption.textContent=copy;
    buttons.forEach((button,pos)=>button.setAttribute('aria-pressed',String(pos===i)));
  }
  set(0);
})();
