/* ==========================================================================
   FINVERSE 3D - FORM VALIDATION & PASSWORD STRENGTH METER
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initRegistrationValidation();
  initAmountValidation();
});

function initRegistrationValidation() {
  const passwordInput = document.getElementById('register-password');
  const confirmInput = document.getElementById('register-confirm-password');
  const strengthBar = document.getElementById('password-strength-fill');
  const strengthText = document.getElementById('password-strength-text');
  const matchText = document.getElementById('password-match-text');

  if (passwordInput && strengthBar) {
    passwordInput.addEventListener('input', () => {
      const val = passwordInput.value;
      const score = calculatePasswordStrength(val);
      
      strengthBar.style.width = score.percentage + '%';
      strengthBar.style.backgroundColor = score.color;
      if (strengthText) strengthText.textContent = score.label;

      if (confirmInput && confirmInput.value) {
        checkMatch(passwordInput.value, confirmInput.value, matchText);
      }
    });
  }

  if (confirmInput && passwordInput) {
    confirmInput.addEventListener('input', () => {
      checkMatch(passwordInput.value, confirmInput.value, matchText);
    });
  }
}

function calculatePasswordStrength(password) {
  if (!password) return { percentage: 0, label: 'None', color: '#64748b' };

  let score = 0;
  if (password.length >= 8) score += 20;
  if (password.length >= 12) score += 10;
  if (/[A-Z]/.test(password)) score += 20;
  if (/[a-z]/.test(password)) score += 20;
  if (/[0-9]/.test(password)) score += 15;
  if (/[!@#$%^&*()_+\-=\[\]{};:\'",.<>/?\\|~`]/.test(password)) score += 15;

  let label = 'Weak';
  let color = '#ef4444';

  if (score >= 80) {
    label = 'Strong';
    color = '#10b981';
  } else if (score >= 50) {
    label = 'Medium';
    color = '#f59e0b';
  }

  return { percentage: Math.min(100, score), label, color };
}

function checkMatch(pass, confirm, textElem) {
  if (!textElem) return;
  if (pass === confirm) {
    textElem.textContent = '✓ Passwords match';
    textElem.style.color = '#10b981';
  } else {
    textElem.textContent = '✗ Passwords do not match';
    textElem.style.color = '#ef4444';
  }
}

function initAmountValidation() {
  const amountInputs = document.querySelectorAll('input[type="number"][name="amount"]');
  amountInputs.forEach(input => {
    input.addEventListener('change', () => {
      if (parseFloat(input.value) <= 0) {
        input.value = '';
        alert('Amount must be greater than zero.');
      }
    });
  });
}
