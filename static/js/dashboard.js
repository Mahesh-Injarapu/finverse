/* ==========================================================================
   FINVERSE 3D - DASHBOARD COMPONENT INTERACTION
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initHealthRingAnimation();
  updateCurrentDateDisplay();
});

function initHealthRingAnimation() {
  const ringVal = document.querySelector('.health-ring-val');
  if (!ringVal) return;

  const scoreAttr = ringVal.getAttribute('data-score');
  const score = scoreAttr ? parseFloat(scoreAttr) : 0;
  
  // Circumference of r=45 circle is ~283
  const maxDash = 283;
  const offset = maxDash - (maxDash * (score / 100));

  setTimeout(() => {
    ringVal.style.strokeDashoffset = offset;
  }, 200);
}

function updateCurrentDateDisplay() {
  const dateElem = document.getElementById('current-date-display');
  if (!dateElem) return;

  const now = new Date();
  const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
  dateElem.textContent = now.toLocaleDateString('en-IN', options);
}
