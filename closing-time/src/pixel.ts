import * as THREE from 'three';

/** How many chunky pixels span the stage, and how many world units they cover. */
const TARGET_W = 195;
export const VIEW_W = 11;
/** sin(elevation) = 2/3, so tile edges climb in a clean 3-across, 2-up pixel pattern. */
const SIN = 2 / 3, COS = Math.sqrt(1 - SIN * SIN), Q = Math.SQRT1_2;
const NEAR = 5, FAR = 85, DIST = 45;

export const RIGHT = new THREE.Vector3(Q, 0, -Q);
const UP = new THREE.Vector3(-Q * SIN, COS, -Q * SIN);
const BACK = new THREE.Vector3(Q * COS, SIN, Q * COS);

/** Turns a direction on the screen (y down) into the matching direction on the ground. */
export function screenToGround(sx: number, sy: number): [number, number] {
  const u = -sy / SIN;
  return [(sx - u) * Q, (-sx - u) * Q];
}

/**
 * Renders the scene into a tiny buffer, then outlines and dithers it in one pass.
 * The canvas itself stays tiny too: CSS scales it up, so the GPU never fills a full-size screen.
 */
export class PixelView {
  readonly scene = new THREE.Scene();
  readonly cam = new THREE.OrthographicCamera(-1, 1, 1, -1, NEAR, FAR);
  readonly gl: THREE.WebGLRenderer;
  W = 2; H = 2;
  /** World units per chunky pixel, and CSS pixels per chunky pixel. */
  unit = 1; scale = 1;
  private cr = 0; private cu = 0;
  private rt: THREE.WebGLRenderTarget;
  private post: THREE.ShaderMaterial;
  private quad = new THREE.Scene();
  private flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

