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

function openRegisterModal() {
  const modal = document.getElementById("employee-modal");
  const form = document.getElementById("employee-form");
  const errBox = document.getElementById("form-error");
  if (!modal || !form) return;
  form.reset();
  document.getElementById("hire_date").value = new Date().toISOString().slice(0, 10);
  if (errBox) {
    errBox.textContent = "";
    errBox.classList.add("hidden");
  }
  modal.classList.remove("hidden");
}

function closeEmployeeModal() {
  const modal = document.getElementById("employee-modal");
  if (modal) modal.classList.add("hidden");
}

async function handleEmployeeFormSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const errBox = document.getElementById("form-error");
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());
  if (!payload.employee_code) delete payload.employee_code;

  try {
    const res = await fetch("/api/employees", {
      method: "POST",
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
    showToast(`Registered ${data.employee.full_name} (${data.employee.employee_code})`, "success");
    if (typeof window.refreshEmployees === "function") {
      await window.refreshEmployees();
    }
  } catch {
    showToast("Network error while registering employee.", "error");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  checkHealth();
  const openBtn = document.getElementById("open-register-btn");
  const closeBtn = document.getElementById("close-modal-btn");
  const cancelBtn = document.getElementById("cancel-modal-btn");
  const form = document.getElementById("employee-form");

  if (openBtn) openBtn.addEventListener("click", openRegisterModal);
  if (closeBtn) closeBtn.addEventListener("click", closeEmployeeModal);
  if (cancelBtn) cancelBtn.addEventListener("click", closeEmployeeModal);
  if (form) form.addEventListener("submit", handleEmployeeFormSubmit);
});
