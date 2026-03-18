const state = {
  token: localStorage.getItem("taskflow_token") || "",
  user: JSON.parse(localStorage.getItem("taskflow_user") || "null"),
  tasks: [],
  filters: {
    search: "",
    completed: "all",
    priority: "all",
  },
};

const els = {
  heroSection: document.getElementById("heroSection"),
  dashboard: document.getElementById("dashboard"),
  userBadge: document.getElementById("userBadge"),
  currentUsername: document.getElementById("currentUsername"),
  greeting: document.getElementById("greeting"),
  totalTasks: document.getElementById("totalTasks"),
  completedTasks: document.getElementById("completedTasks"),
  highPriorityTasks: document.getElementById("highPriorityTasks"),
  authAlert: document.getElementById("authAlert"),
  loginForm: document.getElementById("loginForm"),
  registerForm: document.getElementById("registerForm"),
  taskForm: document.getElementById("taskForm"),
  editTaskForm: document.getElementById("editTaskForm"),
  tasksGrid: document.getElementById("tasksGrid"),
  emptyState: document.getElementById("emptyState"),
  statusFilter: document.getElementById("statusFilter"),
  priorityFilter: document.getElementById("priorityFilter"),
  searchInput: document.getElementById("searchInput"),
  refreshBtn: document.getElementById("refreshBtn"),
  logoutBtn: document.getElementById("logoutBtn"),
  toast: document.getElementById("toast"),
  editModal: document.getElementById("editModal"),
};

const tabButtons = document.querySelectorAll(".tab-btn");
const panels = document.querySelectorAll(".panel");
const tabSwitchActions = document.querySelectorAll("[data-switch-tab]");
const modalClosers = document.querySelectorAll("[data-close-modal]");

function showToast(message, type = "success") {
  els.toast.textContent = message;
  els.toast.className = `toast ${type}`;
  els.toast.classList.remove("hidden");
  clearTimeout(showToast.timer);
  showToast.timer = setTimeout(() => els.toast.classList.add("hidden"), 2600);
}

function showAuthAlert(message, type = "error") {
  els.authAlert.textContent = message;
  els.authAlert.className = `inline-alert ${type}`;
  els.authAlert.classList.remove("hidden");
}

function clearAuthAlert() {
  els.authAlert.classList.add("hidden");
  els.authAlert.textContent = "";
}

function switchTab(tab) {
  tabButtons.forEach((btn) => btn.classList.toggle("active", btn.dataset.tab === tab));
  panels.forEach((panel) => panel.classList.toggle("active", panel.id === `${tab}Form`));
  clearAuthAlert();
}

async function apiFetch(path, options = {}) {
  const headers = {
    ...(options.body ? { "Content-Type": "application/json" } : {}),
    ...(state.token ? { Authorization: `Bearer ${state.token}` } : {}),
    ...(options.headers || {}),
  };

  const response = await fetch(path, { ...options, headers });
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.error || data.message || "Có lỗi xảy ra.");
  }

  return data;
}

function setSession(token, user) {
  state.token = token;
  state.user = user;
  localStorage.setItem("taskflow_token", token);
  localStorage.setItem("taskflow_user", JSON.stringify(user));
  renderShell();
}

function clearSession() {
  state.token = "";
  state.user = null;
  state.tasks = [];
  localStorage.removeItem("taskflow_token");
  localStorage.removeItem("taskflow_user");
  renderShell();
}

function renderShell() {
  const authenticated = Boolean(state.token && state.user);
  els.heroSection.classList.toggle("hidden", authenticated);
  els.dashboard.classList.toggle("hidden", !authenticated);
  els.userBadge.classList.toggle("hidden", !authenticated);

  if (authenticated) {
    els.currentUsername.textContent = state.user.username;
    els.greeting.textContent = `Xin chào, ${state.user.username} ✨`;
    loadTasks();
  } else {
    els.tasksGrid.innerHTML = "";
    els.emptyState.classList.add("hidden");
  }
}

function formatDate(value) {
  if (!value) return "Chưa đặt";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleDateString("vi-VN", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  });
}

function priorityLabel(priority) {
  return { low: "Low", medium: "Medium", high: "High" }[priority] || priority;
}

function updateSummary() {
  const total = state.tasks.length;
  const completed = state.tasks.filter((task) => task.completed).length;
  const highPriority = state.tasks.filter((task) => task.priority === "high").length;
  els.totalTasks.textContent = total;
  els.completedTasks.textContent = completed;
  els.highPriorityTasks.textContent = highPriority;
}

function taskCard(task) {
  return `
    <article class="task-card ${task.completed ? "completed" : ""}">
      <div class="task-head">
        <div>
          <h4>${escapeHtml(task.title)}</h4>
          <p class="task-desc">${escapeHtml(task.description || "Không có mô tả")}</p>
        </div>
      </div>
      <div class="badge-row">
        <span class="badge priority-${task.priority}">${priorityLabel(task.priority)}</span>
        <span class="badge ${task.completed ? "status-done" : "status-open"}">
          ${task.completed ? "Đã hoàn thành" : "Đang thực hiện"}
        </span>
      </div>
      <div class="task-meta">
        <div class="meta-item">
          <span class="meta-label">Hạn hoàn thành</span>
          <span class="meta-value">${formatDate(task.due_date)}</span>
        </div>
        <div class="meta-item">
          <span class="meta-label">Tạo lúc</span>
          <span class="meta-value">${formatDate(task.created_at)}</span>
        </div>
      </div>
      <div class="task-actions">
        <button class="ghost-btn" onclick="openEditModal(${task.id})">Sửa</button>
        ${!task.completed ? `<button class="primary-btn" onclick="completeTask(${task.id})">Hoàn thành</button>` : `<button class="secondary-btn" disabled>Đã xong</button>`}
        <button class="danger-btn" onclick="deleteTask(${task.id})">Xoá</button>
      </div>
    </article>
  `;
}

