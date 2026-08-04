document.addEventListener('DOMContentLoaded', () => {
  const body = document.getElementById('penalty-body');
  const addButton = document.getElementById('add-penalty-row');
  const deleteForm = document.getElementById('delete-penalty-form');
  const deleteInput = document.getElementById('delete-penalty-id');

  const updateIndexes = () => {
    body.querySelectorAll('tr').forEach((row, index) => {
      row.children[1].textContent = String(index + 1);
    });
  };

  const bindRow = (row) => {
    const relativeInput = row.querySelector('[name="relative_penalty"]');
    const absoluteInput = row.querySelector('[name="absolute_penalty"]');
    const removeButton = row.querySelector('.remove-row');

    relativeInput.addEventListener('input', () => {
      if (relativeInput.value !== '') {
        absoluteInput.value = '';
      }
    });

    absoluteInput.addEventListener('input', () => {
      if (absoluteInput.value !== '') {
        relativeInput.value = '';
      }
    });

    removeButton.addEventListener('click', () => {
      const penaltyId = removeButton.dataset.penaltyId || '';
      if (penaltyId) {
        deleteInput.value = penaltyId;
        const formData = new FormData(deleteForm);
        row.remove();
        updateIndexes();
        fetch(deleteForm.action || window.location.href, {
          method: 'POST',
          body: formData,
          credentials: 'same-origin'
        }).catch(() => {
          deleteForm.submit();
        });
        return;
      }
      row.remove();
      updateIndexes();
    });
  };

  body.querySelectorAll('tr').forEach(bindRow);

  addButton.addEventListener('click', () => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td><input type="checkbox" aria-label="Chọn mức xử phạt"></td>
      <td></td>
      <td>
        <input type="hidden" name="penalty_id" value="">
        <input class="violation-name-input" type="text" name="violation_name">
      </td>
      <td><input class="penalty-number-input" type="number" name="relative_penalty" min="0" max="100"></td>
      <td><input class="penalty-number-input" type="number" name="absolute_penalty" min="0" max="10"></td>
      <td><input class="penalty-description-input" type="text" name="description"></td>
      <td><button class="remove-row" type="button" aria-label="Xóa mức xử phạt"></button></td>
    `;
    body.appendChild(row);
    bindRow(row);
    updateIndexes();
  });
});
