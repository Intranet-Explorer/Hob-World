// Hobs as pixel art, made from a genome. Ported by hand to plain browser JS (no build step) from PetProject's
// view/src/petsprite.ts and the body part of view/src/parts.ts. That code is MIT licensed:
//   MIT License. Copyright (c) 2026 Intranet-Explorer. Permission is hereby granted, free of charge, to any person
//   obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software
//   without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute,
//   sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so,
//   subject to the following conditions: The above copyright notice and this permission notice shall be included in
//   all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.
// What it exposes (window.HobSprite): loadBody(url), genomeFor(name), sheet(genome, stage, look) -> {size, frames, fps,
// egg, dead}. Each frame is painted pixel by pixel into a 24x24 grid of palette slots: the same genome always gives the
// same pixels.
(() => {
"use strict";

// ---- the body parts library (parts.json's `body` and its palette, from PetProject; pictures in art/own/parts/body.png)
const BODY = {"small":10,"shade":{"light":0,"mid":-0.09,"dark":-0.17},"plans":{"blob":{"w":1,"h":1},"head":{"w":0.62,"h":0.5,"head":{"w":1,"tall":0.82,"round":0.85},"overlap":1},"segments":{"w":1.12,"h":0.72,"head":{"w":0.66,"tall":0.9,"round":0.9},"overlap":2},"long":{"w":1.45,"h":0.6},"tall":{"w":0.68,"h":1.4}},"slots":{"ears":{"layer":"behind","pair":true,"spread":0.3,"values":{"round":{"frames":{"front.l":{"rect":[0,0,4,3],"pin":[2,2]},"front.s":{"rect":[8,0,2,2],"pin":[1,1]},"side.l":{"rect":[16,0,4,3],"pin":[2,2]},"side.s":{"rect":[24,0,2,2],"pin":[1,1]},"back.l":{"rect":[32,0,4,3],"pin":[2,2]},"back.s":{"rect":[40,0,2,2],"pin":[1,1]}}},"pointed":{"frames":{"front.l":{"rect":[0,8,3,4],"pin":[1,3]},"front.s":{"rect":[8,8,2,3],"pin":[1,2]},"side.l":{"rect":[16,8,3,4],"pin":[1,3]},"side.s":{"rect":[24,8,2,3],"pin":[1,2]},"back.l":{"rect":[32,8,3,4],"pin":[1,3]},"back.s":{"rect":[40,8,2,3],"pin":[1,2]}}},"long":{"frames":{"front.l":{"rect":[0,16,2,6],"pin":[1,5]},"front.s":{"rect":[8,16,1,4],"pin":[0,3]},"side.l":{"rect":[16,16,5,5],"pin":[4,4]},"side.s":{"rect":[24,16,3,3],"pin":[2,2]},"back.l":{"rect":[32,16,2,6],"pin":[1,5]},"back.s":{"rect":[40,16,1,4],"pin":[0,3]}}}}},"head":{"layer":"behind","pair":true,"spread":0.16,"values":{"horns":{"frames":{"front.l":{"rect":[0,24,3,4],"pin":[2,3]},"front.s":{"rect":[8,24,2,2],"pin":[1,1]},"side.l":{"rect":[16,24,3,4],"pin":[2,3]},"side.s":{"rect":[24,24,2,2],"pin":[1,1]},"back.l":{"rect":[32,24,3,4],"pin":[2,3]},"back.s":{"rect":[40,24,2,2],"pin":[1,1]}}},"antennae":{"frames":{"front.l":{"rect":[0,32,3,5],"pin":[2,4]},"front.s":{"rect":[8,32,2,3],"pin":[1,2]},"side.l":{"rect":[16,32,3,5],"pin":[2,4]},"side.s":{"rect":[24,32,2,3],"pin":[1,2]},"back.l":{"rect":[32,32,3,5],"pin":[2,4]},"back.s":{"rect":[40,32,2,3],"pin":[1,2]}}},"crest":{"pair":false,"frames":{"front.l":{"rect":[0,40,5,3],"pin":[2,2]},"front.s":{"rect":[8,40,3,3],"pin":[1,2]},"side.l":{"rect":[16,40,5,3],"pin":[2,2]},"side.s":{"rect":[24,40,3,3],"pin":[1,2]},"back.l":{"rect":[32,40,5,3],"pin":[2,2]},"back.s":{"rect":[40,40,3,3],"pin":[1,2]}}}}},"tail":{"layer":"behind","pair":false,"values":{"stub":{"frames":{"front.l":{"rect":[0,48,4,3],"pin":[0,1]},"front.s":{"rect":[8,48,3,2],"pin":[0,1]},"side.l":{"rect":[16,48,4,3],"pin":[0,1]},"side.s":{"rect":[24,48,3,2],"pin":[0,1]},"back.l":{"rect":[32,48,3,3],"pin":[1,2]},"back.s":{"rect":[40,48,2,2],"pin":[0,1]}}},"long":{"frames":{"front.l":{"rect":[0,56,5,5],"pin":[0,4]},"front.s":{"rect":[8,56,3,3],"pin":[0,2]},"side.l":{"rect":[16,56,5,5],"pin":[0,4]},"side.s":{"rect":[24,56,3,3],"pin":[0,2]},"back.l":{"rect":[32,56,2,5],"pin":[1,4]},"back.s":{"rect":[40,56,1,3],"pin":[0,2]}}},"fluffy":{"frames":{"front.l":{"rect":[0,64,6,5],"pin":[0,3]},"front.s":{"rect":[8,64,3,3],"pin":[0,1]},"side.l":{"rect":[16,64,6,5],"pin":[0,3]},"side.s":{"rect":[24,64,3,3],"pin":[0,1]},"back.l":{"rect":[32,64,4,4],"pin":[1,3]},"back.s":{"rect":[40,64,3,3],"pin":[1,2]}}}}},"whiskers":{"layer":"front","pair":true,"outline":false,"values":{"yes":{"frames":{"front.l":{"rect":[0,72,3,3],"pin":[2,1]},"front.s":{"rect":[8,72,3,1],"pin":[2,0]},"side.l":{"rect":[16,72,3,3],"pin":[2,1]},"side.s":{"rect":[24,72,3,1],"pin":[2,0]},"back.l":{"rect":[32,72,3,3],"pin":[2,1]},"back.s":{"rect":[40,72,3,1],"pin":[2,0]}}}}},"feet":{"layer":"front","pair":true,"values":{"nubs":{"frames":{"front.l":{"rect":[0,80,2,1],"pin":[0,0]},"front.s":{"rect":[8,80,2,1],"pin":[0,0]},"side.l":{"rect":[16,80,2,1],"pin":[0,0]},"side.s":{"rect":[24,80,2,1],"pin":[0,0]},"back.l":{"rect":[32,80,2,1],"pin":[0,0]},"back.s":{"rect":[40,80,2,1],"pin":[0,0]}}},"paws":{"frames":{"front.l":{"rect":[0,88,3,2],"pin":[1,0]},"front.s":{"rect":[8,88,3,1],"pin":[1,0]},"side.l":{"rect":[16,88,4,2],"pin":[0,0]},"side.s":{"rect":[24,88,3,1],"pin":[0,0]},"back.l":{"rect":[32,88,3,2],"pin":[1,0]},"back.s":{"rect":[40,88,3,1],"pin":[1,0]}}},"legs":{"frames":{"front.l":{"rect":[0,96,2,4],"pin":[1,0]},"front.s":{"rect":[8,96,2,3],"pin":[1,0]},"side.l":{"rect":[16,96,2,4],"pin":[0,0]},"side.s":{"rect":[24,96,2,3],"pin":[0,0]},"back.l":{"rect":[32,96,2,4],"pin":[1,0]},"back.s":{"rect":[40,96,2,3],"pin":[1,0]}}}}},"mouth":{"layer":"on","pair":false,"outline":false,"values":{"dot":{"frames":{"flat.1.l":{"rect":[0,104,1,1],"pin":[0,0]},"smile.1.l":{"rect":[8,104,3,2],"pin":[1,0]},"frown.1.l":{"rect":[16,104,3,2],"pin":[1,0]},"open.1.l":{"rect":[24,104,3,3],"pin":[1,0]},"o.1.l":{"rect":[32,104,3,2],"pin":[1,0]},"flat.2.l":{"rect":[40,104,2,1],"pin":[0,0]},"smile.2.l":{"rect":[48,104,4,2],"pin":[1,0]},"frown.2.l":{"rect":[56,104,4,2],"pin":[1,0]},"open.2.l":{"rect":[64,104,2,3],"pin":[0,0]},"o.2.l":{"rect":[72,104,2,2],"pin":[0,0]},"flat.side.l":{"rect":[80,104,1,1],"pin":[0,0]},"smile.side.l":{"rect":[88,104,3,2],"pin":[1,0]},"frown.side.l":{"rect":[96,104,3,2],"pin":[1,0]},"open.side.l":{"rect":[104,104,3,3],"pin":[1,0]},"o.side.l":{"rect":[112,104,3,2],"pin":[1,0]},"flat.1.s":{"rect":[120,104,1,1],"pin":[0,0]},"smile.1.s":{"rect":[128,104,3,2],"pin":[1,0]},"frown.1.s":{"rect":[136,104,3,2],"pin":[1,0]},"open.1.s":{"rect":[144,104,1,2],"pin":[0,0]},"o.1.s":{"rect":[152,104,1,2],"pin":[0,0]},"flat.2.s":{"rect":[160,104,2,1],"pin":[0,0]},"smile.2.s":{"rect":[168,104,4,2],"pin":[1,0]},"frown.2.s":{"rect":[176,104,4,2],"pin":[1,0]},"open.2.s":{"rect":[184,104,2,2],"pin":[0,0]},"o.2.s":{"rect":[192,104,2,2],"pin":[0,0]},"flat.side.s":{"rect":[200,104,1,1],"pin":[0,0]},"smile.side.s":{"rect":[208,104,3,2],"pin":[1,0]},"frown.side.s":{"rect":[216,104,3,2],"pin":[1,0]},"open.side.s":{"rect":[224,104,1,2],"pin":[0,0]},"o.side.s":{"rect":[232,104,1,2],"pin":[0,0]}}},"wide":{"frames":{"flat.1.l":{"rect":[0,112,3,1],"pin":[1,0]},"smile.1.l":{"rect":[8,112,5,2],"pin":[2,0]},"frown.1.l":{"rect":[16,112,5,2],"pin":[2,0]},"open.1.l":{"rect":[24,112,5,3],"pin":[2,0]},"o.1.l":{"rect":[32,112,5,2],"pin":[2,0]},"flat.2.l":{"rect":[40,112,4,1],"pin":[1,0]},"smile.2.l":{"rect":[48,112,6,2],"pin":[2,0]},"frown.2.l":{"rect":[56,112,6,2],"pin":[2,0]},"open.2.l":{"rect":[64,112,4,3],"pin":[1,0]},"o.2.l":{"rect":[72,112,4,2],"pin":[1,0]},"flat.side.l":{"rect":[80,112,3,1],"pin":[1,0]},"smile.side.l":{"rect":[88,112,5,2],"pin":[2,0]},"frown.side.l":{"rect":[96,112,5,2],"pin":[2,0]},"open.side.l":{"rect":[104,112,5,3],"pin":[2,0]},"o.side.l":{"rect":[112,112,5,2],"pin":[2,0]},"flat.1.s":{"rect":[120,112,3,1],"pin":[1,0]},"smile.1.s":{"rect":[128,112,5,2],"pin":[2,0]},"frown.1.s":{"rect":[136,112,5,2],"pin":[2,0]},"open.1.s":{"rect":[144,112,3,2],"pin":[1,0]},"o.1.s":{"rect":[152,112,3,2],"pin":[1,0]},"flat.2.s":{"rect":[160,112,4,1],"pin":[1,0]},"smile.2.s":{"rect":[168,112,6,2],"pin":[2,0]},"frown.2.s":{"rect":[176,112,6,2],"pin":[2,0]},"open.2.s":{"rect":[184,112,4,2],"pin":[1,0]},"o.2.s":{"rect":[192,112,4,2],"pin":[1,0]},"flat.side.s":{"rect":[200,112,3,1],"pin":[1,0]},"smile.side.s":{"rect":[208,112,5,2],"pin":[2,0]},"frown.side.s":{"rect":[216,112,5,2],"pin":[2,0]},"open.side.s":{"rect":[224,112,3,2],"pin":[1,0]},"o.side.s":{"rect":[232,112,3,2],"pin":[1,0]}}},"beak":{"layer":"front","side_at":"edge","frames":{"flat.1.l":{"rect":[0,120,3,2],"pin":[1,0]},"smile.1.l":{"rect":[8,120,3,2],"pin":[1,0]},"frown.1.l":{"rect":[16,120,3,2],"pin":[1,0]},"open.1.l":{"rect":[24,120,3,3],"pin":[1,0]},"o.1.l":{"rect":[32,120,3,3],"pin":[1,0]},"flat.2.l":{"rect":[40,120,4,2],"pin":[1,0]},"smile.2.l":{"rect":[48,120,4,2],"pin":[1,0]},"frown.2.l":{"rect":[56,120,4,2],"pin":[1,0]},"open.2.l":{"rect":[64,120,4,3],"pin":[1,0]},"o.2.l":{"rect":[72,120,4,3],"pin":[1,0]},"flat.side.l":{"rect":[80,120,2,2],"pin":[0,0]},"smile.side.l":{"rect":[88,120,2,2],"pin":[0,0]},"frown.side.l":{"rect":[96,120,2,2],"pin":[0,0]},"open.side.l":{"rect":[104,120,2,3],"pin":[0,0]},"o.side.l":{"rect":[112,120,2,3],"pin":[0,0]},"flat.1.s":{"rect":[120,120,3,2],"pin":[1,0]},"smile.1.s":{"rect":[128,120,3,2],"pin":[1,0]},"frown.1.s":{"rect":[136,120,3,2],"pin":[1,0]},"open.1.s":{"rect":[144,120,3,3],"pin":[1,0]},"o.1.s":{"rect":[152,120,3,3],"pin":[1,0]},"flat.2.s":{"rect":[160,120,4,2],"pin":[1,0]},"smile.2.s":{"rect":[168,120,4,2],"pin":[1,0]},"frown.2.s":{"rect":[176,120,4,2],"pin":[1,0]},"open.2.s":{"rect":[184,120,4,3],"pin":[1,0]},"o.2.s":{"rect":[192,120,4,3],"pin":[1,0]},"flat.side.s":{"rect":[200,120,2,2],"pin":[0,0]},"smile.side.s":{"rect":[208,120,2,2],"pin":[0,0]},"frown.side.s":{"rect":[216,120,2,2],"pin":[0,0]},"open.side.s":{"rect":[224,120,2,3],"pin":[0,0]},"o.side.s":{"rect":[232,120,2,3],"pin":[0,0]}}}}}}};
const CODE_HEX = ["8a4a1f", "bf6a2c", "dc9457", "ecc19d", "5b5f6e", "7e8491", "a9afb7", "d3d6d9", "e46d3a", "ffad5d", "ffe18d", "141b1b", "ffffff", "c4484a"];

const code = new Map();   // a palette colour -> its code (CODES' place + 1)
CODE_HEX.forEach((hex, i) => code.set(parseInt(hex, 16), i + 1));
let sheetData = null, version = 0;
const stamps = new Map(), cache = new Map();

/** Read the body parts' picture. Until it lands (or if it never does) hobs are drawn as plain blobs. */
async function loadBody(url) {
  try {
    const img = new Image();
    img.src = url;
    await img.decode();
    const c = Object.assign(document.createElement("canvas"), { width: img.width, height: img.height }), x = c.getContext("2d", { willReadFrequently: true });
    x.drawImage(img, 0, 0);
    sheetData = x.getImageData(0, 0, c.width, c.height);
    stamps.clear(); cache.clear(); version++;
  } catch (e) { console.warn("[hobsprite] the body parts would not load", e); }
}
function codes([x0, y0, w, h]) {
  const im = sheetData, out = new Uint8Array(w * h);
  if (im) for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = ((y0 + y) * im.width + x0 + x) * 4;
    if (im.data[i + 3]) out[y * w + x] = code.get((im.data[i] << 16) | (im.data[i + 1] << 8) | im.data[i + 2]) ?? 0;
  }
  return out;
}
const BLOB = { w: 1, h: 1 };
const on = () => sheetData != null;   // parts are worn only once their picture is in
const bodyPlan = (name) => (on() && BODY.plans[name ?? ""]) || BLOB;
const bodySmall = () => BODY.small;
const bodyShade = (name) => BODY.shade[name ?? ""] ?? 0;
function bodySlot(slot, value) {
  const s = BODY.slots[slot], v = s?.values[value ?? ""];
  if (!on() || !s || !v) return null;
  const { values: _, ...rest } = s, { frames: __, ...own } = v;
  return { ...rest, ...own };
}
function bodyStamp(slot, value, frame) {
  const key = `${slot}|${value}|${frame}`;
  if (!stamps.has(key)) {
    const f = BODY.slots[slot]?.values[value ?? ""]?.frames[frame];
    stamps.set(key, f ? { w: f.rect[2], h: f.rect[3], px: codes(f.rect), pin: [f.pin[0], f.pin[1]] } : null);
  }
  return stamps.get(key);
}

// ---- the sprite (petsprite.ts) ----------------------------------------------------------------------------------
const S = 24;   // an adult is 14 pixels across beside the pack's 16-pixel people
// palette slots
const INK = 1, DARK = 2, MID = 3, LIGHT = 4, SHINE = 5, PAT = 6, WHITE = 7, PALE = 8, RED = 9, TEAR = 10, WARM = 11, WARM_D = 12;   // WARM: a beak, an antenna's bob
const BAND = 13, BAND_D = 14, BLUSH = 15;   // SPEC-v4.0 §11: a bandage's cloth and its shade; a blush

/** SPEC-v4.0 §11: each mood's face, laid over every frame that does not make a face of its own (a walk, standing,
 *  breathing; not a laugh, a startle, a blink or sleep): its eyes, its mouth, its brows, and a touch more. */
const MOODS = {
  happy: { eyes: "happy", mouth: "smile" },
  grumpy: { eyes: "half", mouth: "frown", brow: "low" },
  sad: { eyes: "sad", mouth: "frown", brow: "worried", look: 1 },
  afraid: { eyes: "wide", mouth: "frown", brow: "worried", sweat: true },
  angry: { eyes: "open", mouth: "frown", brow: "cross", blush: true },
  proud: { eyes: "half", mouth: "smile", glint: true },
  ashamed: { eyes: "sad", mouth: "flat", brow: "worried", look: 1, blush: true },
  lonely: { eyes: "sad", mouth: "flat", brow: "worried" },
  excited: { eyes: "open", mouth: "open", glint: true },
};

/** Width of the body's colour in pixels (the outline adds one each side); `soft`: how far a young body is pulled
 *  toward round and squat; `face`: how far down the body the eyes sit; `stoop`: an elder's. */
const STAGES = {
  hatchling: { w: 7, soft: 0.5, face: 0.5, stoop: 0, slow: 1 },
  child: { w: 9, soft: 0.25, face: 0.44, stoop: 0, slow: 1 },
  youngling: { w: 10, soft: 0.1, face: 0.4, stoop: 0, slow: 1 },
  adult: { w: 12, soft: 0, face: 0.36, stoop: 0, slow: 1 },
  elder: { w: 12, soft: 0, face: 0.36, stoop: 1, slow: 0.75 },
};

// A pose (one frame): face down|up|left|right; dy lifted off the floor; dh, dw taller, wider (dw each side); lean the
// top pushed sideways; look eyes lowered; feet each foot's sideways step, or 9 for lifted; arms raised by so many
// pixels; paws 1 or 2, both paws out and busy; sit; curl; tear; brow, blush, sweat, glint (a mood's touches); band.

const at = (x, y) => (x < 0 || y < 0 || x >= S || y >= S ? -1 : y * S + x);
const has = (b, x, y) => { const k = at(x, y); return k >= 0 && b[k] !== 0; };
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

function hsl(h, s, l) {
  h = ((h % 360) + 360) % 360; s = clamp(s, 0, 1); l = clamp(l, 0, 1);
  const a = s * Math.min(l, 1 - l), f = (n) => { const k = (n + h / 30) % 12; return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))); };
  return [f(0), f(8), f(4)];
}
/** A hue moved `by` degrees toward another, the short way round: shadows lean blue, lights lean yellow, as the pack's do. */
function toward(h, target, by) {
  const d = ((target - h + 540) % 360) - 180;
  return h + Math.sign(d) * Math.min(Math.abs(d), by);
}

