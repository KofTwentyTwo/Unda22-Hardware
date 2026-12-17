(() => {
  const photos=[
  [
    "fit-core",
    "Core kit",
    "The front and rear attach to the stock side rails. Try the thin strip in the guides before printing the 159 mm tray."
  ],
  [
    "fit-paired",
    "Paired Player",
    "One face spans two 108 mm kits with a 2 mm gap. The inner walls stay in place, so any connection between the two runs behind them."
  ],
  [
    "fit-controls",
    "Controls",
    "Every module uses the same button and dial. Check the shaft and button clearances on the small strip first."
  ],
  [
    "fit-power",
    "Power tray",
    "The 152 mm board needs a continuous cavity. A 218 mm body uses standard rails with narrower top and bottom sheets."
  ],
  [
    "fit-fronts",
    "All fronts",
    "The 98 mm screen openings line up with the two VU openings and their 4 mm bridge. These are untested models rendered directly from the print files."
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
