(() => {
  // The original manual used root fragments. Keep saved planner and build links working.
  const legacy = ['#hardware', '#planner', '#build', '#rear-dock', '#rack-bridge'];
  function route() {
    if (legacy.includes(location.hash)) location.replace('hardware.html' + location.hash);
  }
  route();
  window.addEventListener('hashchange', route);

  const deck = window.undaPlayer;
  const listen = document.getElementById('listen');
  const film = document.querySelector('video');
  if (!deck || !listen || !film) return;
  listen.hidden = false;
  listen.addEventListener('click', () => deck.audio.paused ? deck.play() : deck.pause());
  deck.audio.addEventListener('play', () => {
    film.pause();
    listen.textContent = 'Ⅱ  Pause Blue Hour';
  });
  deck.audio.addEventListener('pause', () => { listen.textContent = '▶  Listen to Blue Hour'; });
  film.addEventListener('play', () => deck.pause());
})();