function palette(g, grey, egg = false, sick = false) {
  const h = sick ? toward(g.hue, 85, 50) : g.hue, s = (0.16 + 0.56 * g.saturation) * (1 - 0.6 * grey) * (sick ? 0.45 : 1);   // SPEC-v4.0 §11: sick, pale and greenish
  const l = (sick ? 0.08 : 0) + 0.55 + 0.05 * Math.cos(((h - 250) * Math.PI) / 180) + 0.06 * grey + bodyShade(g.shade);      // blues a touch lighter, yellows darker; its coat's own shade
  const ink = [0x14, 0x1b, 0x1b], white = [0xf3, 0xf7, 0xf2], red = [0xc4, 0x48, 0x4a], tear = [0x8f, 0xd6, 0xf2], warm = [0xff, 0xad, 0x5d], warmD = [0xe4, 0x6d, 0x3a];
  const band = [0xf6, 0xf0, 0xdc], bandD = [0xc9, 0xbc, 0x9c], blush = [0xe8, 0x7a, 0x8a];
  if (egg) return [[0, 0, 0], ink, hsl(toward(h, 260, 10), s * 0.6, 0.67), hsl(h, s * 0.6, 0.81), hsl(h, s * 0.5, 0.89), white, hsl(h, s * 0.85, 0.63), white, white, red, tear, warm, warmD, band, bandD, blush];
  return [[0, 0, 0], ink, hsl(toward(h, 260, 14), s * 0.92, l - 0.16), hsl(h, s, l), hsl(toward(h, 55, 10), s, l + 0.13), hsl(toward(h, 55, 14), s * 0.5, 0.9),
    hsl(toward(h, 260, 20), s * 0.85, Math.max(0.14, l - 0.29)), white, hsl(h, s * 0.4, Math.min(0.88, l + 0.24)), red, tear, warm, warmD, band, bandD, blush];
}

