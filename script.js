// WorldInColours — category filter + articles "See more" toggle, no dependencies.
(function () {
  var buttons = document.querySelectorAll('.filter');
  var cards = document.querySelectorAll('.card');
  var count = document.getElementById('result-count');

  function labelFor(key) {
    var btn = document.querySelector('.filter[data-filter="' + key + '"]');
    return btn ? btn.textContent.replace(/\s*\d+\s*$/, '').trim() : key;
  }

  // Count templates come from data attributes on #result-count, so the same
  // script works for the English and Romanian homepages.
  function countText(key, shown) {
    if (!count) return '';
    var allTpl = count.getAttribute('data-all') || 'Showing all {n} prints';
    var someTpl = count.getAttribute('data-some') || 'Showing {n} prints — {label}';
    return key === 'all'
      ? allTpl.replace('{n}', shown)
      : someTpl.replace('{n}', shown).replace('{label}', labelFor(key));
  }

  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      buttons.forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');
      var key = btn.getAttribute('data-filter');
      var shown = 0;
      cards.forEach(function (card) {
        var show = key === 'all' || card.getAttribute('data-cat') === key;
        card.style.display = show ? '' : 'none';
        if (show) shown += 1;
      });
      if (count) count.textContent = countText(key, shown);
    });
  });

  // Articles "See more / See less" toggle (homepage): expands the hidden
  // list of older articles in place, and collapses it back.
  var toggle = document.querySelector('.articles-toggle');
  var more = document.getElementById('more-articles-list');
  if (toggle && more) {
    toggle.addEventListener('click', function () {
      var willExpand = more.hidden;
      more.hidden = !willExpand;
      toggle.setAttribute('aria-expanded', String(willExpand));
      toggle.textContent = willExpand
        ? toggle.getAttribute('data-less')
        : toggle.getAttribute('data-more');
    });
  }
})();