function renderTasks() {
  updateSummary();
  if (!state.tasks.length) {
    els.tasksGrid.innerHTML = "";
    els.emptyState.classList.remove("hidden");
    return;
  }

  els.emptyState.classList.add("hidden");
  els.tasksGrid.innerHTML = state.tasks.map(taskCard).join("");
}

function buildQuery() {
  const params = new URLSearchParams();
  if (state.filters.search.trim()) params.set("search", state.filters.search.trim());
  if (state.filters.completed !== "all") params.set("completed", state.filters.completed);
  if (state.filters.priority !== "all") params.set("priority", state.filters.priority);
  const query = params.toString();
  return query ? `/tasks?${query}` : "/tasks";
}

async function loadTasks() {
  try {
    const tasks = await apiFetch(buildQuery());
    state.tasks = tasks;
    renderTasks();
  } catch (error) {
    showToast(error.message, "error");
    if (/token|authentication/i.test(error.message)) {
      clearSession();
    }
  }
}

function resetTaskForm() {
  els.taskForm.reset();
  els.taskForm.priority.value = "medium";
}

function openModal() {
  els.editModal.classList.remove("hidden");
  els.editModal.setAttribute("aria-hidden", "false");
}

function closeModal() {
  els.editModal.classList.add("hidden");
  els.editModal.setAttribute("aria-hidden", "true");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

window.openEditModal = function openEditModal(taskId) {
  const task = state.tasks.find((item) => item.id === taskId);
  if (!task) return;

  els.editTaskForm.task_id.value = task.id;
  els.editTaskForm.title.value = task.title;
  els.editTaskForm.description.value = task.description || "";
  els.editTaskForm.priority.value = task.priority || "medium";
  els.editTaskForm.due_date.value = task.due_date || "";
  els.editTaskForm.completed.checked = task.completed;
  openModal();
};

window.completeTask = async function completeTask(taskId) {
  try {
    await apiFetch(`/tasks/${taskId}/complete`, { method: "PATCH" });
    showToast("Đã đánh dấu hoàn thành.");
    await loadTasks();
  } catch (error) {
    showToast(error.message, "error");
  }
};

window.deleteTask = async function deleteTask(taskId) {
  const ok = window.confirm("Bạn có chắc muốn xoá task này không?");
  if (!ok) return;

  try {
    await apiFetch(`/tasks/${taskId}`, { method: "DELETE" });
    showToast("Đã xoá task.");
    await loadTasks();
  } catch (error) {
    showToast(error.message, "error");
  }
};

els.loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearAuthAlert();
  const formData = new FormData(els.loginForm);
  const payload = Object.fromEntries(formData.entries());

  try {
    const data = await apiFetch("/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setSession(data.token, data.user);
    els.loginForm.reset();
    showToast("Đăng nhập thành công.");
  } catch (error) {
    showAuthAlert(error.message, "error");
  }
});

els.registerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearAuthAlert();
  const formData = new FormData(els.registerForm);
  const payload = Object.fromEntries(formData.entries());

  try {
    await apiFetch("/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    showAuthAlert("Tạo tài khoản thành công. Hãy đăng nhập để tiếp tục.", "success");
    els.registerForm.reset();
    switchTab("login");
  } catch (error) {
    showAuthAlert(error.message, "error");
  }
});

els.taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(els.taskForm);
  const payload = Object.fromEntries(formData.entries());
  if (!payload.due_date) delete payload.due_date;

  try {
    await apiFetch("/tasks", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    resetTaskForm();
    showToast("Tạo task thành công.");
    await loadTasks();
  } catch (error) {
    showToast(error.message, "error");
  }
});

els.editTaskForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(els.editTaskForm);
  const payload = Object.fromEntries(formData.entries());
  const taskId = payload.task_id;
  delete payload.task_id;
  payload.completed = els.editTaskForm.completed.checked;
  if (!payload.due_date) payload.due_date = null;

  try {
    await apiFetch(`/tasks/${taskId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
    closeModal();
    showToast("Đã cập nhật task.");
    await loadTasks();
  } catch (error) {
    showToast(error.message, "error");
  }
});

els.refreshBtn.addEventListener("click", loadTasks);
els.logoutBtn.addEventListener("click", () => {
  clearSession();
  showToast("Bạn đã đăng xuất.");
});

els.searchInput.addEventListener("input", (event) => {
  state.filters.search = event.target.value;
  loadTasks();
});

els.statusFilter.addEventListener("change", (event) => {
  state.filters.completed = event.target.value;
  loadTasks();
});

els.priorityFilter.addEventListener("change", (event) => {
  state.filters.priority = event.target.value;
  loadTasks();
});

tabButtons.forEach((button) => button.addEventListener("click", () => switchTab(button.dataset.tab)));
tabSwitchActions.forEach((button) => button.addEventListener("click", () => switchTab(button.dataset.switchTab)));
modalClosers.forEach((element) => element.addEventListener("click", closeModal));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeModal();
});

renderShell();
switchTab("login");
