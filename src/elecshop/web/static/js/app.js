/* Progressive enhancement only — every page works without JavaScript.
   Loaded with `defer`; no inline scripts (keeps the CSP strict). */
(() => {
  "use strict";

  /* Current year in the footer */
  document.querySelectorAll("[data-year]").forEach((el) => {
    el.textContent = String(new Date().getFullYear());
  });

  /* Mobile navigation toggle */
  const toggle = document.querySelector("[data-nav-toggle]");
  const links = document.getElementById("primary-nav");
  if (toggle && links) {
    toggle.addEventListener("click", () => {
      const open = links.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
  }

  /* Dismissible + auto-expiring flash messages */
  document.querySelectorAll("[data-flash]").forEach((flash) => {
    const close = flash.querySelector("[data-flash-close]");
    const dismiss = () => {
      flash.style.transition = "opacity .2s, transform .2s";
      flash.style.opacity = "0";
      flash.style.transform = "translateY(-6px)";
      setTimeout(() => flash.remove(), 200);
    };
    if (close) close.addEventListener("click", dismiss);
    setTimeout(dismiss, 6000);
  });

  /* Role tabs (login / register): switch the hidden role input and toggle
     role-specific fields without a round-trip. */
  const tabs = document.querySelectorAll("[data-role-tab]");
  if (tabs.length) {
    const roleInput = document.querySelector("[data-role-input]");
    const roleLabels = document.querySelectorAll("[data-role-label]");
    const userOnly = document.querySelector("[data-user-only]");
    const empOnly = document.querySelector("[data-employee-only]");

    const setRole = (role) => {
      if (roleInput) roleInput.value = role;
      tabs.forEach((t) =>
        t.setAttribute("aria-selected", String(t.dataset.roleTab === role))
      );
      roleLabels.forEach((l) => (l.textContent = role === "employee" ? "Employee" : "User"));
      const isEmp = role === "employee";
      if (userOnly) userOnly.hidden = isEmp;
      if (empOnly) empOnly.hidden = !isEmp;
      // City/phone are only required for users.
      userOnly?.querySelectorAll("input").forEach((i) => (i.required = !isEmp));
    };

    tabs.forEach((tab) =>
      tab.addEventListener("click", () => setRole(tab.dataset.roleTab))
    );
    setRole(roleInput?.value || "user");
  }

  /* Confirmation prompts for destructive actions */
  document.querySelectorAll("[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (!window.confirm(form.dataset.confirm)) e.preventDefault();
    });
  });

  /* Loading state: show a spinner on the submit button while the request runs */
  document.querySelectorAll("[data-loading-form]").forEach((form) => {
    form.addEventListener("submit", () => {
      const btn = form.querySelector('button[type="submit"], button:not([type])');
      if (btn && form.checkValidity()) btn.classList.add("is-loading");
    });
  });
})();
