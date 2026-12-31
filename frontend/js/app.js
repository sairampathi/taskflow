const loginForm = document.getElementById("login-form");

if (loginForm) {
    loginForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        try {
            const response = await fetch("/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            });

            const data = await response.json();

            const message = document.getElementById("login-message");

            if (response.ok) {
                sessionStorage.setItem("token", data.token);
                message.textContent = "Login successful!";
                message.style.color = "green";

                window.location.href = "/index.html";
            } else {
                message.textContent = data.error || "Invalid email or password";
                message.style.color = "red";
            }

        } catch (error) {
            console.error("Login failed:", error);
        }
    });
}

const registerForm = document.getElementById("register-form");

if (registerForm) {
    registerForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const name = document.getElementById("name").value.trim();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        try {
            const response = await fetch("/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name: name,
                    email: email,
                    password: password
                })
            });

            const data = await response.json();

            const message = document.getElementById("register-message");

            if (response.ok) {
                message.textContent = data.message;
                message.style.color = "green";
            } else {
                message.textContent = data.error || "Registration failed";
                message.style.color = "red";
            }

        } catch (error) {
            console.error("Registration failed:", error);
        }
    });
}

const taskList = document.getElementById("task-list");

async function loadTasks() {
    if (!taskList) return;

    const token = sessionStorage.getItem("token");
    if (!token) return;

    try {
        const response = await fetch("/tasks", {
            method: "GET",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        const data = await response.json();

        if (response.status === 401) {
            sessionStorage.removeItem("token");
            window.location.href = "login.html";
            return;
        }

        taskList.innerHTML = "";

        const totalCount = data.length;

        const completedCount = data.filter(function(task) {
            return Boolean(task.completed);
        }).length;

        const pendingCount = totalCount - completedCount;

        document.getElementById("total-tasks").textContent = totalCount;
        document.getElementById("completed-tasks").textContent = completedCount;
        document.getElementById("pending-tasks").textContent = pendingCount;

        data.forEach(function(task) {
            const taskItem = document.createElement("div");
            taskItem.className = "task-item";

            const title = document.createElement("span");
            title.textContent = task.title;

            const status = document.createElement("span");
            status.className = task.completed
                ? "task-status completed"
                : "task-status";
            status.textContent = task.completed ? "Completed" : "Pending";

            taskItem.appendChild(title);
            taskItem.appendChild(status);

            const actions = document.createElement("div");
            actions.className = "task-actions";

            const editButton = document.createElement("button");
            editButton.textContent = "Edit";
            editButton.className = "edit-btn";
            editButton.type = "button";

            let editInput = null;

            editButton.addEventListener("click", async function() {

                if (!editInput) {
                    editInput = document.createElement("input");
                    editInput.type = "text";
                    editInput.value = task.title;

                    taskItem.insertBefore(editInput, title);
                    editButton.textContent = "Save";

                } else {
                    const updatedTitle = editInput.value.trim();

                    if (!updatedTitle) {
                        console.log("Task title cannot be empty.");
                        return;
                    }

                    const token = sessionStorage.getItem("token");

                    try {
                        const response = await fetch(
                            `/tasks/${task.id}`,
                            {
                                method: "PUT",
                                headers: {
                                    "Content-Type": "application/json",
                                    "Authorization": `Bearer ${token}`
                                },
                                body: JSON.stringify({
                                    task: updatedTitle
                                })
                            }
                        );

                        const data = await response.json();

                        if (response.ok) {
                            task.title = updatedTitle;
                            title.textContent = updatedTitle;

                            editInput.remove();
                            editInput = null;
                            editButton.textContent = "Edit";

                            console.log("Task updated successfully:", data);
                        } else {
                            console.log("Update failed:", data);
                        }

                    } catch (error) {
                        console.error("Update request failed:", error);
                    }
                }
            });

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";
            deleteButton.className = "delete-btn";
            deleteButton.type = "button";

            deleteButton.addEventListener("click", async function() {
                const token = sessionStorage.getItem("token");

                try {
                    const response = await fetch(
                        `/tasks/${task.id}`,
                        {
                            method: "DELETE",
                            headers: {
                                "Authorization": `Bearer ${token}`
                            }
                        }
                    );

                    const data = await response.json();

                    if (response.ok) {
                        console.log("Task deleted successfully:", data);
                        await loadTasks();
                    } else {
                        console.log("Delete failed:", data);
                    }

                } catch (error) {
                    console.error("Delete request failed:", error);
                }
            });

            actions.appendChild(editButton);
            actions.appendChild(deleteButton);

            taskItem.appendChild(actions);

            taskList.appendChild(taskItem);
        });

    } catch (error) {
        console.error("Failed to load tasks:", error);
    }
}

if (taskList) {
    const token = sessionStorage.getItem("token");

    if (!token) {
        window.location.href = "login.html";
    } else {
        loadTasks();
    }
}

const addTaskForm = document.getElementById("add-task-form");

if (addTaskForm) {
    addTaskForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const title = document.getElementById("task-title").value.trim();

        const token = sessionStorage.getItem("token");

        try {
            const response = await fetch("/tasks", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({
                    task: title
                })
            });

            const data = await response.json();

            if (response.ok) {
                console.log("Add task response:", data);
                await loadTasks();
            } else {
                console.log("Add task response:", data);
            }

        } catch (error) {
            console.error("Add task failed:", error);
        }
    });
}

const logoutLink = document.getElementById("logout-link");

if (logoutLink) {
    logoutLink.addEventListener("click", function(event) {
        event.preventDefault();

        sessionStorage.removeItem("token");

        window.location.href = "/login.html";
    });
}
