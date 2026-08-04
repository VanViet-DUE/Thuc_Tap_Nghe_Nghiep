document.addEventListener('DOMContentLoaded', () => {
  const openOverlay = (overlay) => {
    if (!overlay) return;
    overlay.classList.add('is-open');
    overlay.setAttribute('aria-hidden', 'false');
  };

  const closeOverlay = (overlay) => {
    if (!overlay) return;
    overlay.classList.remove('is-open');
    overlay.setAttribute('aria-hidden', 'true');
  };

  document.querySelectorAll('.detail-modal').forEach((modal) => {
    const statusSelect = modal.querySelector('.tinh-trang-vang');
    const transferButton = modal.querySelector('.transfer-button');
    const transferredInput = modal.querySelector('.da-chuyen-ca');
    const processInput = modal.querySelector('.hinh-thuc-xu-ly');

    if (!statusSelect || !transferButton || !transferredInput || !processInput) return;

    const syncTransferButton = () => {
      const isAllowedAbsence = statusSelect.value === 'co_phep';
      transferButton.classList.toggle('is-hidden', !isAllowedAbsence);
      if (!isAllowedAbsence) {
        transferredInput.value = '0';
        processInput.value = '-';
      }
    };

    statusSelect.addEventListener('change', syncTransferButton);

    transferButton.addEventListener('click', () => {
      openOverlay(document.getElementById(transferButton.dataset.transferModalId));
    });

    syncTransferButton();
  });

  document.querySelectorAll('.transfer-overlay').forEach((overlay) => {
    overlay.addEventListener('click', (event) => {
      if (event.target === overlay) {
        closeOverlay(overlay);
      }
    });
  });

  document.querySelectorAll('.transfer-close').forEach((button) => {
    button.addEventListener('click', () => {
      closeOverlay(button.closest('.transfer-overlay'));
    });
  });

  document.querySelectorAll('.transfer-choice').forEach((choice) => {
    choice.addEventListener('click', () => {
      const row = choice.closest('tr');
      const table = choice.closest('table');
      table.querySelectorAll('tr').forEach((item) => item.classList.remove('is-selected'));
      row.classList.add('is-selected');
      choice.querySelector('input').checked = true;
    });
  });

  document.querySelectorAll('.transfer-modal').forEach((form) => {
    form.addEventListener('submit', (event) => {
      if (!form.querySelector('input[name="ma_ca_thi"]:checked')) {
        event.preventDefault();
      }
    });
  });

  const errorOverlay = document.getElementById('error-overlay');
  const errorClose = document.querySelector('.error-close');

  if (errorClose && errorOverlay) {
    errorClose.addEventListener('click', () => {
      errorOverlay.remove();
    });
  }

  const successOverlay = document.getElementById('success-overlay');
  const successClose = document.querySelector('.success-close');

  if (successClose && successOverlay) {
    successClose.addEventListener('click', () => {
      successOverlay.remove();
    });
  }
});
