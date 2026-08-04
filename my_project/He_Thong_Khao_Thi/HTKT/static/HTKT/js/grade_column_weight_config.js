document.addEventListener('DOMContentLoaded', () => {
  const body = document.getElementById('grade-column-body');
  const addButton = document.getElementById('add-grade-column');
  const courseSelect = document.getElementById('hoc_phan');
  const courseNameDisplay = document.getElementById('course-name-display');

  const updateIndexes = () => {
    body.querySelectorAll('tr').forEach((row, index) => {
      row.children[1].textContent = String(index + 1);
    });
  };

  const bindRemove = (button) => {
    button.addEventListener('click', () => {
      button.closest('tr').remove();
      updateIndexes();
    });
  };

  document.querySelectorAll('.remove-row').forEach(bindRemove);

  const syncCourseName = () => {
    if (!courseSelect || !courseNameDisplay) return;
    const selected = courseSelect.options[courseSelect.selectedIndex];
    courseNameDisplay.value = selected ? selected.dataset.courseName : '';
  };

  if (courseSelect) {
    courseSelect.addEventListener('change', syncCourseName);
    syncCourseName();
  }

  addButton.addEventListener('click', () => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td><input type="checkbox" aria-label="Chọn cột điểm"></td>
      <td></td>
      <td><input class="column-name-input" type="text" name="column_name" form="grade-config-form" placeholder="Tên cột điểm"></td>
      <td><input class="weight-input" type="number" name="column_weight" min="0" max="100" value="0" form="grade-config-form"></td>
      <td><input class="description-input" type="text" name="column_description" form="grade-config-form" placeholder="Mô tả"></td>
      <td><button class="remove-row" type="button" aria-label="Xóa cột điểm">⌫</button></td>
    `;
    body.appendChild(row);
    bindRemove(row.querySelector('.remove-row'));
    updateIndexes();
  });
});