/** The body: a box with rounded corners (roundness sets how round), flatter underneath so it sits. With `egg`, an
 *  egg shape instead, widest that fraction of the way down (0.58 an egg, 0.75 a mound). */
function blob(b, x0, bot, w, h, round, lean, egg = 0) {
  const r = clamp((Math.min(w, h) / 2) * round, Math.min(2, Math.min(w, h) / 2), Math.min(w, h) / 2), rb = Math.max(Math.min(1.5, r), r * 0.6);
  for (let j = 0; j < h; j++) {
    const py = j + 0.5 - h / 2, rr = py > 0 ? rb : r, shift = h > 1 ? Math.round((lean * (h - 1 - j)) / (h - 1)) : 0;
    for (let i = 0; i < w; i++) {
      const px = i + 0.5 - w / 2;
      let inside;
      if (egg) {
        const cy = j + 0.5 - h * egg, ry = cy < 0 ? h * egg : h * (1 - egg);
        inside = (px / (w / 2)) ** 2 + (cy / ry) ** 2 <= 1;
      } else {
        const qx = Math.max(Math.abs(px) - (w / 2 - rr), 0), qy = Math.max(Math.abs(py) - (h / 2 - rr), 0);
        inside = qx * qx + qy * qy <= rr * rr;
      }
      const k = at(x0 + i + shift, bot - h + 1 + j);
      if (inside && k >= 0) b[k] = MID;
    }
  }
}

/** Light from the upper left: a light crown, a dark underside and right rim. Works from the shape alone. */
function shade(b) {
  let x1 = S, x2 = -1, y1 = S, y2 = -1;
  for (let k = 0; k < S * S; k++) if (b[k]) { const x = k % S, y = (k / S) | 0; x1 = Math.min(x1, x); x2 = Math.max(x2, x); y1 = Math.min(y1, y); y2 = Math.max(y2, y); }
  for (let y = y1; y <= y2; y++) for (let x = x1; x <= x2; x++) {
    if (!has(b, x, y)) continue;
    const u = (x - x1) / Math.max(1, x2 - x1), v = (y - y1) / Math.max(1, y2 - y1), d = u * 0.6 + v;
    const under = !has(b, x, y + 1), right = !has(b, x + 1, y), over = !has(b, x, y - 1), left = !has(b, x - 1, y);
    b[at(x, y)] = under || (right && v > 0.3) || d > 1.25 ? DARK : d < 0.45 || ((over || left) && u + v < 0.8) ? LIGHT : MID;
  }
  return [x1, y1, x2, y2];
}

