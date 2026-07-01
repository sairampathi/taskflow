// TaskFlow frontend — vanilla JS, no framework/build step needed.
const API_BASE = "/api";

const state = {
  token: localStorage.getItem("tf_token") || null,
  user: JSON.parse(localStorage.getItem("tf_user") || "null"),
  tasks: [],
};

// ---------- API helpers ----------
async function apiRequest(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) headers["Authorization"] = `Bearer ${state.token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Something went wrong");
  return data;
}

// ---------- Auth ----------
const authScreen = document.getElementById("auth-screen");
const dashboard = document.getElementById("dashboard");

function showDashboard() {
  authScreen.classList.add("hidden");
  dashboard.classList.remove("hidden");
  document.getElementById("user-greeting").textContent = `Hi, ${state.user.name.split(" ")[0]}`;
  loadTasks();
}

function showAuth() {
  dashboard.classList.add("hidden");
  authScreen.classList.remove("hidden");
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    const tab = btn.dataset.tab;
    document.getElementById("login-form").classList.toggle("hidden", tab !== "login");
    document.getElementById("register-form").classList.toggle("hidden", tab !== "register");
  });
});

document.getElementById("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errEl = document.getElementById("login-error");
  errEl.textContent = "";
  try {
    const data = await apiRequest("/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: document.getElementById("login-email").value,
        password: document.getElementById("login-password").value,
      }),
    });
    setSession(data.token, data.user);
    showDashboard();
  } catch (err) {
    errEl.textContent = err.message;
  }
});

document.getElementById("register-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errEl = document.getElementById("register-error");
  errEl.textContent = "";
  try {
    const data = await apiRequest("/auth/register", {
      method: "POST",
      body: JSON.stringify({
        name: document.getElementById("register-name").value,
        email: document.getElementById("register-email").value,
        password: document.getElementById("register-password").value,
      }),
    });
    setSession(data.token, data.user);
    showDashboard();
  } catch (err) {
    errEl.textContent = err.message;
  }
});

document.getElementById("logout-btn").addEventListener("click", () => {
  state.token = null;
  state.user = null;
  localStorage.removeItem("tf_token");
  localStorage.removeItem("tf_user");
  showAuth();
});

function setSession(token, user) {
  state.token = token;
  state.user = user;
  localStorage.setItem("tf_token", token);
  localStorage.setItem("tf_user", JSON.stringify(user));
}

// ---------- Tasks ----------
async function loadTasks() {
  try {
    const [{ tasks }, stats] = await Promise.all([
      apiRequest("/tasks"),
      apiRequest("/tasks/stats"),
    ]);
    state.tasks = tasks;
    renderStats(stats);
    renderBoard();
  } catch (err) {
    if (err.message.includes("expired") || err.message.includes("Invalid token")) {
      showAuth();
    }
  }
}

function renderStats(stats) {
  document.getElementById("stat-total").textContent = stats.total;
  document.getElementById("stat-todo").textContent = stats.todo;
  document.getElementById("stat-progress").textContent = stats.in_progress;
  document.getElementById("stat-done").textContent = stats.done;
}

function renderBoard() {
  const columns = { todo: [], in_progress: [], done: [] };
  state.tasks.forEach((t) => columns[t.status].push(t));

  Object.entries(columns).forEach(([status, tasks]) => {
    const el = document.getElementById(`col-${status}`);
    el.innerHTML = "";
    if (tasks.length === 0) {
      el.innerHTML = `<div class="empty-col">Nothing here yet</div>`;
      return;
    }
    tasks.forEach((task) => el.appendChild(taskCard(task)));
  });
}

function taskCard(task) {
  const card = document.createElement("div");
  card.className = `task-card priority-${task.priority}`;
  card.innerHTML = `
    <div class="task-title">${escapeHtml(task.title)}</div>
    ${task.description ? `<div class="task-desc">${escapeHtml(task.description)}</div>` : ""}
    <div class="task-meta">
      <span class="pill pill-${task.priority}">${task.priority}</span>
      ${task.due_date ? `<span class="due-date">Due ${formatDate(task.due_date)}</span>` : ""}
    </div>
  `;
  card.addEventListener("click", () => openTaskModal(task));
  return card;
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function formatDate(iso) {
  const d = new Date(iso + "T00:00:00");
  return d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
}

// ---------- Task modal ----------
const modal = document.getElementById("task-modal");
const taskForm = document.getElementById("task-form");
const deleteBtn = document.getElementById("delete-task-btn");

function openTaskModal(task = null) {
  taskForm.reset();
  document.getElementById("modal-title").textContent = task ? "Edit task" : "New task";
  document.getElementById("task-id").value = task ? task.id : "";
  document.getElementById("task-title").value = task ? task.title : "";
  document.getElementById("task-description").value = task ? task.description : "";
  document.getElementById("task-priority").value = task ? task.priority : "medium";
  document.getElementById("task-status").value = task ? task.status : "todo";
  document.getElementById("task-due-date").value = task ? task.due_date || "" : "";
  deleteBtn.classList.toggle("hidden", !task);
  modal.classList.remove("hidden");
}

function closeModal() {
  modal.classList.add("hidden");
}

document.getElementById("new-task-btn").addEventListener("click", () => openTaskModal());
document.getElementById("modal-close").addEventListener("click", closeModal);
modal.addEventListener("click", (e) => { if (e.target === modal) closeModal(); });

taskForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = document.getElementById("task-id").value;
  const payload = {
    title: document.getElementById("task-title").value,
    description: document.getElementById("task-description").value,
    priority: document.getElementById("task-priority").value,
    status: document.getElementById("task-status").value,
    due_date: document.getElementById("task-due-date").value || null,
  };
  try {
    if (id) {
      await apiRequest(`/tasks/${id}`, { method: "PUT", body: JSON.stringify(payload) });
    } else {
      await apiRequest("/tasks", { method: "POST", body: JSON.stringify(payload) });
    }
    closeModal();
    loadTasks();
  } catch (err) {
    alert(err.message);
  }
});

deleteBtn.addEventListener("click", async () => {
  const id = document.getElementById("task-id").value;
  if (!confirm("Delete this task?")) return;
  try {
    await apiRequest(`/tasks/${id}`, { method: "DELETE" });
    closeModal();
    loadTasks();
  } catch (err) {
    alert(err.message);
  }
});

// ---------- Init ----------
if (state.token && state.user) {
  showDashboard();
} else {
  showAuth();
}
