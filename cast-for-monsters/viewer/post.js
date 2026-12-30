// Bloom on the neon blocks plus a black outline around the creature (Roblox Highlight look).
import { THREE } from './brick.js';
export function post(R) {
  const rt = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, ...o }), main = rt({ samples: 4 }), mask = rt({ type: THREE.UnsignedByteType }), A = rt(), B = rt(), A2 = rt(), B2 = rt();
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), sc = new THREE.Scene(); sc.add(quad); quad.frustumCulled = false;
  const mat = (u, f) => new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 v;' + f });
  const bright = mat({ t: null }, 'uniform sampler2D t;void main(){vec3 c=min(texture2D(t,v).rgb,vec3(4.));float m=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(1.3,1.8,m),1.);}');
  const blur = mat({ t: null, d: new THREE.Vector2() }, 'uniform sampler2D t;uniform vec2 d;void main(){vec3 c=vec3(0.);float s=0.;for(int i=-6;i<=6;i++){float w=exp(-float(i*i)/14.);c+=texture2D(t,v+d*float(i)).rgb*w;s+=w;}gl_FragColor=vec4(c/s,1.);}');
  const fin = mat({ t: main.texture, m: mask.texture, a: A.texture, b: A2.texture, px: new THREE.Vector2(), sat: 1.14 }, `uniform sampler2D t,m,a,b;uniform vec2 px;uniform float sat;
    void main(){vec3 c=texture2D(t,v).rgb;float k=texture2D(m,v).r,o=0.;for(int i=0;i<12;i++){float q=float(i)*.5236;o=max(o,texture2D(m,v+vec2(cos(q),sin(q))*px).r);}
    c=mix(c,vec3(.012,.012,.02),clamp(o-k,0.,1.));c+=texture2D(a,v).rgb*.42+texture2D(b,v).rgb*.38;float l=dot(c,vec3(.3,.59,.11));c=max(mix(vec3(l),c,sat),0.);vec3 h=max(c-.8,0.);c=min(c,.8)+.2*(1.-exp(-h*3.));
    gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}`);
  const flat = new THREE.MeshBasicMaterial({ color: '#fff', side: THREE.DoubleSide }), run = (m, to) => { quad.material = m; R.setRenderTarget(to); R.render(sc, cam); };
  const old = new THREE.Color();
  return {
    size(w, h, pr) { const x = w * pr, y = h * pr; main.setSize(x, y); mask.setSize(x, y); for (const t of [A, B]) t.setSize(x / 4 | 0, y / 4 | 0); for (const t of [A2, B2]) t.setSize(x / 16 | 0, y / 16 | 0); fin.uniforms.px.value.set(2.3 * pr / x, 2.3 * pr / y); this.d = [x / 4, y / 4, x / 16, y / 16]; },
    render(scene, cam, subject) {
      R.setRenderTarget(main); R.render(scene, cam);
      R.getClearColor(old); R.setRenderTarget(mask); R.setClearColor('#000', 1); R.clear();
      if (subject && subject.visible) { const bg = scene.children.filter(c => c !== subject && c.visible); bg.forEach(c => c.visible = false); const f = scene.fog; scene.fog = null; scene.overrideMaterial = flat; const s = R.shadowMap.enabled; R.shadowMap.autoUpdate = false; R.render(scene, cam); R.shadowMap.autoUpdate = true; scene.overrideMaterial = null; scene.fog = f; bg.forEach(c => c.visible = true); }
      R.setClearColor(old);
      const [w, h, w2, h2] = this.d, pass = (src, dx, dy, to) => { blur.uniforms.t.value = src.texture; blur.uniforms.d.value.set(dx, dy); run(blur, to); };
      bright.uniforms.t.value = main.texture; run(bright, A); pass(A, 1 / w, 0, B); pass(B, 0, 1 / h, A); pass(A, 1 / w2, 0, B2); pass(B2, 0, 1 / h2, A2); run(fin, null);
    }
  };
}
