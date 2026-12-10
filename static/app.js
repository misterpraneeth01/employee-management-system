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

document.addEventListener("DOMContentLoaded", () => {
  checkHealth();
});
