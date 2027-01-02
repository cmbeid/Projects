import * as THREE from 'three';

const q = new THREE.Quaternion(), e = new THREE.Euler(), m = new THREE.Matrix4();
const pos = new THREE.Vector3(), scl = new THREE.Vector3();
const WHITE = new THREE.Color(1, 1, 1);

/** Immediate-mode instancing: refill every frame, draw in one call however many there are. */
export class Pool {
  readonly mesh: THREE.InstancedMesh;
  private n = 0;
  constructor(geometry: THREE.BufferGeometry, material: THREE.Material, private cap: number, scene: THREE.Object3D, shadow = false) {
    this.mesh = new THREE.InstancedMesh(geometry, material, cap);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3).fill(1), 3);
    this.mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.mesh.castShadow = this.mesh.receiveShadow = shadow;
    scene.add(this.mesh);
  }
  begin() { this.n = 0; }
  add(x: number, y: number, z: number, ry = 0, sx = 1, sy = sx, sz = sx, color: THREE.Color = WHITE, rx = 0, rz = 0) {
    if (this.n >= this.cap) return;
    m.compose(pos.set(x, y, z), q.setFromEuler(e.set(rx, ry, rz, 'YXZ')), scl.set(sx, sy, sz));
    this.mesh.setMatrixAt(this.n, m);
    this.mesh.setColorAt(this.n++, color);
  }
  end() {
    this.mesh.count = this.n;
    this.mesh.visible = this.n > 0;
    if (!this.n) return;
    const a = this.mesh.instanceMatrix, c = this.mesh.instanceColor!;
    a.clearUpdateRanges(); a.addUpdateRange(0, this.n * 16); a.needsUpdate = true;
    c.clearUpdateRanges(); c.addUpdateRange(0, this.n * 3); c.needsUpdate = true;
  }
}
