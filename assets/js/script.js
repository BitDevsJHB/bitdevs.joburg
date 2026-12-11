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
  // Toy miner: sha256d("BitDevs JHB" || nonce) until the hex starts 000.
  // ------------------------------------------------------------------
  var rowsEl = document.querySelector('[data-miner]');
  var statusEl = document.querySelector('[data-miner-status]');
  var subtle = window.crypto && window.crypto.subtle;
  if (!rowsEl || !subtle || !window.TextEncoder) return;

  var PREFIX = 'BitDevs JHB';
  var TARGET = '000';
  var MAX_ROWS = 10;
  var HASHES_PER_TICK = 40;
  var TICK_MS = 90;
  var FOUND_PAUSE_MS = 3500;

  var enc = new TextEncoder();
  var nonce = Math.floor(Math.random() * 1e6);
  var tries = 0;
  var blocks = 0;
  var visible = true;
  var timer = null;
  var busy = false;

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

  function addRow(n, hash, found) {
    var li = document.createElement('li');
    if (found) li.className = 'is-found';
    var a = document.createElement('span');
    a.className = 'Miner-nonce';
    a.textContent = String(n);
    var b = document.createElement('span');
    b.className = 'Miner-hash';
    b.textContent = hash;
    li.appendChild(a);
    li.appendChild(b);
    rowsEl.insertBefore(li, rowsEl.firstChild);
    while (rowsEl.children.length > MAX_ROWS) rowsEl.removeChild(rowsEl.lastChild);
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
    if (!visible || busy) return;
    busy = true;
    grind().then(function (r) {
      busy = false;
      // With reduced motion, skip the scrolling and only show the winner.
      if (r.found || !reduceMotion) addRow(r.n, r.h, r.found);
      if (r.found) {
        blocks++;
        setStatus('Found nonce ' + r.n + ' after ' + tries.toLocaleString() +
          ' hashes. Blocks this visit: ' + blocks + '.');
        tries = 0;
        if (!reduceMotion) timer = setTimeout(tick, FOUND_PAUSE_MS);
      } else {
        setStatus('Grinding… ' + tries.toLocaleString() + ' hashes tried');
        timer = setTimeout(tick, reduceMotion ? 0 : TICK_MS);
      }
    });
  }

  function resume() {
    if (visible && timer === null && !busy) tick();
  }

  rowsEl.textContent = '';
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