/** The same pseudo-random numbers for every pet, so relatives' speckles fall in the same places. */
function fixedRandom(seed) {
  return () => ((seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296);
}
const PATCHES = [[0.82, 0.16], [0.14, 0.72], [0.7, 0.86], [0.2, 0.08]];   // where patches sit, as fractions of the body

/** The pattern's pixels as [column, row] within a body of w x h colour pixels, seen from `view` (0 front, 2 back, -1/1 side).
 *  SPEC-v3.5 §2.1: the five patterns and what two of them give together (bodies.json), each made of the same few marks. */
function patternCells(g, w, h, view) {
  const d = g.pattern_density, back = view === 2, name = g.pattern === "speckle" ? "spots" : g.pattern === "stripe" ? "stripes" : g.pattern;
  const spots = (from = 0) => {                                    // `from`: only so far down the body and below
    const out = [], rnd = fixedRandom(7), n = Math.max(2, Math.round(((3 + d * 12) * w * h) / 150));
    for (let i = 0; i < n; i++) {
      const x = Math.floor(rnd() * w), y = Math.floor(h * from + rnd() * h * (1 - from));
      out.push([x, y]);
      if (i % 3 === 0 && w > 8) out.push([x + 1, y]);
    }
    return out;
  };
  const stripes = (keep = () => true) => {
    const out = [], n = Math.min(2 + Math.round(d * 4), Math.floor(h / 2.5));
    for (let k = 0; k < n; k++) {
      const y = Math.round(((k + 0.5) * h) / n - 0.5);
      for (let x = 0; x < w; x++) if (keep(x, k, y)) out.push([x, y]);   // right across; the face is kept clear by the caller
    }
    return out;
  };
  const patch = (keep = () => true) => {
    const out = [], r = Math.max(1.3, w * 0.24);
    for (const [u, v] of PATCHES.slice(0, 1 + Math.round(d * 3)))
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if ((x + 0.5 - u * w) ** 2 + (y + 0.5 - v * h) ** 2 <= r * r && keep(x, y)) out.push([x, y]);
    return out;
  };
  const fade = () => {                                             // darker toward its foot: dithered, then whole
    const out = [];
    for (let y = Math.round(h * 0.5); y < h; y++) for (let x = 0; x < w; x++) if (y >= h * 0.76 || (x + y) % 2 === 0) out.push([x, y]);
    return out;
  };
  const made = {
    spots: () => spots(), stripes: () => stripes(), patch: () => patch(), gradient: fade,
    "broken stripes": () => stripes((x, k) => (x + k) % 3 !== 2), "faded patch": () => patch((x, y) => (x + y) % 2 === 0), "dappled patch": () => [...patch(), ...spots()],
    "banded gradient": () => stripes((_x, _k, y) => y >= h * 0.45), "speckled fade": () => [...spots(0.45), ...spots(0.7)], "striped patch": () => patch((_x, y) => y % 2 === 0),
  };
  const out = made[name]?.() ?? [];
  return back ? out.map(([x, y]) => [w - 1 - x, y]) : out;
}

/** A small part stuck on: `c` in a w x h box with ink round it. Soft: the ink only goes where nothing is drawn yet,
 *  so the part reads as growing out of the body. */
function nub(m, x, y, w, h, c, hard = false) {
  for (let j = -1; j <= h; j++) for (let i = -1; i <= w; i++) {
    const edge = +(i < 0 || i >= w) + +(j < 0 || j >= h), k = at(x + i, y + j);
    if (edge === 2 || k < 0) continue;
    if (!edge) m[k] = c;
    else if (hard || m[k] === 0) m[k] = INK;
  }
}

/** The palette slot each colour of a body part's picture is painted in (parts.ts, CODES). */
const PART = [0, DARK, MID, LIGHT, SHINE, PAT, PAT, PALE, PALE, WARM_D, WARM, WARM, INK, WHITE, RED];
/** A part's picture set down with its pin on (x, y). `flip`: mirrored. `behind`: only where the body is not (it grows
 *  out of it). `hard`: its line is drawn over the body too. `bare`: no line. `skip`: without its first rows (a leg
 *  lifted). `up`: its top row carried that many rows higher, to meet a rounded body. `on`: only on this body. */
function stamp(m, s, x, y, o = {}) {
  if (!s) return;
  const put = [], skip = o.skip ?? 0, px = o.flip ? s.w - 1 - s.pin[0] : s.pin[0];
  for (let j = -(o.up ?? 0); j < s.h - skip; j++) for (let i = 0; i < s.w; i++) {
    const c = s.px[(j < 0 ? skip : j + skip) * s.w + (o.flip ? s.w - 1 - i : i)], k = at(x - px + i, y - s.pin[1] + j);
    if (!c || k < 0 || (o.behind && o.behind[k]) || (o.on && !o.on[k])) continue;
    m[k] = PART[c];
    put.push(k);
  }
  if (o.bare || o.on) return;
  const mine = new Set(put);
  for (const k of put) for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    const n = at((k % S) + i, ((k / S) | 0) + j);
    if (n >= 0 && !mine.has(n) && (m[n] === 0 || (o.hard && !(o.behind && o.behind[n])))) m[n] = INK;
  }
}

