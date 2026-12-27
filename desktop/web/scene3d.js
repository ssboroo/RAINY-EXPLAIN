/* Offline Three.js scenes. Time t is derived from the integer frame. */
window.Scene3D = (() => {
  let renderer, canvas3d, unavailable=false;
  const recipes = ['3d-globe', '3d-science', '3d-product', '3d-city-bars', '3d-kinetic'];
  function supports(recipe) { return recipes.includes(recipe); }
  function ensure(width, height) {
    if (!window.THREE || unavailable) return false;
    if (!canvas3d) canvas3d = document.createElement('canvas');
    if (!renderer) {
      // Qt WebEngine on Microsoft Basic Render Driver and remote desktops
      // can reject WebGL even when the bundled offline renderer works.
      // The editor's Canvas2D storyboard remains usable in that case; the
      // actual Explainer preview/export still renders in its own process.
      try {
        renderer = new THREE.WebGLRenderer({canvas: canvas3d, antialias: true, preserveDrawingBuffer: true, alpha: false});
        renderer.setPixelRatio(1);
        renderer.outputColorSpace = THREE.SRGBColorSpace;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.05;
        renderer.shadowMap.enabled = true;
      } catch (error) {
        unavailable=true;
        renderer=null;
        console.warn('WebGL unavailable; using storyboard preview. Rendered video is unchanged.',error.message);
        return false;
      }
      canvas3d.addEventListener('webglcontextlost',()=>{unavailable=true});
    }
    if (renderer.getContext().isContextLost()) { unavailable=true; return false; }
    if (canvas3d.width !== width || canvas3d.height !== height) renderer.setSize(width, height, false);
    return true;
  }
  function lights(scene) {
    scene.add(new THREE.HemisphereLight(0xb9d7ff, 0x1a120c, 0.7));
    const key = new THREE.DirectionalLight(0xfff1d6, 2.1);
    key.position.set(4, 7, 5);
    key.castShadow = true;
    scene.add(key);
    const fill = new THREE.DirectionalLight(0x7eb6ff, 0.7);
    fill.position.set(-5, 2, 3);
    scene.add(fill);
    const rim = new THREE.DirectionalLight(0xffc48a, 1.1);
    rim.position.set(-2, 3, -6);
    scene.add(rim);
  }
  function stars(scene, count) {
    const geo = new THREE.BufferGeometry();
    const pos = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.sin(i * 12.1) * 18);
      pos[i * 3 + 1] = (Math.cos(i * 7.7) * 10);
      pos[i * 3 + 2] = (Math.sin(i * 3.3) * 18);
    }
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    scene.add(new THREE.Points(geo, new THREE.PointsMaterial({color: 0xfff4d2, size: 0.045})));
  }
  function build(recipe, movie, index, t) {
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(recipe === '3d-product' ? 0x101826 : 0x050814);
    lights(scene);
    stars(scene, 280);
    const camera = new THREE.PerspectiveCamera(42, canvas3d.width / canvas3d.height, 0.1, 80);
    const accent = new THREE.Color(movie.scenes[index].accent || '#71e5d1');
    if (recipe === '3d-globe') {
      const globe = new THREE.Mesh(
        new THREE.SphereGeometry(1.7, 48, 32),
        new THREE.MeshStandardMaterial({color: 0x1d6f8a, roughness: 0.42, metalness: 0.18, emissive: 0x06202c})
      );
      globe.rotation.y = t * Math.PI * 1.4;
      scene.add(globe);
      const grid = new THREE.Mesh(
        new THREE.SphereGeometry(1.74, 24, 16),
        new THREE.MeshBasicMaterial({color: 0x9be7ff, wireframe: true, transparent: true, opacity: 0.28})
      );
      grid.rotation.y = globe.rotation.y;
      scene.add(grid);
      for (let i = 0; i < 5; i++) {
        const curve = new THREE.QuadraticBezierCurve3(
          new THREE.Vector3(Math.cos(i) * 1.7, Math.sin(i * 1.7) * 0.6, Math.sin(i) * 1.7),
          new THREE.Vector3(0, 2.4, 0),
          new THREE.Vector3(Math.cos(i + 2) * 1.7, Math.sin(i) * 0.4, Math.sin(i + 2) * 1.7)
        );
        scene.add(new THREE.Mesh(
          new THREE.TubeGeometry(curve, 40, 0.045, 8, false),
          new THREE.MeshBasicMaterial({color: 0xd7fbff})
        ));
        for (const point of [curve.v0, curve.v2]) {
          const beacon = new THREE.Mesh(
            new THREE.SphereGeometry(0.07, 16, 12),
            new THREE.MeshStandardMaterial({color: accent, emissive: accent, emissiveIntensity: 1.4, roughness: 0.25})
          );
          beacon.position.copy(point).multiplyScalar(1.04);
          scene.add(beacon);
        }
      }
      camera.position.set(Math.sin(t * 0.8) * 6.3, 1.15 + t * 0.25, Math.cos(t * 0.8) * 6.3);
    } else if (recipe === '3d-science') {
      const core = new THREE.Mesh(new THREE.SphereGeometry(0.42, 32, 24), new THREE.MeshStandardMaterial({color: 0xff8a62, emissive: 0x661808, roughness: 0.3}));
      scene.add(core);
      for (let ring = 0; ring < 3; ring++) {
        const orbit = new THREE.Mesh(new THREE.TorusGeometry(1.1 + ring * 0.55, 0.015, 8, 80), new THREE.MeshBasicMaterial({color: 0x9ad7ff}));
        orbit.rotation.x = 1.1;
        orbit.rotation.y = t * (0.6 + ring * 0.3);
        scene.add(orbit);
        const electron = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), new THREE.MeshStandardMaterial({color: 0xd7f3ff, emissive: 0x245}));
        const a = t * Math.PI * 2 * (1 + ring * 0.4) + ring;
        electron.position.set(Math.cos(a) * (1.1 + ring * 0.55), Math.sin(a) * 0.35, Math.sin(a) * (1.1 + ring * 0.55));
        scene.add(electron);
      }
      camera.position.set(3.6, 1.4 + Math.sin(t * Math.PI) * 0.4, 4.4);
    } else if (recipe === '3d-product') {
      for (let i = 0; i < 3; i++) {
        const slab = new THREE.Mesh(
          new THREE.BoxGeometry(2.4, 1.45, 0.08),
          new THREE.MeshPhysicalMaterial({color: 0xd7ecff, metalness: 0.1, roughness: 0.08, transmission: 0.35, transparent: true, opacity: 0.72})
        );
        slab.position.set((i - 1) * 0.35, (i - 1) * 0.18, -i * 0.45);
        slab.rotation.y = -0.45 + t * 0.25;
        slab.rotation.x = -0.18;
        scene.add(slab);
      }
      const badge = new THREE.Mesh(new THREE.SphereGeometry(0.28, 24, 16), new THREE.MeshStandardMaterial({color: accent, emissive: accent, emissiveIntensity: 0.4}));
      badge.position.set(1.3, 0.8, 0.6);
      scene.add(badge);
      camera.position.set(0.2, 0.4, 5.4 - t * 0.8);
    } else if (recipe === '3d-city-bars') {
      const floor = new THREE.Mesh(new THREE.CircleGeometry(6, 48), new THREE.MeshStandardMaterial({color: 0x10202c, metalness: 0.6, roughness: 0.25}));
      floor.rotation.x = -Math.PI / 2;
      floor.position.y = -1.2;
      scene.add(floor);
      const values = movie.scenes.map(scene => {
        const found = String(scene.metric || scene.subtitle || '').match(/(\d+(?:[.,]\d+)?)/);
        return found ? Number(found[1].replace(',', '.')) : 1;
      });
      const peak = Math.max(...values, 1);
      values.forEach((value, i) => {
        const h = 0.4 + 2.4 * (value / peak) * Math.min(1, t * 1.4);
        const bar = new THREE.Mesh(
          new THREE.BoxGeometry(0.55, h, 0.55),
          new THREE.MeshStandardMaterial({color: i === index ? accent : 0x4d7f9a, metalness: 0.45, roughness: 0.28})
        );
        bar.position.set((i - (values.length - 1) / 2) * 0.9, -1.2 + h / 2, 0);
        bar.castShadow = true;
        scene.add(bar);
      });
      camera.position.set(Math.sin(t * 0.7) * 5.5, 2.2, Math.cos(t * 0.7) * 5.5);
    } else {
      const knot = new THREE.Mesh(
        new THREE.TorusKnotGeometry(1.05, 0.32, 160, 18),
        new THREE.MeshPhysicalMaterial({color: accent, metalness: 0.7, roughness: 0.18, iridescence: 0.7, clearcoat: 0.6})
      );
      knot.rotation.x = t * 1.2;
      knot.rotation.y = t * 1.8;
      scene.add(knot);
      camera.position.set(0, 0.3, 5.2 - t * 0.6);
    }
    camera.lookAt(0, 0, 0);
    return {scene, camera};
  }
  function caption(ctx, movie, index) {
    const scene = movie.scenes[index];
    const w = ctx.canvas.width, h = ctx.canvas.height;
    const shade = ctx.createLinearGradient(0, h * 0.7, 0, h);
    shade.addColorStop(0, 'rgba(3,6,12,0)');
    shade.addColorStop(1, 'rgba(3,6,12,.7)');
    ctx.fillStyle = shade;
    ctx.fillRect(0, h * 0.7, w, h * 0.3);
    ctx.fillStyle = '#f4f7ff';
    ctx.font = '700 ' + Math.round(Math.min(w, h) * 0.042) + 'px "Noto Sans","Segoe UI",Arial,sans-serif';
    ctx.textAlign = 'center';
    const titleY = scene.recipe === '3d-globe' ? h * 0.07 : h * 0.12;
    ctx.fillText(scene.title || scene.subtitle, w * 0.5, titleY, w * 0.84);
    if (movie.captions && scene.subtitle) {
      ctx.font = '500 ' + Math.round(Math.min(w, h) * 0.034) + 'px "Noto Sans","Segoe UI",Arial,sans-serif';
      ctx.fillText(scene.subtitle, w * 0.5, h * 0.88, w * 0.86);
    }
  }
  function paint(canvas, movie, frame) {
    if (!ensure(canvas.width, canvas.height)) return false;
    let start = 0, index = 0;
    for (let i = 0; i < movie.scenes.length; i++) {
      if (frame < start + movie.scenes[i].frames) { index = i; break; }
      start += movie.scenes[i].frames;
      index = i;
    }
    const clip = movie.scenes[index];
    const t = Math.max(0, Math.min(1, (frame - start) / Math.max(1, clip.frames - 1)));
    const built = build(clip.recipe, movie, index, t);
    renderer.render(built.scene, built.camera);
    const ctx = canvas.getContext('2d', {alpha: false});
    ctx.drawImage(canvas3d, 0, 0, canvas.width, canvas.height);
    caption(ctx, movie, index);
    return index;
  }
  return {supports, paint};
})();
