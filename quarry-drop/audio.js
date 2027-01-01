// All sound is synthesised; nothing starts until the first tap.
const Sound = (() => {
  let ac, out, noise, rumble, last = 0, on = true;
  function start() {
    if (ac) { if (ac.state === 'suspended') ac.resume().catch(() => 0); return; }
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
    ac = new A(); out = ac.createDynamicsCompressor(); const g = ac.createGain(); g.gain.value = on ? .8 : 0; out.connect(g).connect(ac.destination); out.master = g;
    noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const s = ac.createBufferSource(), f = ac.createBiquadFilter(); s.buffer = noise; s.loop = true; f.type = 'lowpass'; f.frequency.value = 95; rumble = ac.createGain(); rumble.gain.value = 0; s.connect(f).connect(rumble).connect(out); s.start();
  }
  function burst(freq, q, len, vol, rate = 1) {
    if (!ac || !on) return; const t = ac.currentTime, s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = noise; s.playbackRate.value = rate; f.type = 'bandpass'; f.frequency.setValueAtTime(freq, t); f.frequency.exponentialRampToValueAtTime(freq * .45, t + len); f.Q.value = q;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + len); s.connect(f).connect(g).connect(out); s.start(t, Math.random()); s.stop(t + len);
  }
  function tone(freq, at, len, vol, type = 'triangle') { if (!ac || !on) return; const t = ac.currentTime + at, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.value = freq; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .008); g.gain.exponentialRampToValueAtTime(.001, t + len); o.connect(g).connect(out); o.start(t); o.stop(t + len); }
  return {
    start, toggle() { on = !on; if (out) out.master.gain.value = on ? .8 : 0; return on; },
    crunch(r, loud = 1) { const n = performance.now(); if (n - last < 34) return; last = n; const k = Math.min(1, r / .7); burst(420 + (1 - k) * 2100, .8, .08 + k * .2, (.14 + k * .55) * loud, .7 + Math.random() * .5); if (k > .5) burst(130, 1, .22, .5 * loud); },
    knock() { burst(700, 1.5, .07, .5); }, pour() { burst(900, .5, 1.1, .4); },
    boom() { burst(75, .7, 1.4, 1.6, .5); burst(300, .5, .9, .9); },
    cash() { tone(880, 0, .18, .09); tone(1318, .07, .3, .09); }, buy() { tone(392, 0, .1, .12); tone(587, .06, .18, .12); },
    fanfare() { [523, 659, 784, 1046].forEach((f, i) => tone(f, i * .1, .4, .12)); },
    hum(v) { if (rumble) rumble.gain.setTargetAtTime(v, ac.currentTime, .3); },
  };
})();
