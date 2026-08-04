document.addEventListener('DOMContentLoaded', function () {
  var modals = {
    absent: document.querySelector('[data-modal="absent"]'),
    violation: document.querySelector('[data-modal="violation"]'),
  };

  function openModal(name) {
    if (modals[name]) {
      modals[name].classList.add('is-open');
    }
  }

  function closeModal(modal) {
    modal.classList.remove('is-open');
    modal.querySelectorAll('input[type="checkbox"]').forEach(function (checkbox) {
      checkbox.checked = false;
    });
  }

  document.querySelectorAll('[data-open-modal]').forEach(function (button) {
    button.addEventListener('click', function () {
      openModal(button.dataset.openModal);
    });
  });

  document.querySelectorAll('[data-close-modal]').forEach(function (button) {
    button.addEventListener('click', function () {
      closeModal(button.closest('.modal-backdrop'));
    });
  });

  document.querySelectorAll('.modal-backdrop').forEach(function (modal) {
    modal.addEventListener('click', function (event) {
      if (event.target === modal) {
        closeModal(modal);
      }
    });
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      document.querySelectorAll('.modal-backdrop.is-open').forEach(closeModal);
    }
  });

  document.querySelectorAll('[data-remove-row]').forEach(function (button) {
    button.addEventListener('click', function () {
      removeRow(button.closest('tr'));
    });
  });

  var absentAddButton = document.querySelector('[data-add-absent]');
  if (absentAddButton) {
    absentAddButton.addEventListener('click', function () {
      addAbsentStudents();
    });
  }

  var absentSearch = document.querySelector('[data-absent-search]');
  if (absentSearch) {
    absentSearch.addEventListener('input', function () {
      var keyword = absentSearch.value.trim().toLowerCase();
      document.querySelectorAll('[data-absent-option]').forEach(function (row) {
        row.hidden = keyword && !row.dataset.search.toLowerCase().includes(keyword);
      });
    });
  }

  var violationAddButton = document.querySelector('[data-add-violation]');
  if (violationAddButton) {
    violationAddButton.addEventListener('click', function () {
      addViolationStudent();
    });
  }

  var violationStudents = {};
  document.querySelectorAll('[data-violation-student]').forEach(function (student) {
    violationStudents[student.dataset.code] = {
      id: student.dataset.code,
      code: student.dataset.code,
      name: student.dataset.name,
      className: student.dataset.className,
    };
  });

  var violationStudentCode = document.querySelector('[data-violation-student-code]');
  if (violationStudentCode) {
    violationStudentCode.addEventListener('input', fillViolationStudent);
    violationStudentCode.addEventListener('change', fillViolationStudent);
  }

  function selectedStudents(modal) {
    return Array.from(modal.querySelectorAll('input[type="checkbox"]:checked')).map(function (checkbox) {
      var row = checkbox.closest('tr');
      var noteInput = row ? row.querySelector('[data-absent-note]') : null;
      return {
        id: checkbox.value,
        code: checkbox.dataset.code,
        name: checkbox.dataset.name,
        className: checkbox.dataset.className,
        note: noteInput ? noteInput.value.trim() : '',
      };
    });
  }

  function hasRow(tableBody, studentId) {
    return Boolean(tableBody.querySelector('[data-student-id="' + CSS.escape(studentId) + '"]'));
  }

  function ensureNoEmptyRow(tableBody) {
    var emptyRow = tableBody.querySelector('[data-empty-row]');
    if (emptyRow) {
      emptyRow.remove();
    }
  }

  function reindexRows(tableBody) {
    tableBody.querySelectorAll('tr[data-student-id]').forEach(function (row, index) {
      var indexCell = row.querySelector('[data-row-index]');
      var hiddenInputs = Array.prototype.slice.call(indexCell.querySelectorAll('input[type="hidden"]'));
      indexCell.textContent = index + 1;
      hiddenInputs.forEach(function (input) {
        indexCell.appendChild(input);
      });
    });
  }

  function removeRow(row) {
    if (!row) {
      return;
    }

    var tableBody = row.parentElement;
    var colspan = row.children.length;
    row.remove();
    reindexRows(tableBody);

    if (!tableBody.querySelector('tr[data-student-id]')) {
      var emptyRow = document.createElement('tr');
      emptyRow.dataset.emptyRow = 'true';
      emptyRow.innerHTML = '<td class="empty-row" colspan="' + colspan + '">Chưa có dữ liệu.</td>';
      tableBody.appendChild(emptyRow);
    }
  }

  function removeButtonCell() {
    return '<td><button class="remove-icon" type="button" data-remove-row>×</button></td>';
  }

  function addAbsentStudents() {
    var modal = modals.absent;
    var tableBody = document.querySelector('[data-absent-body]');
    selectedStudents(modal).forEach(function (student) {
      if (hasRow(tableBody, student.id)) {
        return;
      }

      ensureNoEmptyRow(tableBody);
      var row = document.createElement('tr');
      row.dataset.studentId = student.id;
      row.innerHTML =
        '<td data-row-index><input type="hidden" name="absent_student_code" value="' + student.code + '"><input type="hidden" name="absent_note" value="' + (student.note || '') + '"></td>' +
        '<td>' + student.code + '</td>' +
        '<td>' + student.name + '</td>' +
        '<td>' + student.className + '</td>' +
        '<td>' + (student.note || '-') + '</td>' +
        removeButtonCell();
      tableBody.appendChild(row);
      row.querySelector('[data-remove-row]').addEventListener('click', function () {
        removeRow(row);
      });
    });
    reindexRows(tableBody);
    closeModal(modal);
  }

  function fillViolationStudent() {
    var modal = modals.violation;
    var code = modal.querySelector('[data-violation-student-code]').value.trim();
    var student = violationStudents[code];
    modal.querySelector('[data-violation-student-name]').value = student ? student.name : '';
    modal.querySelector('[data-violation-student-class]').value = student ? student.className : '';
  }

  function addViolationStudent() {
    var modal = modals.violation;
    var tableBody = document.querySelector('[data-violation-body]');
    var codeInput = modal.querySelector('[data-violation-student-code]');
    var code = codeInput.value.trim();
    var student = violationStudents[code];

    if (!student || hasRow(tableBody, student.id)) {
      return;
    }

    var penaltySelect = modal.querySelector('[data-violation-penalty]');
    var selectedPenalty = penaltySelect.options[penaltySelect.selectedIndex];
    var contentInput = modal.querySelector('[data-violation-content]');
    var content = contentInput.value.trim() || (selectedPenalty ? selectedPenalty.dataset.content : '-') || '-';
    var penalty = selectedPenalty ? (selectedPenalty.dataset.penalty || selectedPenalty.text) : '-';
    var penaltyId = selectedPenalty ? selectedPenalty.value : '';
    var evidenceInput = modal.querySelector('[data-violation-evidence]');
    var evidence = evidenceInput.value.trim() || '-';

    ensureNoEmptyRow(tableBody);
    var row = document.createElement('tr');
    row.dataset.studentId = student.id;
    row.innerHTML =
      '<td data-row-index><input type="hidden" name="violation_student_code" value="' + student.code + '"><input type="hidden" name="violation_content" value="' + content + '"><input type="hidden" name="violation_evidence" value="' + evidence + '"><input type="hidden" name="violation_penalty" value="' + penaltyId + '"></td>' +
      '<td>' + student.code + '</td>' +
      '<td>' + student.name + '</td>' +
      '<td>' + student.className + '</td>' +
      '<td class="text-left">' + content + '</td>' +
      '<td>' + evidence + '</td>' +
      '<td>' + penalty + '</td>' +
      removeButtonCell();
    tableBody.appendChild(row);
    row.querySelector('[data-remove-row]').addEventListener('click', function () {
      removeRow(row);
    });

    reindexRows(tableBody);
    closeModal(modal);
    codeInput.value = '';
    modal.querySelector('[data-violation-student-name]').value = '';
    modal.querySelector('[data-violation-student-class]').value = '';
    contentInput.value = '';
    evidenceInput.value = '';
  }
});
