function showToast(message, type = "success") {
  const toast = document.getElementById("toast");
  if (!toast) return;
  toast.textContent = message;
  toast.className = `toast ${type}`;
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => {
    toast.classList.add("hidden");
  }, 3200);
}

async function checkHealth() {
  const indicator = document.getElementById("health-indicator");
  if (!indicator) return;
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    indicator.textContent = data.status === "ok" ? "Online" : "Degraded";
  } catch {
    indicator.textContent = "Offline";
  }
}

let editingEmployeeId = null;

function openRegisterModal() {
  const modal = document.getElementById("employee-modal");
  const form = document.getElementById("employee-form");
  const errBox = document.getElementById("form-error");
  const title = document.getElementById("modal-title");
  const submitBtn = document.getElementById("submit-employee-btn");
  if (!modal || !form) return;
  editingEmployeeId = null;
  form.reset();
  if (title) title.textContent = "Register New Employee";
  if (submitBtn) submitBtn.textContent = "Save Employee";
  document.getElementById("hire_date").value = new Date().toISOString().slice(0, 10);
  if (errBox) {
    errBox.textContent = "";
    errBox.classList.add("hidden");
  }
  modal.classList.remove("hidden");
}

function openEditModal(employeeId) {
  const emp = (window.__employeesCache || []).find((item) => item.id === employeeId);
  if (!emp) return;
  const modal = document.getElementById("employee-modal");
  const form = document.getElementById("employee-form");
  const errBox = document.getElementById("form-error");
  const title = document.getElementById("modal-title");
  const submitBtn = document.getElementById("submit-employee-btn");
  if (!modal || !form) return;

  editingEmployeeId = emp.id;
  if (title) title.textContent = `Edit Employee (${emp.employee_code})`;
  if (submitBtn) submitBtn.textContent = "Update Employee";
  form.full_name.value = emp.full_name;
  form.email.value = emp.email;
  form.department.value = emp.department;
  form.role.value = emp.role;
  form.salary.value = emp.salary;
  form.hire_date.value = emp.hire_date;
  form.employee_code.value = emp.employee_code;
  form.status.value = emp.status;

  if (errBox) {
    errBox.textContent = "";
    errBox.classList.add("hidden");
  }
  modal.classList.remove("hidden");
}

function closeEmployeeModal() {
  const modal = document.getElementById("employee-modal");
  editingEmployeeId = null;
  if (modal) modal.classList.add("hidden");
}

async function handleEmployeeFormSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const errBox = document.getElementById("form-error");
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());
  if (!payload.employee_code) delete payload.employee_code;

  const isEdit = editingEmployeeId !== null;
  const url = isEdit ? `/api/employees/${editingEmployeeId}` : "/api/employees";
  const method = isEdit ? "PUT" : "POST";

  try {
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      const detailText = data.details
        ? Object.entries(data.details)
            .map(([k, v]) => `${k}: ${v}`)
            .join(" | ")
        : data.error || "Unable to save employee.";
      if (errBox) {
        errBox.textContent = detailText;
        errBox.classList.remove("hidden");
      }
      return;
    }

    closeEmployeeModal();
    showToast(
      isEdit
        ? `Updated ${data.employee.full_name} (${data.employee.employee_code})`
        : `Registered ${data.employee.full_name} (${data.employee.employee_code})`,
      "success"
    );
    if (typeof window.refreshEmployees === "function") {
      await window.refreshEmployees();
    }
  } catch {
    showToast("Network error while saving employee.", "error");
  }
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text == null ? "" : String(text);
  return div.innerHTML;
}

function formatCurrency(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));
}

function statusBadgeClass(status) {
  if (status === "Active") return "badge-active";
  if (status === "On Leave") return "badge-leave";
  return "badge-inactive";
}

function renderStats(stats) {
  if (!stats) return;
  document.getElementById("stat-total").textContent = stats.total_employees ?? 0;
  document.getElementById("stat-active").textContent = stats.active_employees ?? 0;
  document.getElementById("stat-departments").textContent = stats.departments_count ?? 0;
  document.getElementById("stat-salary").textContent = formatCurrency(stats.average_salary);
}

