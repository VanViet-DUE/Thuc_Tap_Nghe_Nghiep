document.addEventListener('DOMContentLoaded', () => {
  const downloadButton = document.getElementById('download-template-button');
  const downloadFrame = document.getElementById('excel-download-frame');
  const overlay = document.getElementById('excel-success-overlay');
  const fileName = document.getElementById('excel-file-name');
  const closeButtons = document.querySelectorAll('.excel-success-close, .excel-close-button');
  const uploadButton = document.getElementById('open-upload-button');
  const uploadOverlay = document.getElementById('excel-upload-overlay');
  const uploadCloseButtons = document.querySelectorAll('.excel-upload-close, .cancel-upload-button');
  const fileInput = document.getElementById('excel-file-input');
  const selectedFileName = document.getElementById('selected-excel-name');

  const closeOverlay = () => {
    overlay.classList.remove('is-open');
    overlay.setAttribute('aria-hidden', 'true');
  };

  if (downloadButton) {
    downloadButton.addEventListener('click', () => {
      const url = downloadButton.dataset.downloadUrl;
      if (!url) return;
      downloadFrame.src = url;
      fileName.textContent = downloadButton.dataset.fileName || '';
      overlay.classList.add('is-open');
      overlay.setAttribute('aria-hidden', 'false');
    });
  }

  closeButtons.forEach((button) => {
    button.addEventListener('click', closeOverlay);
  });

  overlay.addEventListener('click', (event) => {
    if (event.target === overlay) {
      closeOverlay();
    }
  });

  const closeUploadOverlay = () => {
    uploadOverlay.classList.remove('is-open');
    uploadOverlay.setAttribute('aria-hidden', 'true');
  };

  if (uploadButton) {
    uploadButton.addEventListener('click', () => {
      uploadOverlay.classList.add('is-open');
      uploadOverlay.setAttribute('aria-hidden', 'false');
    });
  }

  uploadCloseButtons.forEach((button) => {
    button.addEventListener('click', closeUploadOverlay);
  });

  uploadOverlay.addEventListener('click', (event) => {
    if (event.target === uploadOverlay) {
      closeUploadOverlay();
    }
  });

  if (fileInput) {
    fileInput.addEventListener('change', () => {
      selectedFileName.textContent = fileInput.files.length
        ? fileInput.files[0].name
        : 'Chỉ chấp nhận file .xlsx, dung lượng tối đa 5MB';
    });
  }
});