function drawPet(g, stage, p) {
  const st = STAGES[stage] ?? STAGES.hatchling, m = new Uint8Array(S * S), b = new Uint8Array(S * S);
  const face = p.face ?? "down", side = face === "left" ? -1 : face === "right" ? 1 : 0, back = face === "up", view = back ? 2 : side;
  const stretch = 1 + (g.stretch - 1) * (1 - st.soft), round0 = g.roundness + (1 - g.roundness) * st.soft;
  const curl = !!p.curl;
  // SPEC-v3.5 §2: the body's plan and what it wears, each from the parts library. A genome from before parts has
  // none of these (one blob, feet and arms by its `limbs`) and is drawn pixel for pixel as it always was.
  const old = g.feet === undefined, w0 = clamp(Math.round(st.w * (g.size ?? 1)), 5, 14), sz = w0 < bodySmall() ? "s" : "l", plan = bodyPlan(g.plan);
  const fr = `${back ? "back" : side ? "side" : "front"}.${sz}`;
  const worn = (slot, value) => (bodySlot(slot, value) ? { ...bodySlot(slot, value), at: (frame = fr) => bodyStamp(slot, value, frame) } : null);
  const ears = worn("ears", g.ears), crown = worn("head", g.head), tail = worn("tail", g.tail), whisk = worn("whiskers", g.whiskers), foot = old ? null : worn("feet", g.feet), lips = worn("mouth", g.mouth);
  const footH = foot?.at(`front.${sz}`)?.h ?? 1, headroom = Math.max(0, ...[ears, crown].map((x) => x?.at(`front.${sz}`)?.pin[1] ?? 0));   // the rows its feet take under it, and what it wears above it
  const like = (n) => n + ((n - w0) & 1);                 // every width as odd or even as the first, so all of it stands on one middle line
  const W0 = like(clamp(Math.round(w0 * plan.w), 3, 16)), HW0 = plan.head ? like(clamp(Math.round(w0 * plan.head.w), 4, 14)) : 0;
  const hh = plan.head ? Math.max(4, Math.round(HW0 * plan.head.tall)) : 0, lap = plan.head ? plan.overlap ?? 1 : 0;
  const h0 = clamp(Math.round((Math.max(5, Math.round(w0 * (0.3 + 0.7 * stretch))) - st.stoop) * plan.h), plan.head ? 3 : 3, Math.max(3, S - 3 - footH - headroom - (hh - lap)));
  const two = !!plan.head && !curl, wide = Math.max(W0, HW0), tall = h0 + (plan.head ? hh - lap : 0);        // the whole of it, standing still
  const fw = Math.min(w0, plan.head ? HW0 : W0), fh = plan.head ? hh : h0;                                    // what the face is laid out on
  const add = curl ? Math.max(1, Math.round(wide * 0.14)) : w0 < 9 ? 0 : (p.dw ?? 0);                         // a hatchling is too small to spread
  const w = wide + 2 * add;
  const bh = curl ? Math.max(5, Math.round(w * 0.56)) + (p.dh ?? 0) : Math.max(3, h0 + (p.dh ?? 0)), h = bh + (two ? hh - lap : 0);
  const feet = curl || p.sit ? 0 : old ? Math.min(g.limbs, 2) : 2, arms = curl ? 0 : p.paws ? 2 : old ? clamp(g.limbs - 2, 0, 2) : 0;   // busy paws come out even of an armless body
  const lift = feet ? (foot ? footH : 1) : 0;
  const dy = clamp(p.dy ?? 0, 0, Math.max(0, S - 2 - lift - h - 1 - headroom));
  const bot = S - 2 - lift - dy, top = bot - h + 1, x0 = ((S - w) >> 1) + (p.dx ?? 0);
  const lean = w0 < 9 ? 0 : clamp((p.lean ?? 0) + side * st.stoop, -2, 2);                 // a hatchling is too small to lean and keep its shape
  const shift = (y) => (h > 1 ? Math.round((lean * (bot - y)) / (h - 1)) : 0);      // how far a row is pushed over
  const mx = (x) => (back ? 2 * x0 + w - 1 - x : x);                                 // seen from behind, left is right
  const hx = x0 + ((w - HW0 - 2 * add) >> 1), hw = two ? HW0 + 2 * add : w, bx = x0 + ((w - W0 - 2 * add) >> 1), bw = two ? W0 + 2 * add : w;   // the head and the body under it, as posed
  const hl = two ? hx : x0, bl = two ? bx : x0;

  const raw = new Uint8Array(S * S);
  if (two) { blob(raw, hx, top + hh - 1, hw, hh, Math.max(round0, plan.head.round ?? 0), 0); blob(raw, bx, bot, bw, bh, round0, 0); }
  else blob(raw, x0, bot, w, h, round0, 0, curl ? 0.75 : 0);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (raw[y * S + x]) { const k = at(x + shift(y), y); if (k >= 0) b[k] = MID; }
  const edge = (y, dir) => { for (let x = dir < 0 ? 0 : S - 1; x >= 0 && x < S; x -= dir) if (has(b, x, y)) return x; return dir < 0 ? x0 : x0 + w - 1; };
  if (g.fur === "thick") {                                         // thick fur: a ragged edge, a tuft every other row
    const tufts = [];
    for (let y = top + 1; y < bot; y += 2) for (const dir of [-1, 1]) tufts.push(at(edge(y, dir) + dir, y));
    for (const k of tufts) if (k >= 0) b[k] = MID;
  }

  if (g.marks.some((k) => k.includes("notch"))) {                // a nick out of the top edge
    const nx = mx(x0 + Math.round(w * 0.68)), step = back ? -1 : 1;
    for (const [x, deep] of [[nx, 2], [nx + step, 1]]) for (let y = top, n = 0; y <= bot && n < deep; y++) { const k = at(x + shift(y), y); if (k >= 0 && b[k]) { b[k] = 0; n++; } else if (n) break; }
  }
  const box = shade(b);
  const set = (x, y, c, row = y) => { const k = at(x + shift(row), y); if (k >= 0 && b[k]) b[k] = c; };   // only ever on the body; `row`: lean as that row leans, so an eye stays square

  // where the face is, so the pattern keeps off it
  const es = g.eye_size;
  let ew = clamp(Math.round(0.7 + es * 2.3), 1, 3);
  const eh = Math.min(clamp(Math.round(1.5 + es * 2.5), 2, 4), Math.max(1, Math.floor(fh * 0.36)));
  const gapMin = fw % 2 ? 1 : 2;
  let gap = Math.round(fw * (0.2 + 0.58 * g.eye_spacing) - ew);
  if ((fw - gap) % 2) gap += 1;
  while (ew > 1 && gapMin + 2 * ew > fw - (fw > 7 ? 2 : 0)) ew--;
  gap = clamp(gap, gapMin, Math.max(gapMin, fw - 2 - 2 * ew));
  const xc = x0 + (w - fw) / 2, xp = x0 + (w - wide) / 2;        // the unwidened face's left edge (the face does not stretch), and the whole body's
  const turn = side * Math.round(fw / 4) - (curl ? Math.max(1, Math.round(fw * 0.15)) : 0);
  const fbot = two ? top + hh - 1 : bot;                         // the foot of what the face is on
  const ey = curl ? Math.max(top + 1, bot - 2 - Math.min(eh, 2)) : clamp(top + Math.round(fh * st.face - eh / 2) + (p.look ?? 0), top + 1, Math.max(top + 1, fbot - eh - 1));
  const eyeH = curl ? 2 : eh;
  const eyesAt = [xc + (fw - gap) / 2 - ew + turn, xc + (fw + gap) / 2 + turn];
  const cl = xc + ((fw - 1) >> 1) + turn, cr = xc + (fw >> 1) + turn;    // the middle column(s) of the face
  const my = Math.min(ey + eyeH + (fh - (ey - top) - eyeH >= 5 ? 1 : 0), fbot - 1);

  for (const [px, py] of patternCells(g, wide, tall, view)) {
    const x = xp + px, y = top + py;
    if (!back && x >= eyesAt[0] - 1 && x <= eyesAt[1] + ew && y >= ey - 1 && y <= my + 1) continue;
    set(x, y, PAT);
  }
  if (g.marks.some((k) => k.includes("patch"))) {                // faded where the sun fell: a pale place low on one side
    const cx = mx(xp + Math.round(wide * 0.74)), cy = top + Math.round(tall * 0.7), r = Math.max(1.2, wide * 0.2);
    for (let y = -3; y <= 3; y++) for (let x = -3; x <= 3; x++) if (x * x + y * y <= r * r) set(cx + x, cy + y, PALE);
  }
  if (g.marks.some((k) => k.includes("streak"))) for (let i = 0; i < Math.max(2, Math.round(tall * 0.35)); i++) set(mx(xp + Math.round(wide * 0.22) + (i >> 1)), top + 1 + i, PALE);
  if (g.marks.some((k) => k.includes("scar"))) for (let i = 0; i < 3; i++) set(mx(xp + 1 + i), bot - 2 - i, RED);

  // SPEC-v4.0 §11: hurt: a bandage round its head (on every side of it) and/or a plaster on its body
  let knot = -1;
  if ((p.band ?? 0) & 2) {
    const rows = ey - 2 > top + 1 ? 2 : 1, y0 = Math.max(top + 1, Math.min(ey - 1 - rows, top + 2));
    for (let y = y0; y < y0 + rows; y++) for (let x = 0; x < S; x++) { const k = at(x, y); if (k >= 0 && b[k]) b[k] = y === y0 + rows - 1 && rows > 1 ? BAND_D : x % 4 === 1 ? BAND_D : BAND; }
    knot = y0;
  }
  if ((p.band ?? 0) & 1 && !back && !curl) {   // a plaster, crossed, low on the side away from its face
    const px = side < 0 ? xp + wide - 4 : xp + 1, py = Math.min(bot - 3, my + 2);
    for (const [i, j, c] of [[0, 0, BAND], [1, 0, BAND_D], [2, 0, BAND], [1, 1, BAND], [1, -1, BAND]]) set(px + i, py + j, c);
  }

  if (!back) {
    const eyes = p.eyes ?? "open", lo = hl + (hw > 7 ? 1 : 0), hi = hl + hw - 1 - (hw > 7 ? 1 : 0);
    eyesAt.forEach((ex0, n) => {
      const out = n ? 1 : -1, inner = n ? ex0 : ex0 + ew - 1;                       // which way is outward; the column nearest the nose
      const xa = Math.max(ex0, lo), xb = Math.min(ex0 + ew - 1, hi);
      if (xb - xa + 1 < Math.max(1, ew - 1)) return;                                // turned out of sight
      const mid = ey + (eyeH >> 1), dot = (x, y, c) => set(x, y, c, mid);
      if (eyes === "open") {
        for (let y = ey; y < ey + eyeH; y++) for (let x = xa; x <= xb; x++) dot(x, y, INK);
        if (xb > xa) dot(xa, ey, WHITE);
      } else if (eyes === "half" || eyes === "sad") {                                // the lid half down: only the lower half shows
        const from = ey + ((eyeH + 1) >> 1);
        for (let y = from; y < ey + eyeH; y++) for (let x = xa; x <= xb; x++) dot(x, y, INK);
        if (eyes === "sad") dot(inner, from - 1, INK);                               // and the inner corner drawn up
      } else if (eyes === "shut" || eyes === "sleep") {
        for (let x = Math.min(xa, inner + out); x <= Math.max(xb, inner + out); x++) dot(x, mid, INK);
        if (eyes === "sleep") dot(inner + out * Math.max(2, ew), mid - 1, INK);       // a lash turned up at the outer end
      } else if (eyes === "happy") {                                                 // a little caret
        const c = ew === 2 ? (n ? ex0 + 1 : ex0) : ex0 + (ew >> 1);
        dot(c, mid - 1, INK); dot(c - 1, mid, INK); dot(c + 1, mid, INK);
      } else if (eyes === "wide") {                                                  // white all round a small pupil
        const x1 = n ? xa : xa - 1, x2 = n ? xb + 1 : xb;
        for (let y = ey - 1; y < ey + eyeH; y++) for (let x = Math.max(x1, lo); x <= Math.min(x2, hi); x++) dot(x, y, WHITE);
        dot(inner, mid, INK);
        if (eyeH > 2) dot(inner, mid - 1, INK);
      } else if (eyes === "x") {
        const c = n ? ex0 + (ew >> 1) : ex0 + ((ew - 1) >> 1);
        if (fw >= 9 && gap >= 2) for (const [x, y] of [[-1, -1], [1, -1], [0, 0], [-1, 1], [1, 1]]) dot(c + x, mid + y, INK);
        else for (let x = xa; x <= Math.max(xb, xa + 1); x++) dot(x, mid, INK);
      }
      if (p.tear && n === 0) dot(xa, Math.min(ey + eyeH + p.tear - 1, bot - 1), TEAR);
      // SPEC-v4.0 §11: brows (cross: down to the nose; low: flat and heavy; worried: up at the nose), a blush, a glint
      // (a row clear between brow and eye, and each slant ending beside the eye, not on it, so the eye keeps its shape)
      const by = eyes === "wide" ? ey - 3 : ey - 2, edgeX = inner + out * ew;
      if (p.brow && eyes !== "shut" && eyes !== "sleep" && knot < 0) {
        if (p.brow === "low") for (let i = 0; i < ew; i++) dot(inner + out * i, eyes === "half" || eyes === "sad" ? ey : ey - 1, INK);
        else { for (let i = 0; i < ew; i++) dot(inner + out * i, by, INK); dot(p.brow === "cross" ? inner - out : inner + out * ew, by + 1, INK); }
      }
      if (p.blush) { dot(n ? edgeX : edgeX, Math.min(ey + eyeH, fbot - 1), BLUSH); if (ew > 1) dot(edgeX - out, Math.min(ey + eyeH, fbot - 1), BLUSH); }
      if (p.glint && eyes === "open" && xb > xa) dot(xb, ey + eyeH - 1, WHITE);
      else if (p.glint && eyes === "open") dot(xa, ey, WHITE);
    });
    const mouth = curl ? "none" : (p.mouth ?? "flat"), ml = side > 0 ? cr : cl, mr = side < 0 ? cl : cr;   // in profile the mouth is one pixel
    if (lips && mouth !== "none") {                                // the mouth its genome gives it, doing what the face does
      if (!(side && lips.side_at)) stamp(b, lips.at(`${mouth}.${side ? "side" : ml === mr ? 1 : 2}.${sz}`), ml + shift(my), my, { on: b });
    }
    else if (mouth === "flat") for (let x = ml; x <= mr; x++) set(x, my, INK, my);
    else if (mouth === "smile") { set(ml - 1, my, INK, my); set(mr + 1, my, INK, my); for (let x = ml; x <= mr; x++) set(x, my + 1, INK, my); }
    else if (mouth === "frown") { set(ml - 1, my + 1, INK, my); set(mr + 1, my + 1, INK, my); for (let x = ml; x <= mr; x++) set(x, my, INK, my); }
    else if (mouth === "open" || mouth === "o") {
      const a = ml - (ml === mr && fw >= 9 ? 1 : 0), z = mr + (ml === mr && fw >= 9 ? 1 : 0);
      for (let x = a; x <= z; x++) { set(x, my, INK, my); set(x, my + 1, mouth === "open" ? RED : INK, my); }
      if (mouth === "open" && fw >= 9) for (let x = a; x <= z; x++) set(x, my + 2, INK, my);
    }
  }
  // a glint on the crown
  const sx = box[0] + Math.round((box[2] - box[0]) * 0.24), sy = box[1] + Math.max(1, Math.round((box[3] - box[1]) * 0.12));
  for (let i = 0; i < (w0 >= 10 ? 2 : 1); i++) { const k = at(sx + i, sy); if (k >= 0 && (b[k] === LIGHT || b[k] === MID)) b[k] = SHINE; }

  if (curl && w0 >= 9) {                                         // its tail wrapped round in front of it
    const xs = x0 + Math.round(w * 0.42);
    for (let x = xs; x < x0 + w; x++) { set(x, bot - 1, INK); set(x, bot, x < xs + 2 ? LIGHT : MID); }
    set(xs - 1, bot, INK);
  }

  // the body goes down first, inked all round; then what sticks out of it
  for (let k = 0; k < S * S; k++) if (b[k]) {
    m[k] = b[k];
    const x = k % S, y = (k / S) | 0;
    for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = at(x + i, y + j); if (n >= 0 && !b[n]) m[n] = INK; }
  }

  // SPEC-v4.0 §11: a bead of sweat by its head (afraid); the bandage's knot, out at its side
  const stick = (x, y, c) => { const k = at(x, y); if (k < 0 || b[k]) return; m[k] = c; for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const q = at(x + i, y + j); if (q >= 0 && !m[q]) m[q] = INK; } };
  if (p.sweat && !back) { const sx2 = edge(ey, side < 0 ? -1 : 1) + (side < 0 ? -2 : 2); stick(sx2, ey - 1, TEAR); stick(sx2, ey, TEAR); }
  if (knot >= 0) { const kx = edge(knot, side > 0 ? -1 : 1) + (side > 0 ? -1 : 1), d = side > 0 ? -1 : 1; stick(kx, knot, BAND); stick(kx + d, knot + 1, BAND_D); stick(kx + d, knot - 1, BAND); }

  // what it wears on its head: one each side of the middle of the face (or one, turned, in profile), standing on the body's own top edge
  const topAt = (x) => { for (let y = 0; y < S; y++) if (has(b, x, y)) return y; return -1; };
  const ml0 = cl - (side ? turn : 0) + shift(top), mr0 = cr - (side ? turn : 0) + shift(top);
  for (const part of [crown, ears]) {
    if (!part) continue;
    const s = part.at(), half = Math.max(1, Math.round(hw * (part.spread ?? 0.25)));
    const cols = side ? [[side > 0 ? ml0 - 1 : mr0 + 1, side < 0]] : part.pair ? [[Math.max(ml0 - half, hl + shift(top)), false], [Math.min(mr0 + half, hl + hw - 1 + shift(top)), true]] : [[ml0, false]];
    for (const [x, flip] of cols) if (topAt(x) >= 0) stamp(m, s, x, topAt(x), { flip, behind: b });
  }
  if (lips?.side_at && side && !curl && (p.mouth ?? "flat") !== "none") stamp(m, lips.at(`${p.mouth ?? "flat"}.side.${sz}`), edge(my, side) + side, my, { flip: side < 0, bare: true });   // a beak, in profile, stands out of the face
  if (whisk && !back && !curl) for (const dir of side ? [side] : [-1, 1]) stamp(m, whisk.at(`front.${sz}`), edge(my, dir) + dir, my, { flip: dir > 0, bare: true });

  if (feet) {
    const a = Math.max(1, Math.round(W0 * 0.17)), fx0 = bl + add, where = feet === 1 ? [fx0 + (W0 >> 1) - 1] : [fx0 + a, fx0 + W0 - a - 2];
    where.forEach((fx, n) => {
      const step = (p.feet ?? [0, 0])[feet === 1 ? 0 : n], s = foot?.at(`${side ? "side" : "front"}.${sz}`);
      if (s) {                                                     // the feet its genome gives it; a long leg lifted is drawn up, not gone
        if (step === 9 && s.h < 3) return;
        const sx = fx + (step === 9 ? 0 : step), flip = side ? side < 0 : n === 1;
        let up = 0;
        while (up < 2 && !has(b, sx, bot - up) && !has(b, sx + 1, bot - up)) up++;
        stamp(m, s, sx + (flip ? 1 : 0), bot + 1, { flip, skip: step === 9 ? 1 : 0, up });
        return;
      }
      if (step === 9) return;
      for (let y = bot; y > bot - 3; y--) if (has(b, fx + step, y) || has(b, fx + step + 1, y)) { nub(m, fx + step, y + 1, 2, bot + 1 - y, DARK); break; }
    });
  }
  if (p.sit && (!old || g.limbs)) {                              // sitting: its feet out in front of it
    const a = Math.max(1, Math.round(W0 * 0.17)), fx0 = bl + add;
    for (const fx of old && g.limbs === 1 ? [fx0 + (W0 >> 1) - 1] : [fx0 + a, fx0 + W0 - a - 2]) nub(m, fx, bot, 2, 1, DARK, true);
  }
  const ay = two ? clamp(bot - bh + 1 + Math.round(bh * 0.4) - (p.arms ?? 0), top + 1, bot - 1) : clamp(top + Math.round(h * 0.55) - (p.arms ?? 0), top + 1, bot - 1), aw = w0 >= 10 ? 2 : 1, ah = (p.arms ?? 0) > 0 ? 3 : 2;
  const ty = Math.max(top + 1, bot - 2);
  if (side) {
    if (arms > (side > 0 ? 0 : 1)) { const ax = x0 + (w >> 1) - 1 + shift(ay) - ((p.arms ?? 0) ? side : 0); nub(m, ax, ay, 2, 2, DARK); for (const i of [0, 1]) { const k = at(ax + i, ay + 2); if (k >= 0) m[k] = INK; } }   // the arm on the side we can see
    if (!tail) { const tx = edge(ty, -side); nub(m, tx - side - (side < 0 ? 0 : aw - 1), ty, aw, 2, LIGHT); }                 // a tuft of tail behind
  } else {
    for (let n = 0; n < arms; n++) {
      const left = (n === 0) !== back, y = p.paws ? clamp(ay + (p.paws === n + 1 ? -2 : 1), top + 1, bot - 1) : ay, x = edge(y, left ? -1 : 1);
      nub(m, left ? x - aw : x + 1, y, aw, ah, DARK);
    }
    if (back && !tail) { const tx = xc + (fw >> 1) - 1; for (const [i, j] of [[0, 0], [1, 0], [0, -1], [1, -1]]) { const k = at(tx + i, bot + j); if (k >= 0 && b[k]) m[k] = LIGHT; } }
  }
  // the tail its genome gives it: out to one side from in front, behind it in profile, on its back from behind; asleep it is wrapped round
  if (tail && !curl) {
    if (back) stamp(m, tail.at(), bl + (bw >> 1) - 1 + shift(bot), bot, { hard: true });
    else { const dir = side ? -side : 1; stamp(m, tail.at(`front.${sz}`), edge(ty, dir), ty, { flip: dir < 0, behind: b }); }
  }
  return m;
}

