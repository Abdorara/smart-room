// the back window: a finger writes, the water takes it, the dust comes back
import { makeWash, lin } from '../site/lamaa/wash.js';
const $ = s => document.querySelector(s), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x-a)/(b-a)); return x*x*(3-2*x); }, mix = (a, b, t) => a+(b-a)*t;
await document.fonts.load('700 100px Finger'); await document.fonts.load('100px Shrikhand'); const M = await (await fetch('tex/rearp-meta.json')).json(), q = await makeWash($('#a'), { base:'tex/', plate:'rearp', still:1, scale:.85, need:[] }); q.letter = 0; q.size(1080, 1920, 1); q.grainy = .02; q.vig = .22; const BL = '#0a55d6'; q.page = q.page0 = lin(BL); q.paint = q.paint0 = lin(BL);
// letters drawn by a finger: a word is uncovered from left to right by a moving edge
const W = 1100, H = 430, c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently:true }); c.width = W; c.height = H;
const LINES = [['I was blue', -.10, 1.75], ['once.', 1.95, 2.85]]; const [x0, y0, x1, y1] = M.win, bw = (x1-x0)*.86;
function ink(t) { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.fillStyle = '#fff'; g.textBaseline = 'middle'; g.textAlign = 'left'; LINES.forEach(([s, a, b], i) => { if (t < a) return; g.save(); g.translate(W/2, H*(i ? .74 : .29)); g.rotate(-.035); g.font = `700 ${i ? 180 : 190}px Finger`; const w = g.measureText(s).width, k = cl((t-a)/(b-a)); const e = -w/2-20+(w+60)*k; g.save(); g.beginPath(); g.moveTo(-w/2-60, -200); g.lineTo(e+22, -200); g.lineTo(e-22, 200); g.lineTo(-w/2-60, 200); g.closePath(); g.clip(); g.fillText(s, -w/2, 0); g.restore(); g.restore(); }); return c; }
self.moments = t => t < 3.3 || t > 4.9 ? 2 : 3;
function sim(t) { q.wipeAll(); q.setStamp(ink(t)); const w = bw, h = w*H/W*q.asp; q.stampBox = [(x0+x1)/2-w/2, 1-(y0+y1)/2-h/2, w, h]; q.stamp = 1; q.dry = 0; q.step(); q.stamp = 0; }
self.frame = (t, i) => { sim(t); q.time = 2+t; const e = ss(0, 7.6, t), z = mix(1.13, 1.0, e), w = 1080*z, h = w*q.plate.h/q.plate.w; q.fit = [cl(540-mix(.54, .5, e)*w, 1080-w, 0), cl(1920*.50-mix(.47, .5, e)*h, 1920-h, 0), w, h];
  q.sweep = t < 3.4 ? 0 : cl((t-3.4)/1.35); const on = ss(3.9, 4.9, t); q.lw = [mix(.62, .46, on), .20, .16+.10*Math.sin(t*1.1)*on]; const sh = Math.exp(-(((t-5.0)/.28)**2))+.6*Math.exp(-(((t-6.6)/.35)**2)); q.ls = [mix(.05, .20, on), .34, .32].map(v => v*(1+.8*sh)); q.expo = 1.15; q.fog = .02; q.draw();
  const o = ss(4.5, 4.7, t); $('#q').style.opacity = o; $('#q').style.transform = `translateY(${(1-(1-(1-cl((t-4.5)/.35))**3))*34}px)`; $('#r').style.opacity = ss(5.5, 5.7, t); };
self.ok = 1;
