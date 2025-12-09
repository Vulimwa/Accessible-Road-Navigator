// Accessibility features and high contrast mode
const CONTRAST_CLASS = "arn-accessibility-mode";

// Get auth token helper for API calls
function getAuthToken() {
  return localStorage.getItem("auth_token");
}

// ARN namespace extension with auth
if (window.ARN) {
  window.ARN.API.getAuthToken = getAuthToken;
}

// High contrast toggle
function setupContrastToggle() {
  const btn = document.getElementById("contrastBtn");
  if (!btn) return;

  const savedMode = localStorage.getItem("highContrast") === "true";
  if (savedMode) {
    applyHighContrast();
  }

  btn.addEventListener("click", () => {
    const isEnabled = document.documentElement.classList.toggle(CONTRAST_CLASS);
    localStorage.setItem("highContrast", isEnabled);

    if (isEnabled) {
      ARN.Audio?.synthesizeText?.("High contrast mode enabled");
    } else {
      ARN.Audio?.synthesizeText?.("High contrast mode disabled");
    }
  });
}

function applyHighContrast() {
  document.documentElement.classList.add(CONTRAST_CLASS);
}

// Auto-detect if user prefers high contrast
if (window.matchMedia("(prefers-contrast: more)").matches) {
  applyHighContrast();
}

// Screen reader announcements
const announcer = (() => {
  const el = document.createElement("div");
  el.setAttribute("role", "status");
  el.setAttribute("aria-live", "polite");
  el.setAttribute("aria-atomic", "true");
  el.style.position = "absolute";
  el.style.left = "-10000px";
  el.style.width = "1px";
  el.style.height = "1px";
  el.style.overflow = "hidden";
  document.body.appendChild(el);

  return {
    announce: (message) => {
      el.textContent = message;
    },
  };
})();

// ARIA landmarks auto-detection
function ensureAccessibilityLandmarks() {
  if (!document.querySelector("main")) {
    const main = document.createElement("main");
    const content =
      document.querySelector("body > div:not(.contrast-toggle)") ||
      document.body;
    if (content !== document.body) {
      main.appendChild(content);
      document.body.insertBefore(main, document.body.firstChild);
    }
  }

  if (!document.querySelector("footer")) {
    const footer = document.createElement("footer");
    footer.setAttribute("role", "contentinfo");
    document.body.appendChild(footer);
  }
}

// Skip to main content link
function addSkipLink() {
  const skip = document.createElement("a");
  skip.href = "#main";
  skip.textContent = "Skip to main content";
  skip.style.position = "absolute";
  skip.style.top = "-40px";
  skip.style.left = "0";
  skip.style.backgroundColor = "#C1121F";
  skip.style.color = "white";
  skip.style.padding = "8px";
  skip.style.zIndex = "100";
  skip.onkeydown = (e) => {
    if (e.key === "Enter") skip.click();
  };
  skip.addEventListener("focus", () => {
    skip.style.top = "0";
  });
  skip.addEventListener("blur", () => {
    skip.style.top = "-40px";
  });
  document.body.insertBefore(skip, document.body.firstChild);
}

// Keyboard navigation enhancements
function setupKeyboardNavigation() {
  document.addEventListener("keydown", (e) => {
    // Alt + H for help
    if (e.altKey && e.key === "h") {
      e.preventDefault();
      showKeyboardHelp();
    }
    // Alt + L for language toggle
    if (e.altKey && e.key === "l") {
      e.preventDefault();
      toggleLanguage();
    }
    // Alt + C for contrast toggle
    if (e.altKey && e.key === "c") {
      e.preventDefault();
      document.getElementById("contrastBtn")?.click();
    }
  });
}

function showKeyboardHelp() {
  const help = `
    Keyboard Shortcuts:
    Alt + H: Show this help
    Alt + L: Toggle language (English/Swahili)
    Alt + C: Toggle high contrast
    Tab: Navigate to next element
    Shift + Tab: Navigate to previous element
    Enter: Activate button
    Space: Toggle checkbox
    `;
  announcer.announce(help);
  alert(help);
}

function toggleLanguage() {
  const currentLang = ARN.i18n.lang;
  const newLang = currentLang === "en" ? "sw" : "en";
  ARN.i18n.setLanguage(newLang);
  location.reload();
}

// Focus management
function setupFocusManagement() {
  // Keep focus visible on all interactive elements
  document.addEventListener("focusout", (e) => {
    if (
      e.target.tagName === "BUTTON" ||
      e.target.classList.contains("form-control")
    ) {
      e.target.style.outline = "none";
    }
  });
}

// Color contrast checker
function ensureContrast() {
  const styles = document.querySelectorAll("style, [style]");
  // In production, use a library like axe-core to validate
}

// Auto alt-text from filename
function enhanceImageAlt() {
  document.querySelectorAll("img:not([alt])").forEach((img) => {
    const filename = img.src.split("/").pop().split(".")[0];
    img.alt = filename.replace(/[-_]/g, " ");
  });
}

// Language switching UI
function addLanguageSwitcher() {
  const switcher = document.createElement("div");
  switcher.style.position = "fixed";
  switcher.style.bottom = "20px";
  switcher.style.right = "20px";
  switcher.style.zIndex = "999";
  switcher.innerHTML = `
        <button id="langBtn" class="btn btn-sm" style="
            background-color: #C1121F;
            color: white;
            border: 2px solid #000;
            padding: 8px 12px;
            border-radius: 4px;
            cursor: pointer;
            font-weight: bold;
        ">
            🌍 Swahili
        </button>
    `;
  document.body.appendChild(switcher);

  document.getElementById("langBtn")?.addEventListener("click", toggleLanguage);
}

// Initialize all accessibility features
function initializeAccessibility() {
  ensureAccessibilityLandmarks();
  addSkipLink();
  setupKeyboardNavigation();
  setupFocusManagement();
  setupContrastToggle();
  enhanceImageAlt();
  addLanguageSwitcher();
  ensureContrast();

  // Auto-announce page title
  announcer.announce(`Page loaded: ${document.title}`);
}

// Run on DOM ready
document.addEventListener("DOMContentLoaded", initializeAccessibility);

// Polyfill for older browsers
if (!("vibrate" in navigator)) {
  navigator.vibrate = () => {};
}

// Export announcer for other scripts
window.announcer = announcer;