  constructor(private canvas: HTMLCanvasElement, private overlay: HTMLCanvasElement, private stage: HTMLElement) {
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: false, stencil: false, depth: false, alpha: false, powerPreference: 'high-performance' });
    this.gl.shadowMap.enabled = true;
    this.gl.shadowMap.type = THREE.BasicShadowMap;
    this.gl.info.autoReset = false;
    const half = this.gl.extensions.has('EXT_color_buffer_float') || this.gl.extensions.has('EXT_color_buffer_half_float');
    this.rt = new THREE.WebGLRenderTarget(2, 2, {
      minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false,
      type: half ? THREE.HalfFloatType : THREE.UnsignedByteType,
      depthTexture: new THREE.DepthTexture(2, 2, THREE.UnsignedIntType),
    });
    this.post = new THREE.ShaderMaterial({
      depthTest: false, depthWrite: false, toneMapped: false,
      uniforms: {
        tColor: { value: this.rt.texture }, tDepth: { value: this.rt.depthTexture },
        size: { value: new THREE.Vector2() }, hurt: { value: 0 }, offset: { value: new THREE.Vector2() },
      },
      vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `
        uniform sampler2D tColor; uniform highp sampler2D tDepth;
        uniform vec2 size, offset; uniform float hurt;
        float d(ivec2 p){ return texelFetch(tDepth, clamp(p, ivec2(0), ivec2(size) - 1), 0).r * ${(FAR - NEAR).toFixed(1)}; }
        float bayer(ivec2 p){
          p &= 3; int v = p.x ^ p.y;
          return float(((v & 1) << 3) | ((p.y & 1) << 2) | (v & 2) | ((p.y & 2) >> 1)) / 16. - .47;
        }
        void main(){
          ivec2 p = ivec2(gl_FragCoord.xy);
          vec3 c = texelFetch(tColor, p, 0).rgb;
          float m = d(p), l = d(p - ivec2(1,0)), r = d(p + ivec2(1,0)), u = d(p + ivec2(0,1)), b = d(p - ivec2(0,1));
          // Depth is linear in an orthographic view, so its second derivative is zero on any flat face.
          float fold = max(l + r - 2. * m, u + b - 2. * m);
          float edge = max(max(l, r), max(u, b)) - m;
          if (edge > .55) c *= .38;
          else if (fold > .035) c = c * 1.28 + .012;
          c = pow(clamp(c, 0., 1.), vec3(1. / 2.2));
          vec2 q = gl_FragCoord.xy / size - .5;
          float rim = dot(q, q);
          c = mix(c, vec3(.9, .1, .12), hurt * .65 * smoothstep(.1, .5, rim));
          c *= 1. - rim * .45;
          // The dither is tied to the world, not the screen, so it does not crawl as the camera moves.
          c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, 1.22);
          c = mix(c, c * c * (3. - 2. * c), .35);
          if (texelFetch(tDepth, p, 0).r < 1.) c = floor(c * 15. + .5 + bayer(p + ivec2(offset) + 4096) * .8) / 15.;
          gl_FragColor = vec4(c, 1.);
        }`,
    });
    const tri = new THREE.BufferGeometry();
    tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const mesh = new THREE.Mesh(tri, this.post);
    mesh.frustumCulled = false;
    this.quad.add(mesh);
    this.cam.up.copy(UP);
    this.resize();
  }

  resize() {
    const w = this.stage.clientWidth || 390, h = this.stage.clientHeight || 844;
    const dpr = Math.min(window.devicePixelRatio || 1, 4);
    this.scale = Math.max(1, Math.round((w * dpr) / TARGET_W)) / dpr; // whole device pixels per chunky pixel
    this.unit = VIEW_W / (w / this.scale);
    this.W = Math.ceil(w / this.scale / 2) * 2 + 4; // a spare border hides the sub-pixel slide
    this.H = Math.ceil(h / this.scale / 2) * 2 + 4;
    this.gl.setPixelRatio(1);
    this.gl.setSize(this.W, this.H, false);
    this.rt.setSize(this.W, this.H);
    this.post.uniforms.size!.value.set(this.W, this.H);
    this.overlay.width = this.W; this.overlay.height = this.H;
    for (const c of [this.canvas, this.overlay]) {
      c.style.width = `${this.W * this.scale}px`; c.style.height = `${this.H * this.scale}px`;
      c.style.left = `${(w - this.W * this.scale) / 2}px`; c.style.top = `${(h - this.H * this.scale) / 2}px`;
    }
    const hw = (this.W * this.unit) / 2, hh = (this.H * this.unit) / 2;
    Object.assign(this.cam, { left: -hw, right: hw, top: hh, bottom: -hh });
    this.cam.updateProjectionMatrix();
  }

  /** Centres on a ground point. The camera moves in whole chunky pixels; CSS carries the remainder. */
  look(x: number, z: number, shakeX = 0, shakeY = 0) {
    const r = x * RIGHT.x + z * RIGHT.z, u = x * UP.x + z * UP.z;
    const ir = Math.round(r / this.unit), iu = Math.round(u / this.unit);
    this.cr = ir * this.unit; this.cu = iu * this.unit;
    const b = x * BACK.x + z * BACK.z + DIST;
    const p = this.cam.position;
    p.copy(RIGHT).multiplyScalar(this.cr).addScaledVector(UP, this.cu).addScaledVector(BACK, b);
    this.cam.lookAt(p.x - BACK.x, p.y - BACK.y, p.z - BACK.z);
    this.post.uniforms.offset!.value.set(ir, iu);
    const fx = Math.max(-1.9, Math.min(1.9, ir - r / this.unit + shakeX)) * this.scale;
    const fy = Math.max(-1.9, Math.min(1.9, u / this.unit - iu + shakeY)) * this.scale;
    this.canvas.style.transform = this.overlay.style.transform = `translate3d(${fx}px,${fy}px,0)`;
  }

  /** World point to chunky-pixel coordinates. */
  project(x: number, y: number, z: number): [number, number] {
    return [
      (x * RIGHT.x + z * RIGHT.z - this.cr) / this.unit + this.W / 2,
      this.H / 2 - (x * UP.x + y * UP.y + z * UP.z - this.cu) / this.unit,
    ];
  }
  onScreen(x: number, z: number, margin = 0) {
    const [a, b] = this.project(x, 0.5, z);
    return a > margin && b > margin && a < this.W - margin && b < this.H - margin;
  }

  render(hurt: number) {
    this.post.uniforms.hurt!.value = hurt;
    this.gl.info.reset();
    this.gl.setRenderTarget(this.rt);
    this.gl.render(this.scene, this.cam);
    this.gl.setRenderTarget(null);
    this.gl.render(this.quad, this.flat);
  }
}
