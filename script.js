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
      // Collapse rows and groups left with no visible card, so a filter
      // never leaves an empty set row, singles row or lone bouquet row.
      document.querySelectorAll('.set-row, .singles-row, .lone-single').forEach(function (row) {
        var rowVisible = false;
        row.querySelectorAll('.card').forEach(function (card) {
          if (card.style.display !== 'none') rowVisible = true;
        });
        row.style.display = rowVisible ? '' : 'none';
      });
      document.querySelectorAll('.set-group').forEach(function (group) {
        var groupVisible = false;
        group.querySelectorAll('.set-row, .singles-row, .lone-single').forEach(function (row) {
          if (row.style.display !== 'none') groupVisible = true;
        });
        group.style.display = groupVisible ? '' : 'none';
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