function drawEgg(g, rock) {
  const m = new Uint8Array(S * S), b = new Uint8Array(S * S), w = 10, h = 12, x0 = (S - w) >> 1, bot = S - 2;
  blob(b, x0, bot, w, h, 1, rock, 0.58);
  shade(b);
  for (const [px, py] of patternCells(g, w, h, 2)) { const y = bot - h + 1 + py, k = at(x0 + px + Math.round((rock * (bot - y)) / (h - 1)), y); if (k >= 0 && b[k]) b[k] = PAT; }
  for (let k = 0; k < S * S; k++) if (b[k]) {
    m[k] = b[k];
    for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = at((k % S) + i, ((k / S) | 0) + j); if (n >= 0 && !b[n]) m[n] = INK; }
  }
  const k = at(x0 + 3 + rock, bot - h + 3);
  if (m[k] !== PAT) m[k] = SHINE;
  return m;
}

/** Dead: tipped over onto its side if it is tall, onto its back if it is squat; resting on the floor, centred. */
function lying(src, onBack) {
  const t = new Uint8Array(S * S), out = new Uint8Array(S * S);
  let x1 = S, x2 = -1, y2 = -1;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (src[y * S + x]) {
    const nx = onBack ? x : S - 1 - y, ny = onBack ? S - 1 - y : x;
    t[ny * S + nx] = src[y * S + x]; x1 = Math.min(x1, nx); x2 = Math.max(x2, nx); y2 = Math.max(y2, ny);
  }
  const dx = ((S - (x2 - x1 + 1)) >> 1) - x1, dy = S - 1 - y2;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const k = at(x + dx, y + dy); if (t[y * S + x] && k >= 0) out[k] = t[y * S + x]; }
  return out;
}

