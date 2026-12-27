/* Stylised meshes for the three organisms and a generic cell.
   They are drawn to be recognisable, not accurate: shapes and colours are chosen
   for the page. Nothing here is measured, and no size is to scale. */
import * as THREE from 'three';

const skin = (color, opacity = 1) => new THREE.MeshStandardMaterial({
  color, roughness: 0.38, metalness: 0.03, transparent: opacity < 1, opacity,
  depthWrite: opacity > 0.85,
});

function label(group, name, tip) {
  group.userData.part = { name, tip };
  group.traverse(node => { node.userData.part = group.userData.part; });
  return group;
}

// Budding yeast: a round mother cell with a smaller daughter growing off it.
export function makeYeast() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 24), skin(0xd8c98a));
  const bud = new THREE.Mesh(new THREE.SphereGeometry(0.52, 26, 20), skin(0xe0d49b));
  bud.position.set(0.86, 0.6, 0.1);
  const nucleus = new THREE.Mesh(new THREE.SphereGeometry(0.34, 20, 16), skin(0x8a9a5b));
  nucleus.position.set(-0.18, 0.1, 0.2);
  const vacuole = new THREE.Mesh(new THREE.SphereGeometry(0.42, 20, 16), skin(0xf0ead0, 0.5));
  vacuole.position.set(0.22, -0.3, -0.1);
  g.add(body, bud, nucleus, vacuole);
  g.userData.tick = t => { bud.scale.setScalar(0.92 + Math.sin(t * 0.7) * 0.08); };
  return label(g, 'Yeast', 'A single-celled fungus. It buds a smaller copy of itself instead of splitting in two.');
}

// Rod-shaped bacterium with trailing flagella.
export function makeRod(color = 0xb7cf5e) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.42, 1.5, 12, 24), skin(color));
  body.rotation.z = Math.PI / 2;
  g.add(body);

  const tails = [];
  for (let i = 0; i < 3; i++) {
    const points = Array.from({ length: 14 }, (_, k) => new THREE.Vector3(-1.2 - k * 0.16, 0, 0));
    const geometry = new THREE.BufferGeometry().setFromPoints(points);
    const tail = new THREE.Line(geometry, new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.8 }));
    tail.userData.phase = i * 2.1;
    tail.userData.lift = (i - 1) * 0.22;
    g.add(tail);
    tails.push(tail);
  }
  g.userData.tick = t => {
    for (const tail of tails) {
      const array = tail.geometry.attributes.position.array;
      for (let k = 0; k < array.length / 3; k++) {
        array[k * 3 + 1] = Math.sin(t * 4 - k * 0.6 + tail.userData.phase) * 0.055 * k + tail.userData.lift;
        array[k * 3 + 2] = Math.cos(t * 3 - k * 0.5 + tail.userData.phase) * 0.04 * k;
      }
      tail.geometry.attributes.position.needsUpdate = true;
    }
  };
  return label(g, 'Rod bacterium', 'A rod-shaped bacterium. The whipping tails behind it are flagella, which push it along.');
}

// A round bacterium, for contrast with the rods.
export function makeSphereMicrobe() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.IcosahedronGeometry(0.72, 3), skin(0xc6a6d8));
  const twin = new THREE.Mesh(new THREE.IcosahedronGeometry(0.62, 3), skin(0xd3b8e2));
  twin.position.set(0.95, -0.25, 0.15);
  g.add(body, twin);
  g.userData.tick = t => { g.rotation.z = Math.sin(t * 0.4) * 0.3; };
  return label(g, 'Round bacterium', 'Not every microbe is a rod. Round ones often sit in pairs or clusters.');
}

// A generic cell, cut open enough to show what is inside.
export function makeGenericCell() {
  const g = new THREE.Group();
  const membrane = new THREE.Mesh(new THREE.SphereGeometry(1.5, 40, 30), skin(0x9fd3b4, 0.26));
  const nucleus = new THREE.Mesh(new THREE.SphereGeometry(0.56, 26, 20), skin(0x6f8f55));
  const nucleolus = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), skin(0x47603a));
  nucleolus.position.set(0.16, 0.12, 0.2);
  nucleus.add(nucleolus);
  g.add(membrane, nucleus);

  const organelles = [];
  for (let i = 0; i < 9; i++) {
    const angle = i * 2.399;
    const mesh = new THREE.Mesh(
      i % 3 ? new THREE.SphereGeometry(0.17, 14, 10) : new THREE.CapsuleGeometry(0.12, 0.34, 6, 12),
      skin(i % 3 ? 0xeadf9f : 0xd9a463));
    mesh.position.setFromSphericalCoords(0.98, Math.acos(1 - 2 * (i + 0.5) / 9), angle);
    mesh.rotation.set(angle, angle * 0.7, 0);
    mesh.userData.orbit = angle;
    g.add(mesh);
    organelles.push(mesh);
  }
  g.userData.tick = t => {
    for (const mesh of organelles) mesh.position.applyAxisAngle(THREE.Object3D.DEFAULT_UP, 0.0016);
    membrane.scale.setScalar(1 + Math.sin(t * 0.8) * 0.015);
  };
  return label(g, 'Inside a cell', 'The nucleus holds the instructions. The smaller bodies around it do the work the instructions describe.');
}

export const BUILDERS = [makeYeast, makeRod, makeSphereMicrobe, makeGenericCell];
