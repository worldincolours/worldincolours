// WorldInColours — category filter, no dependencies.
(function () {
  var buttons = document.querySelectorAll('.filter');
  var cards = document.querySelectorAll('.card');
  var count = document.getElementById('result-count');

  function labelFor(key) {
    var btn = document.querySelector('.filter[data-filter="' + key + '"]');
    return btn ? btn.textContent.replace(/\s*\d+\s*$/, '').trim() : key;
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
      count.textContent = key === 'all'
        ? 'Showing all ' + shown + ' prints'
        : 'Showing ' + shown + ' prints — ' + labelFor(key);
    });
  });
})();
