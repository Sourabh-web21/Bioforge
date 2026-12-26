/* The cell behind the Home story: a schematic network of parts that scroll position
   pulls together, and that the reader can drag to turn. It illustrates the idea of a
   connected cell; it is not a physical model of one, and nothing here is measured. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/OrbitControls.js';

const PARTS = [
  { name: 'Cell wall', tip: 'The tough outer shell. It holds the cell in shape and decides what gets in.', colour: 0x9fb48c, radius: 0.52, ring: 0 },
  { name: 'Nucleus', tip: 'The store of DNA, where the cell keeps its instructions.', colour: 0xc6de6b, radius: 0.72, ring: 1 },
  { name: 'Mitochondrion', tip: 'Burns sugar with oxygen to release energy the cell can spend.', colour: 0xd9a463, radius: 0.5, ring: 1 },
  { name: 'Ribosome', tip: 'Reads an instruction and builds the protein it describes.', colour: 0xeef3e9, radius: 0.32, ring: 2 },
  { name: 'Enzyme', tip: 'A protein that makes one chemical step happen quickly.', colour: 0xb7cf5e, radius: 0.34, ring: 2 },
  { name: 'Sugar', tip: 'The food coming in. Its carbon ends up in new cells or in the product.', colour: 0xd9a463, radius: 0.3, ring: 2 },
  { name: 'Product', tip: 'The molecule we want the cell to make and release.', colour: 0xc6de6b, radius: 0.36, ring: 2 },
];

export class CellScene {
  constructor(canvas, onHover) {
    this.canvas = canvas;
    this.onHover = onHover;
    this.progress = 0;
    this.still = matchMedia('(prefers-reduced-motion: reduce)').matches;

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
    this.renderer.setClearColor(0x000000, 0);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.scene = new THREE.Scene();
    this.group = new THREE.Group();
    this.scene.add(this.group);
    this.camera = new THREE.PerspectiveCamera(42, 1, 0.1, 160);
    this.camera.position.set(0, 1.4, 22);

    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.08;
    this.controls.enablePan = false;
    this.controls.enableZoom = false;
    this.controls.minDistance = 10;
    this.controls.maxDistance = 30;

    this.scene.add(new THREE.AmbientLight(0xffffff, 2.2));
    const key = new THREE.DirectionalLight(0xfdffe9, 3.2); key.position.set(-7, 12, 16);
    const fill = new THREE.DirectionalLight(0xbcd68a, 1.3); fill.position.set(11, -5, 4);
    this.scene.add(key, fill);

    this.build();

    this.raycaster = new THREE.Raycaster();
    this.pointer = new THREE.Vector2();
    this.hovered = null;
    canvas.addEventListener('pointermove', event => this.track(event));
    canvas.addEventListener('pointerleave', () => { this.hovered = null; this.onHover(null); });

    this.observer = new ResizeObserver(() => this.resize());
    this.observer.observe(canvas.parentElement);
    this.resize();

    this.clock = new THREE.Clock();
    this.renderer.setAnimationLoop(() => this.frame());
    window.bioforgeCell = this;
  }

  build() {
    const golden = Math.PI * (3 - Math.sqrt(5));
    this.nodes = [];
    for (let i = 0; i < 52; i++) {
      const part = PARTS[i % PARTS.length];
      // Where the node rests once the cell has come together.
      const y = 1 - (i / 51) * 2;
      const ringRadius = Math.sqrt(Math.max(1 - y * y, 0)) * (5.4 + part.ring * 1.5);
      const angle = golden * i;
      const home = new THREE.Vector3(Math.cos(angle) * ringRadius, y * 6.2, Math.sin(angle) * ringRadius);
      // Where it starts, scattered, before the reader scrolls.
      const loose = home.clone().multiplyScalar(2.5).add(new THREE.Vector3(
        Math.sin(i * 12.9898) * 9, Math.cos(i * 4.1414) * 7, Math.sin(i * 7.233) * 9));

      const mesh = new THREE.Mesh(
        new THREE.IcosahedronGeometry(part.radius, part.radius > 0.45 ? 2 : 1),
        new THREE.MeshStandardMaterial({ color: part.colour, roughness: 0.45, metalness: 0.05 }));
      mesh.userData = { part, home, loose, spin: 0.4 + (i % 7) * 0.08 };
      this.group.add(mesh);
      this.nodes.push(mesh);
    }

    // Links between near neighbours, drawn once and faded in with the same progress.
    const points = [];
    for (let i = 0; i < this.nodes.length; i++) {
      for (let j = i + 1; j < this.nodes.length; j++) {
        if (this.nodes[i].userData.home.distanceTo(this.nodes[j].userData.home) < 4.3) {
          points.push(i, j);
        }
      }
    }
    this.linkPairs = points;
    this.linkGeometry = new THREE.BufferGeometry();
    this.linkGeometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(points.length * 3), 3));
    this.links = new THREE.LineSegments(this.linkGeometry,
      new THREE.LineBasicMaterial({ color: 0x8fae6a, transparent: true, opacity: 0.3 }));
    this.group.add(this.links);
  }

  track(event) {
    const rect = this.canvas.getBoundingClientRect();
    this.pointer.set((event.clientX - rect.left) / rect.width * 2 - 1,
                     -(event.clientY - rect.top) / rect.height * 2 + 1);
    this.raycaster.setFromCamera(this.pointer, this.camera);
    const hit = this.raycaster.intersectObjects(this.nodes)[0];
    const part = hit ? hit.object.userData.part : null;
    this.canvas.style.cursor = part ? 'pointer' : 'grab';
    if (part !== this.hovered) {
      this.hovered = part;
      this.onHover(part, event.clientX, event.clientY);
    }
  }

  setProgress(value) { this.progress = Math.min(Math.max(value, 0), 1); }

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
    const delta = Math.min(this.clock.getDelta(), 0.1);
    // Reduced motion: hold the cell assembled and still, but keep it draggable.
    const gather = this.still ? 1 : this.progress;
    const eased = gather * gather * (3 - 2 * gather);

    for (const mesh of this.nodes) {
      const { home, loose, spin } = mesh.userData;
      mesh.position.lerpVectors(loose, home, eased);
      if (!this.still) {
        mesh.rotation.y += delta * spin * 0.3;
        mesh.position.y += Math.sin(this.clock.elapsedTime * spin + home.x) * 0.02;
      }
    }

    const array = this.linkGeometry.attributes.position.array;
    for (let k = 0; k < this.linkPairs.length; k++) {
      this.nodes[this.linkPairs[k]].position.toArray(array, k * 3);
    }
    this.linkGeometry.attributes.position.needsUpdate = true;
    this.links.material.opacity = 0.05 + eased * 0.32;

    if (!this.still) this.group.rotation.y += delta * 0.07;
    this.camera.position.z = 24 - eased * 6;
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
  }
}