function toCanvas(m, pal) {
  const c = document.createElement("canvas");
  c.width = c.height = S;
  const x = c.getContext("2d"), img = x.createImageData(S, S);
  for (let k = 0; k < S * S; k++) if (m[k]) { const [r, g, b] = pal[m[k]]; img.data.set([r, g, b, 255], k * 4); }
  x.putImageData(img, 0, 0);
  return c;
}

function build(g, stage, grey, look) {
  const pal = palette(g, grey, false, look.sick), st = STAGES[stage] ?? STAGES.hatchling, made = new Map(), face = MOODS[look.mood];
  const f = (p0 = {}) => {                                  // the same pose is the same canvas
    // SPEC-v4.0 §11: the mood's face where the frame makes none of its own; the bandage on every frame
    const eyesOwn = p0.eyes != null && p0.eyes !== "open", mouthOwn = p0.mouth != null && p0.mouth !== "flat", p = { ...p0, band: look.hurt || undefined };
    if (face && !p0.curl && !(eyesOwn && mouthOwn)) Object.assign(p, mouthOwn ? {} : { mouth: face.mouth ?? p0.mouth }, eyesOwn ? {} : { eyes: face.eyes ?? p0.eyes, brow: face.brow, blush: face.blush, sweat: face.sweat, glint: face.glint, look: (p0.look ?? 0) + (face.look ?? 0) });
    const key = JSON.stringify(p);
    let c = made.get(key);
    if (!c) made.set(key, (c = toCanvas(drawPet(g, stage, p), pal)));
    return c;
  };
  const amp = g.wobble < 0.34 ? 0 : g.wobble < 0.67 ? 1 : 2;     // wobble: how much it moves when it breathes and walks
  const sway = amp ? 1 : 0, wide = amp === 2 ? 1 : 0, steps = g.feet !== undefined || g.limbs >= 2;   // (every body with the new feet has two to step with)
  const walk = (face) => {
    const side = face === "left" ? -1 : face === "right" ? 1 : 0, lean = side;
    if (!steps) return [                                         // no two feet to step with: it hops
      f({ face, dh: -1, dw: wide, lean }), f({ face, dy: 1, dh: 1, lean: lean * 2 || 0 }), f({ face, dy: 2 + sway, lean }), f({ face, dy: 1, lean }),
    ];
    // SPEC-v4.0 §11: a limp: on its bad leg it sinks and leans over (the frame lingers: see fps)
    if (look.limp) return side
      ? [f({ face, feet: [-1, 1], lean }), f({ face, feet: side < 0 ? [1, 9] : [9, -1], lean, dh: 1 }), f({ face, feet: [0, 0], lean: lean * 2, dh: -2 }), f({ face, feet: [0, 0], lean: lean * 2, dh: -2 })]
      : [f({ face }), f({ face, feet: [9, 0], dh: 1 }), f({ face, dh: -2, lean: 2 }), f({ face, dh: -2, lean: 2 })];
    return side
      ? [f({ face, feet: [-1, 1], lean, dh: -wide }), f({ face, feet: side < 0 ? [1, 9] : [9, -1], lean, dh: 1 }), f({ face, feet: [-1, 1], lean, dh: -wide, arms: 1 }), f({ face, feet: side < 0 ? [9, -1] : [1, 9], lean, dh: 1, arms: 1 })]
      : [f({ face, dh: -wide }), f({ face, feet: [9, 0], dh: 1, lean: -sway }), f({ face, dh: -wide }), f({ face, feet: [0, 9], dh: 1, lean: sway })];
  };
  const a = f(), b1 = f({ dh: -1, dw: sway, lean: -wide }), b2 = f({ dh: -1, dw: sway, lean: wide });   // breathing: steady, then spreading, then swaying too
  // turned one way and standing: it breathes and blinks; chattering: its mouth goes and it bobs
  const stand = (face) => [f({ face }), f({ face }), f({ face, dh: -1, dw: 1 }), f({ face, dh: -1, dw: 1 }), f({ face }), f({ face, eyes: "shut" }), f({ face, dh: -1, dw: 1 }), f({ face, dh: -1, dw: 1 })];
  const talk = (face) => [f({ face, mouth: "open" }), f({ face, dh: -1, dw: 1 }), f({ face, mouth: "o", dy: 1 }), f({ face }), f({ face, mouth: "open", arms: 1 }), f({ face, dh: -1, dw: 1, eyes: "happy" })];
  const frames = {
    idle: [a, a, b1, b1, a, a, b2, b2, a, f({ eyes: "shut" }), b1, b1, a, a, b2, b2],
    "walk.down": walk("down"), "walk.up": walk("up"), "walk.left": walk("left"), "walk.right": walk("right"),
    "stand.down": stand("down"), "stand.up": stand("up"), "stand.left": stand("left"), "stand.right": stand("right"),
    "talk.down": talk("down"), "talk.up": talk("up"), "talk.left": talk("left"), "talk.right": talk("right"),
    "sit.up": [f({ face: "up", sit: true, dh: -1, dw: 1 }), f({ face: "up", sit: true, dw: 1 })],
    stretch: [f({ dh: -2, dw: 1, eyes: "half" }), f({ dh: 1, arms: 2, eyes: "shut" }), f({ dh: 3, arms: 3, eyes: "shut", mouth: "open" }), f({ dh: 3, arms: 3, eyes: "shut", mouth: "open", lean: -1 }),
      f({ dh: 3, arms: 3, eyes: "shut", mouth: "open", lean: 1 }), f({ dh: 1, arms: 1, eyes: "half", mouth: "o" })],
    groom: [f({ sit: true, paws: 1, eyes: "shut", lean: -1 }), f({ sit: true, paws: 2, eyes: "shut", lean: -1 }), f({ sit: true, paws: 1, eyes: "shut", lean: -1, dh: -1 }), f({ sit: true, paws: 2, eyes: "shut" }),
      f({ sit: true, paws: 1, eyes: "shut", lean: 1 }), f({ sit: true, paws: 2, eyes: "shut", lean: 1 }), f({ sit: true, paws: 1, eyes: "shut", lean: 1, dh: -1 }), f({ sit: true, eyes: "happy", dw: 1 })],
    dance: [f({ lean: -2, dx: -1, eyes: "happy", mouth: "smile", arms: 2 }), f({ dy: 2, dx: -1, eyes: "happy", mouth: "open", arms: 3 }), f({ dh: -1, dw: 1, eyes: "happy", mouth: "smile", arms: 1 }),
      f({ lean: 2, dx: 1, eyes: "happy", mouth: "smile", arms: 2 }), f({ dy: 2, dx: 1, eyes: "happy", mouth: "open", arms: 3 }), f({ dh: -1, dw: 1, eyes: "happy", mouth: "smile", arms: 1 })],
    quiet: [f({ eyes: "shut", look: 1, dh: -1 }), f({ eyes: "shut", look: 1, dh: -1 }), f({ eyes: "shut", look: 1, dh: -2, dw: 1 }), f({ eyes: "half", look: 1, dh: -1 })],
    sit: [f({ sit: true, dh: -1, dw: 1, eyes: "half" }), f({ sit: true, dw: 1, eyes: "half" })],
    sleep: [f({ curl: true, eyes: "sleep" }), f({ curl: true, eyes: "sleep", dh: 1 })],
    eat: [f({ mouth: "open", sit: true }), f({ mouth: "open", sit: true, dh: -2, look: 1 }), f({ sit: true, dh: -1, dw: 1, eyes: "happy" }), f({ sit: true, dw: 1, eyes: "happy", mouth: "o" })],
    make: [f({ sit: true, paws: 1, look: 1 }), f({ sit: true, paws: 2, look: 1, dh: -1 }), f({ sit: true, paws: 1, look: 1 }), f({ sit: true, paws: 2, look: 1, dh: -1, lean: sway })],
    happy: [f({ dh: -1, dw: 1, eyes: "happy", mouth: "smile" }), f({ dy: 2, dh: 1, eyes: "happy", mouth: "open", arms: 2 }), f({ dy: 4, eyes: "happy", mouth: "open", arms: 3 }), f({ dy: 2, eyes: "happy", mouth: "smile", arms: 2 })],
    sad: [f({ dh: -1, look: 1, eyes: "sad", mouth: "frown", arms: -1 }), f({ dh: -2, look: 1, eyes: "sad", mouth: "frown", arms: -1, tear: 1 }),
      f({ dh: -2, look: 1, eyes: "sad", mouth: "frown", arms: -1, tear: 2 }), f({ dh: -1, look: 1, eyes: "sad", mouth: "frown", arms: -1 })],
    startled: [f({ dy: 3, dh: 2, eyes: "wide", mouth: "o", arms: 3 }), f({ dy: 1, dh: 1, eyes: "wide", mouth: "o", arms: 3 }), f({ dx: -1, eyes: "wide", mouth: "o", arms: 2 }), f({ dx: 1, eyes: "wide", mouth: "o", arms: 2 })],
  };
  const k = st.slow * (look.limp ? 0.7 : 1), fps = { idle: 4 * k, "walk.down": 8 * k, "walk.up": 8 * k, "walk.left": 8 * k, "walk.right": 8 * k, sit: 1.5 * k, sleep: 1, eat: 5 * k, make: 8 * k, happy: 8 * k, sad: 2 * k, startled: 8,
    "stand.down": 4 * k, "stand.up": 4 * k, "stand.left": 4 * k, "stand.right": 4 * k, "talk.down": 6 * k, "talk.up": 6 * k, "talk.left": 6 * k, "talk.right": 6 * k, "sit.up": 1.5 * k,
    stretch: 2.5 * k, groom: 5 * k, dance: 6 * k, quiet: 1.2 * k };
  const eggPal = palette(g, 0, true);   // (and the dead below: neither wears a face or a bandage)
  return { size: S, frames, fps, egg: [toCanvas(drawEgg(g, 0), eggPal), toCanvas(drawEgg(g, 1), eggPal)],
    dead: toCanvas(lying(drawPet(g, stage, { eyes: "x", mouth: "none" }), g.stretch * (1 - st.soft) + st.soft < 1), palette(g, Math.max(grey, 0.7))) };
}

