// Lightweight "live" ticker — nudges the displayed prices so the page feels real.
(function () {
  function fmt(n) {
    return '$' + n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  setInterval(function () {
    document.querySelectorAll('[data-price]').forEach(function (el) {
      var base = parseFloat(el.getAttribute('data-price'));
      var v = base * (1 + (Math.random() - 0.5) * 0.004);
      el.textContent = fmt(v);
    });
  }, 2500);
})();
