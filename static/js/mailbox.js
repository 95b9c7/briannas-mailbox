/**
 * Mailbox interactions — flag, door animation, letter reveal, memory book.
 */

(() => {
  const mailbox = document.getElementById("mailbox");
  const mailboxFlag = document.getElementById("mailbox-flag");
  const newMailBanner = document.getElementById("new-mail-banner");
  const letterModal = document.getElementById("letter-modal");
  const memoryModal = document.getElementById("memory-modal");
  const musicToggle = document.getElementById("music-toggle");

  let currentLetter = null;
  let isOpening = false;

  const CATEGORY_LABELS = {
    rare: "✨ Rare Letter",
    anniversary: "💍 Anniversary",
    birthday: "🎂 Birthday",
    special_surprise: "🎁 Surprise Coupon",
  };

  async function refreshMailboxStatus() {
    try {
      const status = await API.getMailboxStatus();
      if (status.flag_up) {
        mailboxFlag.classList.add("up");
        newMailBanner.classList.remove("hidden");
      } else {
        mailboxFlag.classList.remove("up");
        newMailBanner.classList.add("hidden");
      }
    } catch (err) {
      console.warn("Could not load mailbox status:", err);
    }
  }

  function formatDate(dateStr) {
    const date = new Date(dateStr + "T00:00:00");
    return date.toLocaleDateString("en-US", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  }

  function showLetter(letter) {
    currentLetter = letter;

    const badge = document.getElementById("letter-category-badge");
    if (letter.category !== "normal" || letter.is_rare) {
      badge.classList.remove("hidden", "rare", "anniversary", "birthday", "special_surprise");
      const cat = letter.is_rare && letter.category === "normal" ? "rare" : letter.category;
      badge.textContent = CATEGORY_LABELS[cat] || "✨ Special";
      badge.classList.add(cat);
    } else {
      badge.classList.add("hidden");
    }

    document.getElementById("letter-title").textContent = letter.title;
    document.getElementById("letter-date").textContent = formatDate(letter.date_written);
    document.getElementById("letter-content").textContent = letter.content;

    const favBtn = document.getElementById("favorite-btn");
    favBtn.classList.toggle("active", letter.is_favorite);
    favBtn.querySelector(".heart").textContent = letter.is_favorite ? "♥" : "♡";

    letterModal.classList.remove("hidden");
    SoundEngine.playLetterSlide();
  }

  function closeLetter() {
    letterModal.classList.add("hidden");
    mailbox.classList.remove("open");
    currentLetter = null;
    refreshMailboxStatus();
  }

  async function openMailbox() {
    if (isOpening) return;
    isOpening = true;

    mailbox.classList.add("shake");
    SoundEngine.playMailboxOpen();

    setTimeout(() => mailbox.classList.remove("shake"), 400);
    mailbox.classList.add("open");

    try {
      const letter = await API.openMailbox();
      setTimeout(() => showLetter(letter), 600);
    } catch (err) {
      mailbox.classList.remove("open");
      alert(err.message);
    } finally {
      isOpening = false;
    }
  }

  async function toggleFavorite() {
    if (!currentLetter) return;
    try {
      const result = await API.toggleFavorite(currentLetter.id);
      currentLetter.is_favorite = result.is_favorite;
      const favBtn = document.getElementById("favorite-btn");
      favBtn.classList.toggle("active", result.is_favorite);
      favBtn.querySelector(".heart").textContent = result.is_favorite ? "♥" : "♡";
      SoundEngine.playFavorite();
    } catch (err) {
      console.error("Favorite toggle failed:", err);
    }
  }

  async function openMemoryBook() {
    SoundEngine.playClick();
    const list = document.getElementById("memory-list");
    list.innerHTML = '<p class="memory-empty">Loading...</p>';
    memoryModal.classList.remove("hidden");

    try {
      const entries = await API.getMemoryBook();
      if (entries.length === 0) {
        list.innerHTML = '<p class="memory-empty">No letters discovered yet.<br>Open the mailbox to start your collection!</p>';
        return;
      }

      list.innerHTML = "";
      entries.forEach((entry) => {
        const item = document.createElement("div");
        item.className = "memory-item";
        const fav = entry.is_favorite ? '<span class="fav-icon"> ♥</span>' : "";
        item.innerHTML = `
          <h3>${entry.letter.title}${fav}</h3>
          <span class="meta">${formatDate(entry.letter.date_written)} · ${entry.letter.category}</span>
        `;
        item.addEventListener("click", () => {
          memoryModal.classList.add("hidden");
          showLetter(entry.letter);
        });
        list.appendChild(item);
      });
    } catch (err) {
      list.innerHTML = `<p class="memory-empty">${err.message}</p>`;
    }
  }

  // Event listeners
  mailbox.addEventListener("click", openMailbox);
  document.getElementById("close-letter").addEventListener("click", closeLetter);
  document.getElementById("favorite-btn").addEventListener("click", toggleFavorite);
  document.getElementById("memory-book-btn").addEventListener("click", openMemoryBook);
  document.getElementById("close-memory").addEventListener("click", () => {
    memoryModal.classList.add("hidden");
  });

  letterModal.querySelector(".modal-backdrop").addEventListener("click", closeLetter);
  memoryModal.querySelector(".modal-backdrop").addEventListener("click", () => {
    memoryModal.classList.add("hidden");
  });

  musicToggle.addEventListener("click", () => {
    const playing = SoundEngine.toggleMusic();
    musicToggle.classList.toggle("playing", playing);
    musicToggle.textContent = playing ? "🔇" : "🎵";
    SoundEngine.playClick();
  });

  refreshMailboxStatus();
})();
