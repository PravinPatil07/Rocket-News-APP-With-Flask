// Mobile sidebar toggle
(function () {
  const sidebar = document.getElementById("sidebar");
  const btn = document.getElementById("menuBtn");
  if (!sidebar || !btn) return;

  const close = () => sidebar.classList.remove("open");

  btn.addEventListener("click", (e) => {
    e.stopPropagation();
    sidebar.classList.toggle("open");
  });
  document.addEventListener("click", (e) => {
    if (sidebar.classList.contains("open") && !sidebar.contains(e.target)) close();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") close();
  });
})();

// Hero carousel
(function () {
  const slider = document.getElementById("slider");
  if (!slider) return;

  const slides = slider.querySelectorAll(".slide");
  const dots = slider.querySelectorAll(".dot");
  const prev = slider.querySelector(".prev");
  const next = slider.querySelector(".next");
  const INTERVAL = 4000;
  const autoplay = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  let index = 0;
  let timer = null;
  let hovering = false;
  let touchStartX = null;

  function show(i) {
    index = (i + slides.length) % slides.length;
    slides.forEach((s, n) => s.classList.toggle("active", n === index));
    dots.forEach((d, n) => d.classList.toggle("active", n === index));
  }

  function restartTimer() {
    clearInterval(timer);
    if (autoplay && slides.length > 1) {
      timer = setInterval(() => {
        if (!hovering) show(index + 1);
      }, INTERVAL);
    }
  }

  // Hide controls when there is only one slide
  if (slides.length < 2) {
    [prev, next].forEach((b) => b && (b.style.display = "none"));
    dots.forEach((d) => (d.style.display = "none"));
    return;
  }

  prev.addEventListener("click", () => { show(index - 1); restartTimer(); });
  next.addEventListener("click", () => { show(index + 1); restartTimer(); });

  dots.forEach((d, n) => {
    d.addEventListener("click", () => { show(n); restartTimer(); });
  });

  // Pause while the mouse is over the slider
  slider.addEventListener("mouseenter", () => (hovering = true));
  slider.addEventListener("mouseleave", () => (hovering = false));

  // Keyboard arrows when the slider is focused
  slider.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") { show(index - 1); restartTimer(); }
    if (e.key === "ArrowRight") { show(index + 1); restartTimer(); }
  });

  // Swipe on touch screens
  slider.addEventListener("touchstart", (e) => {
    touchStartX = e.touches[0].clientX;
  }, { passive: true });
  slider.addEventListener("touchend", (e) => {
    if (touchStartX === null) return;
    const dx = e.changedTouches[0].clientX - touchStartX;
    touchStartX = null;
    if (Math.abs(dx) > 40) {
      show(index + (dx < 0 ? 1 : -1));
      restartTimer();
    }
  });

  restartTimer();
})();