function renderEmployeesTable(employees) {
  const tbody = document.getElementById("employees-tbody");
  if (!tbody) return;
  if (!employees.length) {
    tbody.innerHTML = '<tr><td colspan="8" class="empty-state">No employees match the current filters.</td></tr>';
    return;
  }

  tbody.innerHTML = employees
    .map(
      (emp) => `
      <tr data-employee-id="${emp.id}">
        <td><code>${escapeHtml(emp.employee_code)}</code></td>
        <td>
          <div class="emp-name">${escapeHtml(emp.full_name)}</div>
          <div class="emp-email">${escapeHtml(emp.email)}</div>
        </td>
        <td>${escapeHtml(emp.department)}</td>
        <td>${escapeHtml(emp.role)}</td>
        <td>${formatCurrency(emp.salary)}</td>
        <td>${escapeHtml(emp.hire_date)}</td>
        <td><span class="badge ${statusBadgeClass(emp.status)}">${escapeHtml(emp.status)}</span></td>
        <td>
          <div class="actions-cell" data-actions-for="${emp.id}">
            <button class="btn btn-secondary btn-sm edit-btn" type="button" data-id="${emp.id}">Edit</button>
            <button class="btn btn-danger btn-sm delete-btn" type="button" data-id="${emp.id}">Delete</button>
          </div>
        </td>
      </tr>`
    )
    .join("");
}

async function refreshEmployees() {
  const search = document.getElementById("search-input")?.value.trim() || "";
  const department = document.getElementById("filter-department")?.value || "";
  const status = document.getElementById("filter-status")?.value || "";
  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (department) params.set("department", department);
  if (status) params.set("status", status);

  const query = params.toString();
  try {
    const res = await fetch(`/api/employees${query ? `?${query}` : ""}`);
    const data = await res.json();
    if (!res.ok) {
      showToast(data.error || "Failed to load employees.", "error");
      return;
    }
    window.__employeesCache = data.employees || [];
    renderStats(data.stats);
    renderEmployeesTable(window.__employeesCache);
    if (typeof window.onEmployeesRendered === "function") {
      window.onEmployeesRendered(window.__employeesCache);
    }
  } catch {
    showToast("Network error while loading employees.", "error");
  }
}

window.refreshEmployees = refreshEmployees;

let pendingDeleteId = null;

function openDeleteModal(employeeId) {
  const emp = (window.__employeesCache || []).find((item) => item.id === employeeId);
  if (!emp) return;
  pendingDeleteId = emp.id;
  const modal = document.getElementById("delete-modal");
  const text = document.getElementById("delete-confirm-text");
  if (text) {
    text.textContent = `Are you sure you want to remove ${emp.full_name} (${emp.employee_code}) from the directory?`;
  }
  if (modal) modal.classList.remove("hidden");
}

function closeDeleteModal() {
  pendingDeleteId = null;
  const modal = document.getElementById("delete-modal");
  if (modal) modal.classList.add("hidden");
}

async function confirmDeleteEmployee() {
  if (pendingDeleteId === null) return;
  try {
    const res = await fetch(`/api/employees/${pendingDeleteId}`, {
      method: "DELETE",
    });
    const data = await res.json();
    if (!res.ok) {
      showToast(data.error || "Unable to delete employee.", "error");
      return;
    }
    closeDeleteModal();
    showToast("Employee record deleted.", "success");
    await refreshEmployees();
  } catch {
    showToast("Network error while deleting employee.", "error");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  checkHealth();
  refreshEmployees();
  const openBtn = document.getElementById("open-register-btn");
  const closeBtn = document.getElementById("close-modal-btn");
  const cancelBtn = document.getElementById("cancel-modal-btn");
  const form = document.getElementById("employee-form");
  const searchInput = document.getElementById("search-input");
  const deptFilter = document.getElementById("filter-department");
  const statusFilter = document.getElementById("filter-status");
  const closeDeleteBtn = document.getElementById("close-delete-modal-btn");
  const cancelDeleteBtn = document.getElementById("cancel-delete-btn");
  const confirmDeleteBtn = document.getElementById("confirm-delete-btn");

  if (openBtn) openBtn.addEventListener("click", openRegisterModal);
  if (closeBtn) closeBtn.addEventListener("click", closeEmployeeModal);
  if (cancelBtn) cancelBtn.addEventListener("click", closeEmployeeModal);
  if (form) form.addEventListener("submit", handleEmployeeFormSubmit);
  if (searchInput) searchInput.addEventListener("input", refreshEmployees);
  if (deptFilter) deptFilter.addEventListener("change", refreshEmployees);
  if (statusFilter) statusFilter.addEventListener("change", refreshEmployees);
  if (closeDeleteBtn) closeDeleteBtn.addEventListener("click", closeDeleteModal);
  if (cancelDeleteBtn) cancelDeleteBtn.addEventListener("click", closeDeleteModal);
  if (confirmDeleteBtn) confirmDeleteBtn.addEventListener("click", confirmDeleteEmployee);

  const tbody = document.getElementById("employees-tbody");
  if (tbody) {
    tbody.addEventListener("click", (event) => {
      const editBtn = event.target.closest(".edit-btn");
      if (editBtn) {
        openEditModal(Number(editBtn.dataset.id));
        return;
      }
      const deleteBtn = event.target.closest(".delete-btn");
      if (deleteBtn) {
        openDeleteModal(Number(deleteBtn.dataset.id));
      }
    });
  }
});
