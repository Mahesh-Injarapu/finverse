"use strict";

document.addEventListener("DOMContentLoaded", () => {
  const landingPage = document.querySelector(".finverse-landing");
  const visual = document.querySelector(".landing-visual");

  if (!landingPage || !visual) {
    return;
  }

  setupVisualScene(visual);
  setupMouseTilt(visual);
  setupParticles(visual);
  setupFeatureCardTilt();
  setupRevealAnimations();
});


function setupVisualScene(visual) {
  const existingScene = visual.querySelector(".home-3d-scene");

  if (existingScene) {
    return;
  }

  const scene = document.createElement("div");
  scene.className = "home-3d-scene";

  const movableElements = Array.from(
    visual.children
  ).filter((element) => {
    return !element.classList.contains(
      "home-3d-particles"
    );
  });

  movableElements.forEach((element) => {
    scene.appendChild(element);
  });

  visual.appendChild(scene);
}


function setupMouseTilt(visual) {
  const scene = visual.querySelector(".home-3d-scene");

  if (!scene) {
    return;
  }

  const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;

  if (reducedMotion || window.innerWidth <= 680) {
    return;
  }

  visual.addEventListener("mousemove", (event) => {
    const bounds = visual.getBoundingClientRect();

    const pointerX =
      (event.clientX - bounds.left) / bounds.width;

    const pointerY =
      (event.clientY - bounds.top) / bounds.height;

    const rotateY = (pointerX - 0.5) * 12;
    const rotateX = (0.5 - pointerY) * 10;

    scene.style.transform = `
      rotateX(${rotateX}deg)
      rotateY(${rotateY}deg)
    `;
  });

  visual.addEventListener("mouseleave", () => {
    scene.style.transform =
      "rotateX(0deg) rotateY(0deg)";
  });
}


function setupParticles(visual) {
  if (visual.querySelector(".home-3d-particles")) {
    return;
  }

  const particleContainer =
    document.createElement("div");

  particleContainer.className =
    "home-3d-particles";

  const particleCount = 18;

  for (
    let index = 0;
    index < particleCount;
    index += 1
  ) {
    const particle = document.createElement("span");

    particle.className = "home-3d-particle";

    particle.style.left =
      `${Math.random() * 95}%`;

    particle.style.top =
      `${Math.random() * 90}%`;

    particle.style.animationDelay =
      `${Math.random() * 5}s`;

    particle.style.animationDuration =
      `${5 + Math.random() * 5}s`;

    particleContainer.appendChild(particle);
  }

  visual.appendChild(particleContainer);
}


function setupFeatureCardTilt() {
  const cards = document.querySelectorAll(
    ".landing-feature-card"
  );

  const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;

  if (reducedMotion || window.innerWidth <= 680) {
    return;
  }

  cards.forEach((card) => {
    card.addEventListener("mousemove", (event) => {
      const bounds = card.getBoundingClientRect();

      const pointerX =
        (event.clientX - bounds.left) / bounds.width;

      const pointerY =
        (event.clientY - bounds.top) / bounds.height;

      const rotateY = (pointerX - 0.5) * 8;
      const rotateX = (0.5 - pointerY) * 8;

      card.style.setProperty(
        "--card-light-x",
        `${pointerX * 100}%`
      );

      card.style.setProperty(
        "--card-light-y",
        `${pointerY * 100}%`
      );

      card.style.transform = `
        translateY(-10px)
        rotateX(${rotateX}deg)
        rotateY(${rotateY}deg)
      `;
    });

    card.addEventListener("mouseleave", () => {
      card.style.transform = "";
    });
  });
}


function setupRevealAnimations() {
  const revealElements = document.querySelectorAll(
    [
      ".landing-section-heading",
      ".landing-feature-card",
      ".intelligence-shell",
      ".landing-cta"
    ].join(",")
  );

  revealElements.forEach((element) => {
    element.classList.add("home-3d-reveal");
  });

  if (!("IntersectionObserver" in window)) {
    revealElements.forEach((element) => {
      element.classList.add("home-3d-visible");
    });

    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) {
          return;
        }

        entry.target.classList.add(
          "home-3d-visible"
        );

        observer.unobserve(entry.target);
      });
    },
    {
      threshold: 0.15
    }
  );

  revealElements.forEach((element) => {
    observer.observe(element);
  });
}