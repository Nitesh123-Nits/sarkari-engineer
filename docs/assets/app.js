(function () {
  'use strict';
  function daysLeft(iso) {
    var end = new Date(iso + 'T23:59:59');
    return Math.ceil((end - new Date()) / 86400000);
  }
  function label(el, iso) {
    var d = daysLeft(iso);
    el.className = 'badge';
    if (d < 0) { el.textContent = 'Closed'; el.classList.add('closed'); }
    else if (d === 0) { el.textContent = 'Last day today'; el.classList.add('soon'); }
    else if (d <= 7) { el.textContent = d + (d === 1 ? ' day left' : ' days left'); el.classList.add('soon'); }
    else { el.textContent = d + ' days left'; el.classList.add('open'); }
    return d;
  }

  var single = document.getElementById('badge');
  if (single) label(single, single.getAttribute('data-last'));

  var list = document.getElementById('list');
  if (!list) return;
  var cards = Array.prototype.slice.call(list.querySelectorAll('.card'));
  var q = document.getElementById('q'), cat = document.getElementById('cat'),
      br = document.getElementById('br'), closed = document.getElementById('closed'),
      count = document.getElementById('count'), none = document.getElementById('none');

  cards.forEach(function (c) {
    c._d = label(c.querySelector('[data-badge]'), c.getAttribute('data-last'));
  });

  function apply() {
    var term = q.value.trim().toLowerCase(), shown = 0;
    cards.forEach(function (c) {
      var ok = (closed.checked || c._d >= 0) &&
        (!term || c.getAttribute('data-search').indexOf(term) !== -1) &&
        (!cat.value || c.getAttribute('data-category') === cat.value) &&
        (!br.value || c.getAttribute('data-branches').split('|').indexOf(br.value) !== -1);
      c.hidden = !ok;
      if (ok) shown++;
    });
    count.textContent = shown + (shown === 1 ? ' opening' : ' openings');
    none.hidden = shown !== 0;
  }
  [q, cat, br, closed].forEach(function (el) { el.addEventListener('input', apply); el.addEventListener('change', apply); });
  apply();
})();
