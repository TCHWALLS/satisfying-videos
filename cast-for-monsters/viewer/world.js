// Sky, light, water and the five zone segments laid end to end down the lane.
import { THREE, build } from './brick.js';
export const LEN = 150;
export const ZONES = [
  { name: 'Shallows', top: '#1f86ee', low: '#bfe9ff', fog: '#ffe9bd', sun: '#fff0cf', amb: '#d9efff', gnd: '#c79a5a', a: '#2fd3dc', b: '#12a5cf', near: 90, far: 430 },
  { name: 'Coral Reef', top: '#3b8df2', low: '#ffd7e6', fog: '#ffd0dc', sun: '#ffeeda', amb: '#e6e4ff', gnd: '#b77a94', a: '#3fe6cf', b: '#1bb2c4', near: 90, far: 420 },
  { name: 'Kelp Forest', top: '#2f8f8a', low: '#d7f3b8', fog: '#bfe6a8', sun: '#fff2b8', amb: '#cdeccf', gnd: '#5d7a4a', a: '#2fae86', b: '#157a6a', near: 70, far: 360 },
  { name: 'Deep Blue', top: '#0a1450', low: '#3f5fe0', fog: '#3350c4', sun: '#cfdcff', amb: '#a3b1ff', gnd: '#3a3f9a', a: '#1c4fd0', b: '#0d2a86', near: 60, far: 380 },
  { name: 'Shipwreck Graveyard', top: '#2a1c56', low: '#e08a7a', fog: '#8a6a9c', sun: '#ffc79a', amb: '#b9a4e6', gnd: '#5a4a72', a: '#3f7f8c', b: '#26506a', near: 60, far: 380 },
];
const C = h => new THREE.Color(h);
export function world(canvas) {
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1, .5, 1600);
  scene.fog = new THREE.Fog('#fff', 60, 400);
  const U = { top: { value: C('#fff') }, low: { value: C('#fff') }, fog: { value: C('#fff') }, a: { value: C('#fff') }, b: { value: C('#fff') }, near: { value: 60 }, far: { value: 400 }, t: { value: 0 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1400, 24, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U,
    vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform vec3 top,low,fog;uniform float t;
      float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){float y=max(d.y,0.);vec3 c=mix(mix(fog,low,smoothstep(0.,.13,y)),top,smoothstep(.06,.62,y));
      if(d.y>.04){vec2 p=floor(d.xz/(d.y+.12)*38.+t*.08)/38.;float k=n(p*1.5)*.65+n(p*3.7)*.35;c=mix(c,mix(vec3(1.),low,.25),step(.62,k)*smoothstep(.05,.22,y)*.85);}
      gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}` }));
  sky.renderOrder = -1; scene.add(sky); sky.frustumCulled = false;
  const hemi = new THREE.HemisphereLight('#fff', '#888', 1.75), sun = new THREE.DirectionalLight('#fff', 2.7);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -85, right: 85, top: 85, bottom: -85, near: 1, far: 320 }); sun.shadow.normalBias = .12; sun.shadow.bias = -.0004;
  scene.add(hemi, sun, sun.target);
  const key = new THREE.DirectionalLight('#fff', .85); scene.add(key, key.target);
  // Water: stepped, blocky ripples so it sits with the bricks
  const water = new THREE.Mesh(new THREE.PlaneGeometry(1200, LEN * 5 + 900).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, uniforms: U,
    vertexShader: 'varying vec3 w;varying float z;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;vec4 v=viewMatrix*p;z=-v.z;gl_Position=projectionMatrix*v;}',
    fragmentShader: `varying vec3 w;varying float z;uniform vec3 a,b,fog;uniform float t,near,far;
      void main(){vec2 c=floor(w.xz/1.6)*1.6;float s=sin(c.x*.21+t*.9)+sin(c.y*.17-t*1.1)+sin((c.x+c.y)*.31+t*.7)+sin((c.x-c.y)*.13-t*.5);
      float q=floor((s*.125+.5)*6.)/6.;vec3 k=mix(b,a,q);float e=step(3.05,s)*.75;
      float edge=abs(w.x)-25.2-sin(c.y*.4+t)*.9;float f=step(0.,edge)*step(edge,4.)*step(w.z,3.)*.7;k=mix(k,vec3(1.),max(e,f));
      vec3 o=mix(k,fog,smoothstep(near,far,z));gl_FragColor=vec4(o,mix(.74,1.,max(max(e,f),smoothstep(60.,260.,z))));\n#include <colorspace_fragment>\n}` }));
  water.position.set(0, 0, -LEN * 2.5 - 250); scene.add(water);
  const segs = [];
  const addZone = (i, data) => { const s = build(data); s.root.position.z = -i * LEN; s.root.updateMatrixWorld(true); scene.add(s.root); segs[i] = s; return s; };
  const mixK = (k, f, i, j) => C(ZONES[i][k]).lerp(C(ZONES[j][k]), f);
  const render = (t, focus) => {
    const x = Math.min(3.999, Math.max(0, -focus.z / LEN)), i = Math.floor(x), g = x - i, f = g < .8 ? 0 : (g - .8) / .2, j = Math.min(4, i + 1), n = k => ZONES[i][k] + (ZONES[j][k] - ZONES[i][k]) * f;
    for (const k of ['top', 'low', 'fog', 'a', 'b']) U[k].value.copy(mixK(k, f, i, j));
    const push = Math.max(0, cam.position.distanceTo(focus) - 45); U.near.value = scene.fog.near = n('near') + push; U.far.value = scene.fog.far = n('far') + push; scene.fog.color.copy(U.fog.value); U.t.value = t;
    hemi.color.copy(mixK('amb', f, i, j)); hemi.groundColor.copy(mixK('gnd', f, i, j)); sun.color.copy(mixK('sun', f, i, j));
    sun.target.position.set(0, 4, focus.z); sun.position.set(-70, 120, focus.z + 75); sky.position.copy(cam.position); key.position.copy(cam.position); key.target.position.copy(focus);
    segs.forEach((s, q) => { s.root.visible = cam.position.z > -(q + 1) * LEN - 25 && cam.position.z - 330 < -q * LEN; });
    R.render(scene, cam);
  };
  return { R, scene, cam, render, addZone, segs };
}
