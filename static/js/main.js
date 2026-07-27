/* ==========================================================================
   FINVERSE 3D - MAIN JS ENGINE
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initThemeToggle();
  initMobileNav();
  initFlashDismiss();
  initModalConfirmations();
  initCardTilt();
});

/* Theme Toggle Engine */
function initThemeToggle() {
  const toggleBtn = document.getElementById('theme-toggle-btn');
  const savedTheme = localStorage.getItem('finverse_theme') || 'dark';

  document.documentElement.setAttribute('data-theme', savedTheme);
  updateThemeBtnText(toggleBtn, savedTheme);

  if (toggleBtn) {
    toggleBtn.addEventListener('click', () => {
      const current = document.documentElement.getAttribute('data-theme');
      const next = current === 'light' ? 'dark' : 'light';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('finverse_theme', next);
      updateThemeBtnText(toggleBtn, next);
    });
  }
}

function updateThemeBtnText(btn, theme) {
  if (!btn) return;
  btn.innerHTML = theme === 'light' ? '🌙 Dark Mode' : '☀️ Light Mode';
}

/* Mobile Sidebar Toggle */
function initMobileNav() {
  const navToggle = document.getElementById('mobile-nav-toggle');
  const sidebar = document.querySelector('.sidebar');

  if (navToggle && sidebar) {
    navToggle.addEventListener('click', () => {
      sidebar.classList.toggle('active');
    });

    document.addEventListener('click', (e) => {
      if (!sidebar.contains(e.target) && !navToggle.contains(e.target)) {
        sidebar.classList.remove('active');
      }
    });
  }
}

/* Flash Alert Dismissal */
function initFlashDismiss() {
  const closeBtns = document.querySelectorAll('.alert-close');
  closeBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      const alert = e.target.closest('.alert');
      if (alert) {
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 300);
      }
    });
  });

  // Auto dismiss after 6 seconds
  setTimeout(() => {
    document.querySelectorAll('.alert').forEach(alert => {
      alert.style.opacity = '0';
      setTimeout(() => alert.remove(), 300);
    });
  }, 6000);
}

/* Modal Confirmation for Destructive Actions */
function initModalConfirmations() {
  const modalBackdrop = document.getElementById('confirm-modal');
  const modalTitle = document.getElementById('modal-title');
  const modalBody = document.getElementById('modal-body');
  const confirmBtn = document.getElementById('modal-confirm-btn');
  const cancelBtn = document.getElementById('modal-cancel-btn');

  let activeForm = null;

  document.querySelectorAll('[data-confirm]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      activeForm = btn.closest('form');
      const message = btn.getAttribute('data-confirm') || 'Are you sure you want to proceed?';
      const title = btn.getAttribute('data-title') || 'Confirm Action';

      if (modalTitle) modalTitle.textContent = title;
      if (modalBody) modalBody.textContent = message;
      if (modalBackdrop) modalBackdrop.classList.add('active');
    });
  });

  if (cancelBtn && modalBackdrop) {
    cancelBtn.addEventListener('click', () => {
      modalBackdrop.classList.remove('active');
      activeForm = null;
    });
  }

  if (confirmBtn && modalBackdrop) {
    confirmBtn.addEventListener('click', () => {
      if (activeForm) {
        activeForm.submit();
      }
      modalBackdrop.classList.remove('active');
    });
  }
}

/* Generic 3D Mouse Card Tilt Effect */
function initCardTilt() {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const tiltCards = document.querySelectorAll('.tilt-card');
  tiltCards.forEach(card => {
    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      
      const centerX = rect.width / 2;
      const centerY = rect.height / 2;
      
      const rotateX = ((y - centerY) / centerY) * -6; // max 6 deg
      const rotateY = ((x - centerX) / centerX) * 6;
      
      card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateZ(5px)`;
    });

    card.addEventListener('mouseleave', () => {
      card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateZ(0px)';
    });
  });
}
