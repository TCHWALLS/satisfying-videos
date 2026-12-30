// Sky, light, water and the ten zone segments laid end to end down the lane.
import { THREE, build } from './brick.js';
import { post } from './post.js';
export const LEN = 150;
export const ZONES = [
  { name: 'Shallows', top: '#1487ff', low: '#8fdcff', fog: '#bfeaff', sun: '#fff3cf', amb: '#e4f3ff', gnd: '#d9a860', a: '#25e0f0', b: '#10a8ee', near: 110, far: 460, dark: 0 },
  { name: 'Coral Reef', top: '#6a4bff', low: '#ffa6d8', fog: '#ffc0e2', sun: '#fff0e0', amb: '#f0e4ff', gnd: '#d67ab8', a: '#2ff0d8', b: '#14b4e0', near: 100, far: 440, dark: 0 },
  { name: 'Kelp Forest', top: '#0c9a8e', low: '#c9ff9a', fog: '#b4f08c', sun: '#fff6b8', amb: '#dcf5d0', gnd: '#6a9a4a', a: '#22c98a', b: '#0f8f78', near: 80, far: 380, dark: 0 },
  { name: 'Deep Blue', top: '#040620', low: '#2438c8', fog: '#1c2c9e', sun: '#c4d4ff', amb: '#aab8ff', gnd: '#4a4fd0', a: '#1450e8', b: '#0a2696', near: 70, far: 400, dark: 1 },
  { name: 'Shipwreck Graveyard', top: '#1a0a3c', low: '#ff6a5a', fog: '#a04a86', sun: '#ffb48a', amb: '#c8aef5', gnd: '#6a4a8a', a: '#1fa08c', b: '#165a78', near: 70, far: 400, dark: .7 },
  { name: 'Frozen Sea', top: '#2f6ae0', low: '#d8f4ff', fog: '#dcf2ff', sun: '#fff6e8', amb: '#e8f2ff', gnd: '#8fb8e8', a: '#5fd0f8', b: '#2f8ae0', near: 90, far: 420, dark: 0 },
  { name: 'Toxic Tide', top: '#1f3a2a', low: '#c8e84a', fog: '#a8c83a', sun: '#f4ffb0', amb: '#d8e8b8', gnd: '#6a5a8a', a: '#8ae01f', b: '#4a9a1a', near: 80, far: 380, dark: 0 },
  { name: 'Lava Ocean', top: '#1a0610', low: '#d8401f', fog: '#8a2a1f', sun: '#ffb06a', amb: '#f0b8a8', gnd: '#a84a2a', a: '#ffa01f', b: '#e8401a', near: 80, far: 400, dark: .55 },
  { name: 'Sunken Atlantis', top: '#0a4a9a', low: '#5fe8d8', fog: '#7ae0d4', sun: '#fff4c8', amb: '#d8f4ff', gnd: '#c8a868', a: '#2fe0d0', b: '#0f8ab8', near: 90, far: 420, dark: 0 },
  { name: 'Space Tide', top: '#05031a', low: '#5a1f9a', fog: '#3a1a78', sun: '#e0d0ff', amb: '#c0b0ff', gnd: '#6a4ad8', a: '#6a3bf0', b: '#2a12a0', near: 80, far: 420, dark: 1 },
];
const N = ZONES.length, C = h => new THREE.Color(h);
export function world(canvas) {
  const R = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: location.pathname.endsWith('zone.html') }), P = post(R);
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1, .5, 1600);
  scene.fog = new THREE.Fog('#fff', 60, 400);
  const U = { top: { value: C('#fff') }, low: { value: C('#fff') }, fog: { value: C('#fff') }, a: { value: C('#fff') }, b: { value: C('#fff') }, near: { value: 60 }, far: { value: 400 }, t: { value: 0 }, dark: { value: 0 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1400, 24, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U,
    vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform vec3 top,low,fog;uniform float t,dark;
      float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){float y=max(d.y,0.);vec3 c=mix(mix(fog,low,smoothstep(0.,.13,y)),top,smoothstep(.06,.62,y));
      if(d.y>.04){vec2 p=floor(d.xz/(d.y+.12)*38.+t*.08)/38.;float k=n(p*2.6)*.6+n(p*6.)*.4;c=mix(c,mix(vec3(1.),low,.25),step(.66,k)*smoothstep(.05,.22,y)*.8*(1.-dark));}
      if(dark>0.){vec2 q=d.xz/(abs(d.y)+.25)*70.;vec2 g=floor(q),f=abs(fract(q)-.5);float k=h(g+3.);c+=dark*step(.988,k)*step(max(f.x,f.y),.16)*smoothstep(.12,.4,y)*vec3(2.);float a=sin(d.x*5.+sin(d.z*4.+t*.12)*1.4)*.5+.5;c+=dark*pow(a,5.)*smoothstep(.1,.3,y)*smoothstep(.85,.35,y)*mix(vec3(.05,.55,.6),vec3(.45,.1,.6),d.x*.5+.5)*.55;}
      else{vec3 s=normalize(vec3(.42,.5,-1.));float e=max(abs(dot(d,normalize(cross(s,vec3(0,1,0))))),abs(dot(d,normalize(cross(s,cross(s,vec3(0,1,0)))))));if(dot(d,s)>0.)c=mix(c,vec3(3.),step(e,.055));}
      gl_FragColor=vec4(c,1.);\n}` }));
  sky.renderOrder = -1; scene.add(sky); sky.frustumCulled = false;
  const hemi = new THREE.HemisphereLight('#fff', '#888', 1.75), sun = new THREE.DirectionalLight('#fff', 2.7);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -85, right: 85, top: 85, bottom: -85, near: 1, far: 320 }); sun.shadow.normalBias = .12; sun.shadow.bias = -.0004;
  scene.add(hemi, sun, sun.target);
  const key = new THREE.DirectionalLight('#fff', .85); scene.add(key, key.target);
  // Water: stepped, blocky ripples so it sits with the bricks
  const water = new THREE.Mesh(new THREE.PlaneGeometry(1200, LEN * N + 1500).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, uniforms: U,
    vertexShader: 'varying vec3 w;varying float z;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;vec4 v=viewMatrix*p;z=-v.z;gl_Position=projectionMatrix*v;}',
    fragmentShader: `varying vec3 w;varying float z;uniform vec3 a,b,fog;uniform float t,near,far;
      void main(){vec2 c=floor(w.xz/1.6)*1.6;float s=sin(c.x*.21+t*.9)+sin(c.y*.17-t*1.1)+sin((c.x+c.y)*.31+t*.7)+sin((c.x-c.y)*.13-t*.5);
      float q=floor((s*.125+.5)*6.)/6.;vec3 k=mix(b,a,q);vec2 u=abs(fract(w.xz/1.6)-.5);float st=step(max(u.x,u.y),.3)-step(max(u.x,u.y),.24);k*=1.+st*.1*smoothstep(90.,30.,z);float e=step(3.1,s)*.75;
      float edge=abs(w.x)-25.2-sin(c.y*.4+t)*.9;float f=step(0.,edge)*step(edge,4.)*step(w.z,3.)*.7;k=mix(k,vec3(1.),max(e,f));
      vec3 o=mix(k,fog,smoothstep(near,far,z));gl_FragColor=vec4(o,mix(.74,1.,max(max(e,f),smoothstep(60.,260.,z))));\n}` }));
  water.position.set(0, 0, -LEN * N / 2 - 250); scene.add(water);
  const segs = [];
  const addZone = (i, data) => { const s = build(data); s.root.position.z = -i * LEN; s.root.updateMatrixWorld(true); scene.add(s.root); segs[i] = s; return s; };
  const mixK = (k, f, i, j) => C(ZONES[i][k]).lerp(C(ZONES[j][k]), f);
  const size = (w, h, pr) => { R.setPixelRatio(pr); R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); P.size(w, h, pr); };
  const render = (t, focus, subject, from = 0) => {
    const x = Math.min(N - 1.001, Math.max(0, -focus.z / LEN)), i = Math.floor(x), g = x - i, f = g < .8 ? 0 : (g - .8) / .2, j = Math.min(N - 1, i + 1), n = k => ZONES[i][k] + (ZONES[j][k] - ZONES[i][k]) * f;
    for (const k of ['top', 'low', 'fog', 'a', 'b']) U[k].value.copy(mixK(k, f, i, j));
    const push = Math.max(0, cam.position.distanceTo(focus) - 45); U.near.value = scene.fog.near = n('near') + push; U.far.value = scene.fog.far = n('far') + push; scene.fog.color.copy(U.fog.value); U.t.value = t; U.dark.value = n('dark'); hemi.intensity = 2.15 - .35 * n('dark'); sun.intensity = 2.5 - .5 * n('dark');
    hemi.color.copy(mixK('amb', f, i, j)); hemi.groundColor.copy(mixK('gnd', f, i, j)); sun.color.copy(mixK('sun', f, i, j));
    const wide = focus.z > 15 ? 190 : 85, sc = sun.shadow.camera; if (sc.right !== wide) { sc.left = sc.bottom = -wide; sc.right = sc.top = wide; sc.near = wide > 85 ? -150 : 1; sc.far = wide > 85 ? 480 : 320; sc.updateProjectionMatrix(); } sun.target.position.set(0, 4, focus.z); sun.position.set(-70, 120, focus.z + 75); sky.position.copy(cam.position); key.position.copy(cam.position); key.target.position.copy(focus);
    segs.forEach((s, q) => { s.root.visible = q >= from && cam.position.z > -(q + 1) * LEN - 25 && cam.position.z - 700 < -q * LEN; });
    P.render(scene, cam, subject);
  };
  return { R, scene, cam, render, size, addZone, segs };
}
