// Image finishing: scene in HDR with MSAA, bloom on anything brighter than white, then tone mapping.
// One MSAA resolve and small blur targets: about a quarter of the cost of EffectComposer with
// UnrealBloomPass, which didn't hold 60 fps on integrated graphics. Both sides share it.
import * as THREE from "three";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";

const LEVELS = 5;
const vertexShader = `varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

const quad = (uniforms: Record<string, THREE.IUniform>, fragmentShader: string, extra: THREE.ShaderMaterialParameters = {}) =>
  new FullScreenQuad(new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader, depthTest: false, depthWrite: false, ...extra }));

export class Post {
  private scene = new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType, samples: 4 });
  private levels = Array.from({ length: LEVELS }, () => new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType, depthBuffer: false }));
  private down = { map: { value: null as THREE.Texture | null }, texel: { value: new THREE.Vector2() }, first: { value: 0 } };
  private up = { map: { value: null as THREE.Texture | null }, texel: { value: new THREE.Vector2() } };
  private last = { map: { value: this.scene.texture }, bloom: { value: this.levels[0].texture } };
  private downQuad = quad(this.down, /* glsl */ `
    uniform sampler2D map; uniform vec2 texel; uniform float first; varying vec2 vUv;
    vec3 tap(vec2 o) {
      vec3 c = texture2D(map, vUv + o * texel).rgb;
      return first > 0.5 ? min(max(c - 1.0, 0.0), 6.0) : c; // only light above white blooms
    }
    void main() {
      gl_FragColor = vec4((tap(vec2(0.0)) * 4.0 + tap(vec2(-1.0)) + tap(vec2(1.0)) + tap(vec2(1.0, -1.0)) + tap(vec2(-1.0, 1.0))) / 8.0, 1.0);
    }`);
  private upQuad = quad(this.up, /* glsl */ `
    uniform sampler2D map; uniform vec2 texel; varying vec2 vUv;
    vec3 tap(float x, float y) { return texture2D(map, vUv + vec2(x, y) * texel).rgb; }
    void main() {
      vec3 c = tap(-2.0, 0.0) + tap(2.0, 0.0) + tap(0.0, -2.0) + tap(0.0, 2.0);
      c += 2.0 * (tap(-1.0, -1.0) + tap(1.0, -1.0) + tap(-1.0, 1.0) + tap(1.0, 1.0));
      gl_FragColor = vec4(c / 12.0, 1.0);
    }`, { blending: THREE.AdditiveBlending });
  private lastQuad = quad(this.last, /* glsl */ `
    uniform sampler2D map, bloom; varying vec2 vUv;
    void main() {
      vec2 p = vUv - 0.5;
      vec3 c = texture2D(map, vUv).rgb + texture2D(bloom, vUv).rgb * 0.42;
      c *= 1.0 - 0.35 * smoothstep(0.35, 0.95, length(p) * 1.25);
      gl_FragColor = vec4(c, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      gl_FragColor.rgb += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0; // no banding in the dark
    }`);

  constructor(private renderer: THREE.WebGLRenderer) {}

  setSize(w: number, h: number, samples: number) {
    if (this.scene.samples !== samples) {
      this.scene.samples = samples;
      this.scene.dispose();
    }
    this.scene.setSize(w, h);
    this.levels.forEach((level, i) => level.setSize(Math.max(1, w >> (i + 1)), Math.max(1, h >> (i + 1))));
  }

  /** Renders to the canvas, inside the renderer's current viewport. */
  render(scene: THREE.Scene, camera: THREE.Camera) {
    const { renderer, levels } = this;
    renderer.setRenderTarget(this.scene);
    renderer.render(scene, camera);

    let source = this.scene;
    levels.forEach((level, i) => {
      this.down.map.value = source.texture;
      this.down.texel.value.set(1 / source.width, 1 / source.height);
      this.down.first.value = i === 0 ? 1 : 0;
      renderer.setRenderTarget(level);
      this.downQuad.render(renderer);
      source = level;
    });
    renderer.autoClear = false;
    for (let i = LEVELS - 1; i > 0; i--) {
      this.up.map.value = levels[i].texture;
      this.up.texel.value.set(1 / levels[i].width, 1 / levels[i].height);
      renderer.setRenderTarget(levels[i - 1]);
      this.upQuad.render(renderer);
    }
    renderer.setRenderTarget(null);
    this.lastQuad.render(renderer);
    renderer.autoClear = true;
  }
}
