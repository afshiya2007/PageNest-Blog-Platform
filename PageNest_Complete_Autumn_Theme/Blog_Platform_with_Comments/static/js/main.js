const menuToggle = document.getElementById('menuToggle');
const mainNav = document.getElementById('mainNav');
if (menuToggle && mainNav) menuToggle.addEventListener('click', () => mainNav.classList.toggle('open'));

// Close temporary alert messages after a few seconds.
document.querySelectorAll('.flash').forEach((message) => {
  window.setTimeout(() => message.classList.add('fade-out'), 4500);
});