// ---- Hob World's own: a sheet by genome, and a genome for every hob ------------------------------------------------
/** The sheet for a body at a stage (hatchling, child, youngling, adult, elder). Cached: call it every frame. `look`:
 *  { sick } (its coat pale and greenish), { mood } (one of MOODS' faces). */
function sheet(g, stage, look = {}) {
  const mood = look.mood && MOODS[look.mood] ? look.mood : "";
  const key = JSON.stringify([g, stage, version, mood, !!look.sick]);
  let s = cache.get(key);
  if (!s) cache.set(key, (s = build(g, stage, 0, { mood, hurt: 0, sick: !!look.sick, limp: false })));
  return s;
}

// The four villagers, fixed so each looks different and always the same: colours as in village.html.
const FIXED = {
  Wick:   { roundness: 0.35, stretch: 1.15, wobble: 0.2, hue: 184, saturation: 0.55, pattern: "stripes", pattern_density: 0.4, eye_size: 0.45, eye_spacing: 0.45, limbs: 4, marks: ["notch"],
            plan: "blob", ears: "pointed", tail: "long", head: "none", whiskers: "yes", feet: "paws", mouth: "dot", fur: "thin", shade: "mid", size: 1.05 },
  Tallow: { roundness: 0.9, stretch: 0.85, wobble: 0.8, hue: 38, saturation: 0.75, pattern: "spots", pattern_density: 0.5, eye_size: 0.7, eye_spacing: 0.6, limbs: 4, marks: [],
            plan: "head", ears: "round", tail: "fluffy", head: "none", whiskers: "no", feet: "nubs", mouth: "wide", fur: "thick", shade: "light", size: 1.1 },
  Moss:   { roundness: 0.6, stretch: 1.0, wobble: 0.5, hue: 100, saturation: 0.5, pattern: "patch", pattern_density: 0.35, eye_size: 0.3, eye_spacing: 0.35, limbs: 4, marks: ["streak"],
            plan: "tall", ears: "long", tail: "stub", head: "antennae", whiskers: "no", feet: "legs", mouth: "dot", fur: "thin", shade: "mid", size: 0.95 },
  Pip:    { roundness: 0.75, stretch: 0.95, wobble: 0.6, hue: 286, saturation: 0.5, pattern: "gradient", pattern_density: 0.6, eye_size: 0.9, eye_spacing: 0.7, limbs: 4, marks: [],
            plan: "segments", ears: "none", tail: "long", head: "crest", whiskers: "yes", feet: "paws", mouth: "beak", fur: "thin", shade: "light", size: 0.85 },
};
const PICK = { pattern: ["plain", "spots", "stripes", "patch", "gradient", "speckled fade"], plan: ["blob", "head", "segments", "tall"], ears: ["none", "round", "pointed", "long"],
  tail: ["none", "stub", "long", "fluffy"], head: ["none", "none", "horns", "antennae", "crest"], whiskers: ["no", "yes"], feet: ["nubs", "paws", "legs"], mouth: ["dot", "wide", "beak"],
  fur: ["thin", "thick"], shade: ["light", "mid", "dark"] };
/** Any other hob (a hatchling): a genome drawn from its name, so the same name always looks the same. */
function genomeFor(name) {
  if (FIXED[name]) return FIXED[name];
  let h = 2166136261;
  for (const ch of name) h = Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0;
  const rnd = fixedRandom(h), pick = (k) => PICK[k][Math.floor(rnd() * PICK[k].length)];
  const g = { roundness: rnd(), stretch: 0.8 + rnd() * 0.4, wobble: rnd(), hue: Math.floor(rnd() * 360), saturation: 0.3 + rnd() * 0.6, pattern_density: rnd(),
    eye_size: rnd(), eye_spacing: rnd(), limbs: 4, marks: [], size: 0.85 + rnd() * 0.3 };
  for (const k of Object.keys(PICK)) g[k] = pick(k);
  return (FIXED[name] = g);
}

window.HobSprite = { loadBody, sheet, genomeFor, S };
})();
