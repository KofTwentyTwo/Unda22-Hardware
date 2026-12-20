// Unda22 listening room. All examples use the player’s local recording.
(() => {
  'use strict';
  const deck = window.undaPlayer;
  if (deck) {
    const status = document.getElementById('take-status');
    let active;
    let end;
    function clearTake() {
      if (!active) return;
      active.setAttribute('aria-pressed', 'false');
      active.textContent = '▶ ' + active.dataset.time;
      active = null;
      status.textContent = 'Use the player to hear the whole recording.';
    }
    document.querySelectorAll('.takes li').forEach(row => {
      const timestamp = row.querySelector('span');
      const time = timestamp.textContent;
      const [minutes, seconds] = time.split(':').map(Number);
      const start = minutes * 60 + seconds;
      const title = row.querySelector('strong').textContent;
      const button = document.createElement('button');
      button.dataset.time = time;
      button.textContent = '▶ ' + time;
      button.setAttribute('aria-label', title + ', 16 seconds from ' + time);
      button.setAttribute('aria-pressed', 'false');
      button.addEventListener('click', async () => {
        if (active === button) {
          deck.pause();
          clearTake();
          return;
        }
        clearTake();
        active = button;
        end = start + 16;
        button.setAttribute('aria-pressed', 'true');
        button.textContent = 'Ⅱ ' + time;
        status.textContent = title + ' · Playing a 16-second excerpt';
        deck.seek(start);
        if (!await deck.play() && active === button) clearTake();
      });
      timestamp.replaceWith(button);
    });
    deck.audio.addEventListener('pause', clearTake);
    deck.audio.addEventListener('seeking', () => {
      if (active && Math.abs(deck.audio.currentTime - (end - 16)) > 0.5) clearTake();
    });
    deck.audio.addEventListener('timeupdate', () => {
      if (active && !deck.audio.seeking && deck.audio.currentTime >= end) {
        deck.pause();
        clearTake();
      }
    });
  }

  function select(group, update) {
    const buttons = [...group.querySelectorAll('button')];
    buttons.forEach((button, index) => button.addEventListener('click', () => {
      buttons.forEach(other => other.setAttribute('aria-pressed', String(other === button)));
      update(index, button.textContent);
    }));
    group.hidden = false;
  }

  const grid = document.querySelector('.grid-demo');
  const duration = document.getElementById('duration');
  let bpm = 120;
  let offset = 0;
  function draw(animate = true) {
    grid.replaceChildren();
    for (let i = 0; i < 16; i++) {
      const mark = document.createElement('i');
      if (i % 4 === 0) mark.classList.add('kick');
      if (i % 4 === offset) mark.classList.add('accent');
      grid.append(mark);
      if (animate && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
        const step = 15000 / bpm;
        mark.animate([{opacity: 1}, {opacity: 0.25}, {opacity: 1}],
          {delay: i * step, duration: 2 * step, iterations: 1});
      }
    }
    duration.textContent = bpm + ' BPM · ' + Math.round(60000 / bpm) +
      ' ms per kick · ' + (240 / bpm).toFixed(2) + ' s per bar';
  }
  const [tempo, accents] = document.querySelectorAll('.selectors fieldset');
  select(tempo, (_, value) => { bpm = Number(value); draw(); });
  select(accents, index => { offset = index * 2; draw(); });
  document.querySelector('.selectors').hidden = false;
  draw(false);

  // Mean envelope components from the three renders described in the measurement notes.
  const meters = [...document.querySelectorAll('#levels meter')];
  const signals = [meters.map(meter => meter.value), [25.60, 84.29, 59.39, 25.99, 19.29]];
  select(document.getElementById('band'), index => {
    meters.forEach((meter, i) => {
      meter.value = signals[index][i];
      meter.nextElementSibling.textContent = meter.value.toFixed(2) + '%';
    });
    document.getElementById('reference').textContent = index
      ? 'Relative to the upper band’s own average envelope level.'
      : 'Relative to the full mix’s average envelope level.';
  });
})();
