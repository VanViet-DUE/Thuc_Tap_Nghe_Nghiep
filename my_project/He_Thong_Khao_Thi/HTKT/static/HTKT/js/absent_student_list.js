document.addEventListener('DOMContentLoaded', () => {
  const openModal = (modal) => {
    if (!modal) return;
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
  };

  const closeModal = (modal) => {
    if (!modal) return;
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
  };

  document.querySelectorAll('.clickable-row[data-modal-id]').forEach((row) => {
    row.addEventListener('click', () => {
      openModal(document.getElementById(row.dataset.modalId));
    });
  });

  document.querySelectorAll('.detail-overlay').forEach((modal) => {
    modal.addEventListener('click', (event) => {
      if (event.target === modal) {
        closeModal(modal);
      }
    });
  });

  document.querySelectorAll('.detail-close').forEach((button) => {
    button.addEventListener('click', () => {
      closeModal(button.closest('.detail-overlay'));
    });
  });
});
