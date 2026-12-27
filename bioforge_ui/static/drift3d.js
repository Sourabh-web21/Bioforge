/* The background behind the Lab and the Team: a few cells drifting slowly.
   Decorative. The live hook only changes how fast they turn and how much they
   glow, so a result is never read off this scene. */
import * as THREE from 'three';
import { BUILDERS } from '/organisms.js';


// Seconds since the scene started, and since the last frame.
function makeClock(){let last=performance.now()/1000,elapsed=0;
  return{delta:0,get elapsed(){return elapsed},step(){const now=performance.now()/1000;
    this.delta=Math.min(now-last,0.1);last=now;elapsed+=this.delta;return this.delta}}}

export class DriftScene {
  constructor(canvas) {
    this.canvas = canvas;
    this.still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.pace = 1;
    this.glow = 0;

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
    this.renderer.setClearColor(0x000000, 0);
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(45, 1, 0.1, 120);
    this.camera.position.z = 18;

    this.scene.add(new THREE.AmbientLight(0xffffff, 2.4));
    const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(-6, 9, 12);
    this.scene.add(key);
    this.light = new THREE.PointLight(0xc6de6b, 0, 40);
    this.scene.add(this.light);

    this.models = BUILDERS.map((make, i) => {
      const model = make();
      model.scale.setScalar(0.8 + (i % 2) * 0.35);
      model.position.set((i % 2 ? 1 : -1) * (6.5 + i), 5.5 - i * 3.6, -2 - i);
      model.userData.spin = 0.1 + i * 0.045;
      this.scene.add(model);
      return model;
    });

    this.observer = new ResizeObserver(() => this.resize());
    this.observer.observe(canvas.parentElement);
    this.resize();
    this.clock = makeClock();
    this.renderer.setAnimationLoop(() => this.frame());
  }

  /* Called after a run: faster growth turns the cells a little quicker, and a
     brighter predicted reporter lifts the green light. Illustration only. */
  reflect({ pace = 1, glow = 0 } = {}) {
    this.pace = Math.min(Math.max(pace, 0.3), 2.4);
    this.glow = Math.min(Math.max(glow, 0), 1);
  }

  resize() {
    const parent = this.canvas.parentElement;
    const w = parent.clientWidth, h = parent.clientHeight;
    if (!w || !h) return;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h, false);
  }

  frame() {
    if (!this.canvas.offsetParent) return;
    const delta = this.clock.step();
    const t = this.clock.elapsed;
    for (const model of this.models) {
      if (!this.still) {
        model.rotation.y += delta * model.userData.spin * this.pace;
        model.position.y += Math.sin(t * 0.25 + model.position.x) * delta * 0.3;
        model.userData.tick?.(t);
      } else model.userData.tick?.(0);
    }
    this.light.intensity = this.glow * 9;
    this.light.position.set(Math.sin(t * 0.2) * 6, 0, 8);
    this.renderer.render(this.scene, this.camera);
  }
}
