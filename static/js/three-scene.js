/* ==========================================================================
   FINVERSE 3D - THREE.JS LANDING SCENE ENGINE
   ========================================================================== */

(function () {
  const container = document.getElementById('three-canvas-container');
  if (!container) return;

  // WebGL Support Check
  function isWebGLAvailable() {
    try {
      const canvas = document.createElement('canvas');
      return !!(window.WebGLRenderingContext && (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')));
    } catch (e) {
      return false;
    }
  }

  if (!isWebGLAvailable() || typeof THREE === 'undefined') {
    container.innerHTML = '<div class="fallback-hero-3d">✨ <span>₹</span></div>';
    return;
  }

  // Scene Setup
  let scene, camera, renderer, animationFrameId;
  let centralSphere, orbitRings = [], coins = [], rupeeSprites = [];
  let mouseX = 0, mouseY = 0;
  let targetX = 0, targetY = 0;

  function init() {
    const width = container.clientWidth;
    const height = container.clientHeight;

    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    camera.position.z = 18;

    renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);

    // Lights
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
    scene.add(ambientLight);

    const dirLight1 = new THREE.DirectionalLight(0x8b5cf6, 2.5);
    dirLight1.position.set(10, 10, 10);
    scene.add(dirLight1);

    const dirLight2 = new THREE.DirectionalLight(0x22d3ee, 2.0);
    dirLight2.position.set(-10, -10, -10);
    scene.add(dirLight2);

    // 1. Central Glowing Sphere
    const sphereGeo = new THREE.SphereGeometry(3, 32, 32);
    const sphereMat = new THREE.MeshPhongMaterial({
      color: 0x8b5cf6,
      emissive: 0x22d3ee,
      emissiveIntensity: 0.2,
      shininess: 90,
      wireframe: true
    });
    centralSphere = new THREE.Mesh(sphereGeo, sphereMat);
    scene.add(centralSphere);

    // 2. Orbit Rings (3 rings)
    const ringRadii = [4.8, 6.2, 7.5];
    const ringColors = [0x8b5cf6, 0x3b82f6, 0x22d3ee];

    ringRadii.forEach((r, idx) => {
      const ringGeo = new THREE.TorusGeometry(r, 0.05, 16, 100);
      const ringMat = new THREE.MeshBasicMaterial({ color: ringColors[idx], wireframe: false });
      const ring = new THREE.Mesh(ringGeo, ringMat);
      ring.rotation.x = Math.PI / (2 + idx * 0.4);
      ring.rotation.y = idx * 0.5;
      scene.add(ring);
      orbitRings.push(ring);
    });

    // 3. Coin Cylinders (12 coins)
    const coinGeo = new THREE.CylinderGeometry(0.5, 0.5, 0.1, 24);
    const coinMat = new THREE.MeshPhongMaterial({ color: 0xf59e0b, shininess: 100 });

    for (let i = 0; i < 12; i++) {
      const coin = new THREE.Mesh(coinGeo, coinMat);
      const angle = (i / 12) * Math.PI * 2;
      const radius = 5.5 + (i % 3) * 0.8;
      coin.position.x = Math.cos(angle) * radius;
      coin.position.y = Math.sin(angle) * radius;
      coin.position.z = (Math.random() - 0.5) * 3;
      coin.rotation.x = Math.random() * Math.PI;
      coin.rotation.y = Math.random() * Math.PI;
      scene.add(coin);
      coins.push({ mesh: coin, angle, radius, speed: 0.005 + (i % 3) * 0.003 });
    }

    // 4. Rupee Sprites
    const rupeeTexture = createRupeeTexture();
    const rupeeMat = new THREE.SpriteMaterial({ map: rupeeTexture, transparent: true });

    for (let i = 0; i < 8; i++) {
      const sprite = new THREE.Sprite(rupeeMat);
      sprite.scale.set(1.2, 1.2, 1);
      const angle = (i / 8) * Math.PI * 2;
      sprite.position.x = Math.cos(angle) * 4.0;
      sprite.position.y = Math.sin(angle) * 4.0;
      sprite.position.z = (Math.random() - 0.5) * 2;
      scene.add(sprite);
      rupeeSprites.push({ sprite, angle, speed: 0.008 });
    }

    // Listeners
    window.addEventListener('resize', onWindowResize);
    document.addEventListener('mousemove', onMouseMove);
    document.addEventListener('visibilitychange', onVisibilityChange);

    animate();
  }

  function createRupeeTexture() {
    const canvas = document.createElement('canvas');
    canvas.width = 128;
    canvas.height = 128;
    const ctx = canvas.getContext('2d');

    ctx.fillStyle = '#22d3ee';
    ctx.font = 'Bold 80px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.shadowColor = '#8b5cf6';
    ctx.shadowBlur = 12;
    ctx.fillText('₹', 64, 64);

    return new THREE.CanvasTexture(canvas);
  }

  function onMouseMove(e) {
    mouseX = (e.clientX - window.innerWidth / 2) / 100;
    mouseY = (e.clientY - window.innerHeight / 2) / 100;
  }

  function onWindowResize() {
    if (!container || !renderer || !camera) return;
    const width = container.clientWidth;
    const height = container.clientHeight;
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height);
  }

  function onVisibilityChange() {
    if (document.hidden) {
      cancelAnimationFrame(animationFrameId);
    } else {
      animate();
    }
  }

  function animate() {
    animationFrameId = requestAnimationFrame(animate);

    // Smooth Mouse Parallax
    targetX += (mouseX - targetX) * 0.05;
    targetY += (mouseY - targetY) * 0.05;
    scene.rotation.y = targetX * 0.3;
    scene.rotation.x = targetY * 0.3;

    // Object Rotations
    if (centralSphere) {
      centralSphere.rotation.y += 0.004;
      centralSphere.rotation.x += 0.002;
    }

    orbitRings.forEach((ring, idx) => {
      ring.rotation.z += (idx + 1) * 0.003;
    });

    coins.forEach(c => {
      c.angle += c.speed;
      c.mesh.position.x = Math.cos(c.angle) * c.radius;
      c.mesh.position.y = Math.sin(c.angle) * c.radius;
      c.mesh.rotation.x += 0.02;
      c.mesh.rotation.y += 0.02;
    });

    rupeeSprites.forEach(r => {
      r.angle -= r.speed;
      r.sprite.position.x = Math.cos(r.angle) * 4.2;
      r.sprite.position.y = Math.sin(r.angle) * 4.2;
    });

    renderer.render(scene, camera);
  }

  init();
})();
