document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[data-detail-url]').forEach(function (row) {
    row.addEventListener('click', function () {
      window.location.href = row.dataset.detailUrl;
    });
  });
});
