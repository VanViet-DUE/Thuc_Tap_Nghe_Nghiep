document.addEventListener('DOMContentLoaded', function () {
  var modal = document.querySelector('[data-staff-modal]');
  var confirmModal = document.querySelector('[data-confirm-modal]');
  var successModal = document.querySelector('[data-success-modal]');
  var changeForm = document.querySelector('[data-change-staff-form]');
  var activeRow = null;

  function closeModal() {
    modal.classList.remove('is-open');
    activeRow = null;
  }

  document.querySelectorAll('[data-change-staff]').forEach(function (button) {
    button.addEventListener('click', function () {
      activeRow = button.closest('[data-attendance-row]');
      modal.querySelector('[data-assignment-input]').value = button.dataset.assignment || '';
      modal.querySelector('[data-old-staff-name]').value = button.dataset.staffName || '';
      modal.querySelector('[data-old-staff-code]').value = button.dataset.staffCode || '';
      modal.querySelector('[data-old-room]').value = button.dataset.room || '';
      modal.classList.add('is-open');
    });
  });

  modal.querySelector('[data-staff-close]').addEventListener('click', closeModal);

  modal.addEventListener('click', function (event) {
    if (event.target === modal) {
      closeModal();
    }
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      modal.classList.remove('is-open');
      confirmModal.classList.remove('is-open');
      successModal.classList.remove('is-open');
    }
  });

  modal.querySelector('[data-staff-change-submit]').addEventListener('click', function () {
    modal.classList.remove('is-open');
    confirmModal.classList.add('is-open');
  });

  confirmModal.querySelector('[data-confirm-submit]').addEventListener('click', function () {
    confirmModal.classList.remove('is-open');
    successModal.classList.add('is-open');
    window.setTimeout(function () {
      changeForm.submit();
    }, 450);
  });

  confirmModal.querySelector('[data-confirm-cancel]').addEventListener('click', function () {
    confirmModal.classList.remove('is-open');
    modal.classList.add('is-open');
  });

  confirmModal.querySelector('[data-confirm-close]').addEventListener('click', function () {
    confirmModal.classList.remove('is-open');
    activeRow = null;
  });

  successModal.querySelector('[data-success-close]').addEventListener('click', function () {
    successModal.classList.remove('is-open');
    activeRow = null;
  });

  var searchInput = modal.querySelector('[data-staff-search]');
  var staffSelect = modal.querySelector('[data-new-staff-select]');
  searchInput.addEventListener('input', function () {
    var keyword = searchInput.value.trim().toLowerCase();
    Array.prototype.forEach.call(staffSelect.options, function (option) {
      option.hidden = keyword && !option.text.toLowerCase().includes(keyword);
    });
  });
});
