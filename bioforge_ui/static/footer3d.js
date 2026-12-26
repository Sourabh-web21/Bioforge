/* A small network of nodes in the footer that leans towards the pointer.
   Decorative only: it carries no data and is hidden from assistive technology. */
import * as THREE from 'three';

export class FooterWeb {
  constructor(canvas) {
    this.canvas = canvas;
    this.still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
    this.renderer.setClearColor(0x000000, 0);
    this.scene = new THREE.Scene();
    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 100);
    this.camera.position.z = 10;

    this.count = 42;
    this.rest = [];
    this.offset = [];
    for (let i = 0; i < this.count; i++) {
      this.rest.push(new THREE.Vector3((Math.random() * 2 - 1) * 16, (Math.random() * 2 - 1) * 4.2, 0));
      this.offset.push(new THREE.Vector3());
    }

    const dots = new THREE.BufferGeometry();
    dots.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.count * 3), 3));
    this.dots = new THREE.Points(dots, new THREE.PointsMaterial({ color: 0xc6de6b, size: 0.17, transparent: true, opacity: 0.9 }));
    this.scene.add(this.dots);

    this.pairs = [];
    for (let i = 0; i < this.count; i++) {
      for (let j = i + 1; j < this.count; j++) {
        if (this.rest[i].distanceTo(this.rest[j]) < 4) this.pairs.push(i, j);
      }
    }
    const lines = new THREE.BufferGeometry();
    lines.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.pairs.length * 3), 3));
    this.lines = new THREE.LineSegments(lines, new THREE.LineBasicMaterial({ color: 0x7f9a57, transparent: true, opacity: 0.4 }));
    this.scene.add(this.lines);

    this.pointer = new THREE.Vector3(999, 999, 0);
    this.onMove = event => {
      const rect = canvas.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      this.pointer.set((event.clientX - rect.left) / rect.width * 2 - 1, -((event.clientY - rect.top) / rect.height * 2 - 1), 0);
      this.pointer.x *= this.halfWidth; this.pointer.y *= this.halfHeight;
    };
    this.onLeave = () => this.pointer.set(999, 999, 0);
    addEventListener('pointermove', this.onMove, { passive: true });
    canvas.addEventListener('pointerleave', this.onLeave);

    this.observer = new ResizeObserver(() => this.resize());
    this.observer.observe(canvas.parentElement);
    this.resize();
    this.renderer.setAnimationLoop(() => this.frame());
  }

  resize() {
    const parent = this.canvas.parentElement;
    const w = parent.clientWidth, h = parent.clientHeight;
    if (!w || !h) return;
    this.halfHeight = 5;
    this.halfWidth = this.halfHeight * (w / h);
    Object.assign(this.camera, { left: -this.halfWidth, right: this.halfWidth, top: this.halfHeight, bottom: -this.halfHeight });
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h, false);
  }

  frame() {
    if (!this.canvas.offsetParent) return;
    const dots = this.dots.geometry.attributes.position.array;
    for (let i = 0; i < this.count; i++) {
      const rest = this.rest[i], offset = this.offset[i];
      if (this.still) {
        offset.set(0, 0, 0);
      } else {
        // Each node leans towards the pointer, more strongly the closer it is.
        const toward = this.pointer.clone().sub(rest);
        const distance = toward.length();
        const pull = distance < 5 ? (1 - distance / 5) ** 2 * 1.9 : 0;
        offset.lerp(toward.normalize().multiplyScalar(pull), 0.08);
      }
      dots[i * 3] = rest.x + offset.x;
      dots[i * 3 + 1] = rest.y + offset.y;
      dots[i * 3 + 2] = 0;
    }
    this.dots.geometry.attributes.position.needsUpdate = true;

    const lines = this.lines.geometry.attributes.position.array;
    for (let k = 0; k < this.pairs.length; k++) {
      const i = this.pairs[k];
      lines[k * 3] = dots[i * 3];
      lines[k * 3 + 1] = dots[i * 3 + 1];
      lines[k * 3 + 2] = 0;
    }
    this.lines.geometry.attributes.position.needsUpdate = true;
    this.renderer.render(this.scene, this.camera);
  }
}
