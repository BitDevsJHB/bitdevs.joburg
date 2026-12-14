// BitDevs JHB: small progressive enhancements. The site works without JS.
// Note: the CSP enforces Trusted Types, so only build DOM via textContent.
(function () {
  'use strict';

  var reduceMotion = window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ------------------------------------------------------------------
  // Events whose date has passed since the last site build.
  // Jekyll decides "upcoming" at build time; correct it in the browser.
  // ------------------------------------------------------------------
  function isPast(isoDate) {
    // Treat an event as over at midnight Johannesburg time (UTC+2).
    var end = new Date(isoDate + 'T23:59:59+02:00');
    return !isNaN(end) && Date.now() > end.getTime();
  }

  document.querySelectorAll('.NextMeetup-card[data-event-date]').forEach(function (card) {
    if (!isPast(card.dataset.eventDate)) return;
    card.classList.add('is-past');
    var label = document.getElementById('next-meetup-label');
    if (label) label.textContent = 'Most recent meetup';
    var rsvp = card.querySelector('.Button:not(.Button--ghost)');
    if (rsvp) rsvp.remove();
  });

  document.querySelectorAll('.Post .Button[data-event-date]').forEach(function (btn) {
    if (!isPast(btn.dataset.eventDate)) return;
    btn.classList.add('Button--ghost');
    btn.firstChild.textContent = 'Event page ';
  });

  // ------------------------------------------------------------------
  // Toy miner: sha256d("BitDevs JHB" || nonce) until the hex starts 00.
  // Not connected to Bitcoin. Kept deliberately light on visitors' devices:
  // ~27 hashes/s, only while on screen, and it stops for good after a few
  // blocks. Skipped entirely when the visitor has data saver on.
  // ------------------------------------------------------------------
  var rowsEl = document.querySelector('[data-miner]');
  var statusEl = document.querySelector('[data-miner-status]');
  var subtle = window.crypto && window.crypto.subtle;
  if (!rowsEl || !subtle || !window.TextEncoder) return;
  if (navigator.connection && navigator.connection.saveData) return;

  var PREFIX = 'BitDevs JHB';
  var TARGET = '00';          // ~1 in 256 hashes wins
  var MAX_ROWS = 10;
  var HASHES_PER_TICK = 4;
  var TICK_MS = 150;          // => ~27 hashes per second
  var FOUND_PAUSE_MS = 3500;
  var MAX_BLOCKS = 3;         // then stop for good (~30s of work in total)

  var enc = new TextEncoder();
  var nonce = Math.floor(Math.random() * 1e6);
  var tries = 0;
  var blocks = 0;
  var visible = true;
  var timer = null;
  var busy = false;
  var done = false;

  function hex(buf) {
    var out = '';
    var bytes = new Uint8Array(buf);
    for (var i = 0; i < bytes.length; i++) {
      out += (bytes[i] < 16 ? '0' : '') + bytes[i].toString(16);
    }
    return out;
  }

  function sha256d(str) {
    return subtle.digest('SHA-256', enc.encode(str))
      .then(function (h) { return subtle.digest('SHA-256', h); })
      .then(hex);
  }

  // Ten fixed rows whose text is rewritten in place. Inserting new <li>s
  // would push the others down, which browsers count as layout shift.
  var rows = [];
  var history = [];

  function buildRows() {
    rowsEl.textContent = '';
    for (var i = 0; i < MAX_ROWS; i++) {
      var li = document.createElement('li');
      var a = document.createElement('span');
      a.className = 'Miner-nonce';
      var b = document.createElement('span');
      b.className = 'Miner-hash';
      li.appendChild(a);
      li.appendChild(b);
      rowsEl.appendChild(li);
      rows.push({ li: li, nonce: a, hash: b });
    }
  }

  function addRow(n, hash, found) {
    history.unshift({ n: n, h: hash, found: found });
    if (history.length > MAX_ROWS) history.pop();
    for (var i = 0; i < MAX_ROWS; i++) {
      var r = rows[i];
      var e = history[i];
      r.li.className = e && e.found ? 'is-found' : '';
      r.nonce.textContent = e ? String(e.n) : '';
      r.hash.textContent = e ? e.h : '';
    }
  }

  function setStatus(text) {
    if (statusEl) statusEl.textContent = text;
  }

  // Hash a batch; resolve with the first winning nonce, or the last tried.
  function grind() {
    var batch = [];
    for (var i = 0; i < HASHES_PER_TICK; i++) {
      batch.push(nonce + i);
    }
    nonce += HASHES_PER_TICK;
    return Promise.all(batch.map(function (n) {
      return sha256d(PREFIX + n).then(function (h) { return { n: n, h: h }; });
    })).then(function (results) {
      for (var j = 0; j < results.length; j++) {
        tries++;
        if (results[j].h.indexOf(TARGET) === 0) {
          results[j].found = true;
          return results[j];
        }
      }
      return results[results.length - 1];
    });
  }

  function tick() {
    timer = null;
    if (done || !visible || busy) return;
    busy = true;
    grind().then(function (r) {
      busy = false;
      // With reduced motion, skip the scrolling and only show the winner.
      if (r.found || !reduceMotion) addRow(r.n, r.h, r.found);
      if (r.found) {
        blocks++;
        setStatus('Block #' + blocks + ': nonce ' + r.n + ', ' +
          tries.toLocaleString() + ' hashes');
        tries = 0;
        if (blocks >= MAX_BLOCKS || reduceMotion) {
          done = true;
          if (blocks >= MAX_BLOCKS) {
            setStatus('Mined ' + blocks + ' toy blocks, then stopped to save your battery.');
          }
          return;
        }
        timer = setTimeout(tick, FOUND_PAUSE_MS);
      } else {
        setStatus('Grinding… ' + tries.toLocaleString() + ' hashes tried');
        timer = setTimeout(tick, TICK_MS);
      }
    });
  }

  function resume() {
    if (!done && visible && timer === null && !busy) tick();
  }

  buildRows();
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting && !document.hidden;
      resume();
    }).observe(rowsEl);
  }
  document.addEventListener('visibilitychange', function () {
    visible = !document.hidden;
    resume();
  });
  tick();
})();
