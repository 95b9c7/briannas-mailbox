/**
 * Admin panel — login, dashboard, letter CRUD for Aaric.
 */

(() => {
  const loginSection = document.getElementById("login-section");
  const adminSection = document.getElementById("admin-section");
  const loginForm = document.getElementById("login-form");
  const loginError = document.getElementById("login-error");
  const letterForm = document.getElementById("letter-form");
  const formTitle = document.getElementById("form-title");
  const formMessage = document.getElementById("form-message");
  const cancelEditBtn = document.getElementById("cancel-edit-btn");

  let editingId = null;

  const CATEGORY_LABELS = {
    normal: "Normal",
    rare: "Rare",
    anniversary: "Anniversary",
    birthday: "Birthday",
    special_surprise: "Special Surprise",
  };

  function showLogin() {
    loginSection.classList.remove("hidden");
    adminSection.classList.add("hidden");
  }

  function showAdmin() {
    loginSection.classList.add("hidden");
    adminSection.classList.remove("hidden");
    loadDashboard();
    loadLetters();
    loadCategories();
  }

  async function checkAuth() {
    try {
      await API.adminMe();
      showAdmin();
    } catch {
      showLogin();
    }
  }

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    loginError.classList.add("hidden");
    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    try {
      await API.adminLogin(username, password);
      showAdmin();
    } catch (err) {
      loginError.textContent = err.message;
      loginError.classList.remove("hidden");
    }
  });

  document.getElementById("logout-btn").addEventListener("click", async () => {
    await API.adminLogout();
    showLogin();
  });

  async function loadDashboard() {
    try {
      const stats = await API.adminDashboard();
      document.getElementById("stat-total").textContent = stats.total_letters;
      document.getElementById("stat-unread").textContent = stats.unread_count;
      const lastEl = document.getElementById("stat-last");
      if (stats.last_letter_added) {
        const date = new Date(stats.last_letter_added).toLocaleString();
        lastEl.textContent = `${stats.last_letter_title} (${date})`;
      } else {
        lastEl.textContent = "—";
      }
    } catch (err) {
      console.error("Dashboard load failed:", err);
    }
  }

  async function loadCategories() {
    try {
      const categories = await API.getCategories();
      const select = document.getElementById("letter-category-input");
      select.innerHTML = categories
        .map((c) => `<option value="${c.value}">${c.label}</option>`)
        .join("");
    } catch (err) {
      console.error("Categories load failed:", err);
    }
  }

  async function loadLetters() {
    const container = document.getElementById("letters-list");
    try {
      const letters = await API.getLetters();
      if (letters.length === 0) {
        container.innerHTML = '<p style="font-size:0.4rem;color:#888;">No letters yet. Write your first one above!</p>';
        return;
      }

      container.innerHTML = letters
        .map(
          (l) => `
        <div class="letter-row" data-id="${l.id}">
          <div class="letter-row-info">
            <h3>${l.title}
              ${l.category !== "normal" ? `<span class="badge ${l.category}">${CATEGORY_LABELS[l.category]}</span>` : ""}
              ${l.is_rare ? '<span class="badge rare">Rare</span>' : ""}
            </h3>
            <span class="meta">${l.date_written} · ${l.content.substring(0, 60)}${l.content.length > 60 ? "..." : ""}</span>
          </div>
          <div class="letter-row-actions">
            <button class="edit-btn" data-id="${l.id}">Edit</button>
            <button class="delete-btn" data-id="${l.id}">Delete</button>
          </div>
        </div>
      `
        )
        .join("");

      container.querySelectorAll(".edit-btn").forEach((btn) => {
        btn.addEventListener("click", () => startEdit(parseInt(btn.dataset.id, 10)));
      });

      container.querySelectorAll(".delete-btn").forEach((btn) => {
        btn.addEventListener("click", () => deleteLetter(parseInt(btn.dataset.id, 10)));
      });
    } catch (err) {
      container.innerHTML = `<p style="font-size:0.4rem;color:red;">${err.message}</p>`;
    }
  }

  function resetForm() {
    editingId = null;
    letterForm.reset();
    document.getElementById("letter-id").value = "";
    formTitle.textContent = "Add New Letter";
    cancelEditBtn.classList.add("hidden");
    document.getElementById("letter-date-input").value = new Date().toISOString().split("T")[0];
    formMessage.classList.add("hidden");
  }

  async function startEdit(id) {
    try {
      const letters = await API.getLetters();
      const letter = letters.find((l) => l.id === id);
      if (!letter) return;

      editingId = id;
      document.getElementById("letter-id").value = id;
      document.getElementById("letter-title-input").value = letter.title;
      document.getElementById("letter-date-input").value = letter.date_written;
      document.getElementById("letter-category-input").value = letter.category;
      document.getElementById("letter-rare-input").checked = letter.is_rare;
      document.getElementById("letter-content-input").value = letter.content;
      formTitle.textContent = "Edit Letter";
      cancelEditBtn.classList.remove("hidden");
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      console.error("Edit load failed:", err);
    }
  }

  async function deleteLetter(id) {
    if (!confirm("Delete this letter forever?")) return;
    try {
      await API.deleteLetter(id);
      loadLetters();
      loadDashboard();
      if (editingId === id) resetForm();
      showFormMessage("Letter deleted.", false);
    } catch (err) {
      showFormMessage(err.message, true);
    }
  }

  function showFormMessage(msg, isError) {
    formMessage.textContent = msg;
    formMessage.classList.toggle("error", isError);
    formMessage.classList.remove("hidden");
    setTimeout(() => formMessage.classList.add("hidden"), 3000);
  }

  letterForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = {
      title: document.getElementById("letter-title-input").value,
      content: document.getElementById("letter-content-input").value,
      date_written: document.getElementById("letter-date-input").value,
      category: document.getElementById("letter-category-input").value,
      is_rare: document.getElementById("letter-rare-input").checked,
    };

    try {
      if (editingId) {
        await API.updateLetter(editingId, data);
        showFormMessage("Letter updated! 💌", false);
      } else {
        await API.createLetter(data);
        showFormMessage("New letter added! The flag is up for Brianna. 💌", false);
      }
      resetForm();
      loadLetters();
      loadDashboard();
    } catch (err) {
      showFormMessage(err.message, true);
    }
  });

  cancelEditBtn.addEventListener("click", resetForm);

  resetForm();
  checkAuth();
})();
