(() => {
  // Alternância de tema claro/escuro
  const themeToggle = document.querySelector("[data-theme-toggle]");
  const updateThemeButton = (theme) => {
    if (!themeToggle) return;
    const isDark = theme === "dark";
    themeToggle.setAttribute("aria-pressed", String(isDark));
    themeToggle.setAttribute(
      "aria-label",
      isDark ? "Mudar para modo claro" : "Mudar para modo escuro"
    );
  };

  updateThemeButton(document.documentElement.dataset.theme || "light");

  themeToggle?.addEventListener("click", () => {
    const current = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
    const next = current === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("potilink-theme", next);
    updateThemeButton(next);
  });

  // Botão Copiar
  document.querySelectorAll("[data-copy-url]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const url = btn.getAttribute("data-copy-url");
      try {
        await navigator.clipboard.writeText(url);
      } catch {
        const temp = document.createElement("textarea");
        temp.value = url;
        document.body.appendChild(temp);
        temp.select();
        document.execCommand("copy");
        temp.remove();
      }
      const label = btn.querySelector(".copy-label");
      const iconCopy = btn.querySelector(".icon-copy");
      const iconCheck = btn.querySelector(".icon-check");

      btn.classList.add("is-copied");
      if (label) label.textContent = "Copiado";
      if (iconCopy) iconCopy.hidden = true;
      if (iconCheck) iconCheck.hidden = false;

      clearTimeout(btn._copyTimer);
      btn._copyTimer = setTimeout(() => {
        btn.classList.remove("is-copied");
        if (label) label.textContent = "Copiar";
        if (iconCopy) iconCopy.hidden = false;
        if (iconCheck) iconCheck.hidden = true;
      }, 2000);
    });
  });

  // Accordion FAQ (um aberto por vez)
  const faqItems = document.querySelectorAll(".faq-item");
  faqItems.forEach((item) => {
    const trigger = item.querySelector(".faq-trigger");
    if (!trigger) return;
    trigger.addEventListener("click", () => {
      const isOpen = item.classList.contains("is-open");
      faqItems.forEach((other) => {
        other.classList.remove("is-open");
        other.querySelector(".faq-trigger")?.setAttribute("aria-expanded", "false");
      });
      if (!isOpen) {
        item.classList.add("is-open");
        trigger.setAttribute("aria-expanded", "true");
      }
    });
  });

  // Modal QR Code
  const qrModal = document.getElementById("qr-modal");
  const qrImg = document.getElementById("qr-modal-img");
  const qrLabel = document.getElementById("qr-modal-label");
  const qrDownload = document.getElementById("qr-modal-download");

  if (qrModal && qrImg && qrLabel && qrDownload) {
    document.querySelectorAll("[data-qr-src]").forEach((btn) => {
      btn.addEventListener("click", () => {
        qrImg.src = btn.getAttribute("data-qr-src");
        qrLabel.textContent = btn.getAttribute("data-qr-label");
        qrDownload.href = btn.getAttribute("data-qr-download");
        qrModal.showModal();
      });
    });

    document.querySelector("[data-qr-close]")?.addEventListener("click", () => {
      qrModal.close();
    });

    qrModal.addEventListener("click", (event) => {
      if (event.target === qrModal) {
        qrModal.close();
      }
    });
  }

  // Confirmação antes de excluir link
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const message = form.getAttribute("data-confirm");
      if (message && !window.confirm(message)) {
        event.preventDefault();
      }
    });
  });

  // Focar no input ao clicar nos CTAs
  document.querySelectorAll("[data-focus-input]").forEach((link) => {
    link.addEventListener("click", () => {
      setTimeout(() => {
        document.getElementById("link")?.focus();
      }, 250);
    });
  });
})();
