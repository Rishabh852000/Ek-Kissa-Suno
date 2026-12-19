/* AutoReels 2D animation kit: reusable building blocks for story scenes.
   Everything is a pure function of time, so a frame renders identically every time. */

// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const easeOut = k => 1 - Math.pow(1 - k, 3);
const back = k => { const c = 1.7; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const seg = (t, a, b) => clamp((t - a) / (b - a));
function hex(c) { return [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); }
function mix(c1, c2, k) { const a = hex(c1), b = hex(c2); return '#' + a.map((v, i) => Math.round(lerp(v, b[i], k)).toString(16).padStart(2, '0')).join(''); }
function rnd(i) { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
const INK = '#1b1b2a';

// ---------- poses ----------
// Angles in degrees. Character faces right. 0 = limb pointing down.
// Negative thigh/upper-arm = swung forward. Positive shin = knee bent back. Negative forearm = elbow bent forward.
// body: torso lean (+ forward, -90 = lying on back). hipH: hip height above the ground.
const POSES = {
  STAND:    { body: 4,   tA: 0,    sA: 0,   tB: 0,   sB: 0,   uA: 8,    fA: -12, uB: -8,  fB: -12, hipH: 80 },
  STRUGGLE: { body: 20,  tA: 0,    sA: 0,   tB: 0,   sB: 0,   uA: -25,  fA: -50, uB: 20,  fB: -20, hipH: 76 },
  KNEEL2:   { body: 14,  tA: -8,   sA: 92,  tB: -4,  sB: 92,  uA: -10,  fA: -10, uB: 10,  fB: -5,  hipH: 46 },
  LIE:      { body: -90, tA: -90,  sA: 0,   tB: -86, sB: 4,   uA: -15,  fA: 0,   uB: 8,   fB: 0,   hipH: 20 },
  SIT:      { body: -12, tA: -105, sA: 105, tB: -98, sB: 98,  uA: -55,  fA: -35, uB: 30,  fB: -10, hipH: 22 },
  KNEEL1:   { body: 16,  tA: -88,  sA: 88,  tB: 6,   sB: 92,  uA: -60,  fA: -35, uB: 25,  fB: -20, hipH: 47 },
  SHOCK:    { body: -4,  tA: -6,   sA: 0,   tB: 6,   sB: 0,   uA: -165, fA: -15, uB: 165, fB: 15,  hipH: 80 },
};
function blend(a, b, k) { const o = {}; for (const key in a) o[key] = lerp(a[key], b[key], k); return o; }
// keyframes: [[time, POSE], ...] with eased blending between them
function track(t, keys) {
  if (t <= keys[0][0]) return { ...keys[0][1] };
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, p0] = keys[i], [t1, p1] = keys[i + 1];
    if (t <= t1) return blend(p0, p1, ease(seg(t, t0, t1)));
  }
  return { ...keys[keys.length - 1][1] };
}
// walk cycle layered on top of a base pose (phase in radians)
function walk(base, phase, amount = 1, stride = 28) {
  const s = Math.sin(phase), p = { ...base };
  p.tA = base.tA - stride * s * amount; p.tB = base.tB + stride * s * amount;
  p.sA = base.sA + 40 * Math.max(0, Math.sin(phase + 1.1)) * amount;
  p.sB = base.sB + 40 * Math.max(0, Math.sin(phase + 1.1 + Math.PI)) * amount;
  p.uA = base.uA + 24 * s * amount; p.uB = base.uB - 24 * s * amount;
  p.hipH = base.hipH - 4 * Math.abs(Math.cos(phase)) * amount;
  return p;
}

// ---------- character ----------
const PALETTES = {
  hero:  { jacket: '#ff6b1a', dark: '#c94a0c', pants: '#24305e', hat: '#2f6fd6', pom: '#ffd23f', scarf: '#e63946', skin: '#f2c38b', pack: '#3a6ea5' },
  mate:  { jacket: '#7b4cc2', dark: '#5a3494', pants: '#2b2b3d', hat: '#2c9c6a', pom: '#ffffff', scarf: '#ffd23f', skin: '#e9b07a', pack: '#6b5a3a' },
  camp1: { jacket: '#2c9c6a', dark: '#1f7350', pants: '#2b2b3d', hat: '#e63946', pom: '#ffffff', scarf: '#3aa0ff', skin: '#d9a066', pack: null },
  camp2: { jacket: '#3aa0ff', dark: '#2b7fd1', pants: '#2b2b3d', hat: '#ffc233', pom: '#e63946', scarf: '#ff6b1a', skin: '#f2c38b', pack: null },
};

function limb(x, y, a1, len1, a2, len2, w, color, end) {
  // two-segment limb with an ink outline
  return `<g transform="translate(${x} ${y}) rotate(${a1})">
    <line x1="0" y1="0" x2="0" y2="${len1}" stroke="${INK}" stroke-width="${w + 6}" stroke-linecap="round"/>
    <line x1="0" y1="0" x2="0" y2="${len1}" stroke="${color}" stroke-width="${w}" stroke-linecap="round"/>
    <g transform="translate(0 ${len1}) rotate(${a2})">
      <line x1="0" y1="0" x2="0" y2="${len2}" stroke="${INK}" stroke-width="${w + 6}" stroke-linecap="round"/>
      <line x1="0" y1="0" x2="0" y2="${len2}" stroke="${color}" stroke-width="${w}" stroke-linecap="round"/>
      ${end(len2)}
    </g></g>`;
}

/* opts: { flip: 1|-1, eyes: 0..1 (open), mouth: 'smile'|'flat'|'o'|'grit', frost: 0..1, t, wind } */
function character(x, ground, P, pal, opts = {}) {
  const C = PALETTES[pal] || pal, flip = opts.flip || 1, t = opts.t || 0, wind = opts.wind ?? 1;
  const hand = mix(C.skin, '#bfe6ff', opts.frost || 0);
  const boot = l => `<rect x="-11" y="${l - 6}" width="32" height="16" rx="7" fill="${INK}"/>`;
  const glove = l => `<circle cx="0" cy="${l + 4}" r="10" fill="${INK}"/><circle cx="0" cy="${l + 4}" r="7.5" fill="${hand}"/>`;
  const eyesOpen = (opts.eyes ?? 1);
  const eye = cx => eyesOpen > 0.15
    ? `<ellipse cx="${cx}" cy="-100" rx="7" ry="${8.5 * eyesOpen}" fill="#fff" stroke="${INK}" stroke-width="2.5"/><circle cx="${cx + 2}" cy="-99" r="${3.8 * Math.min(1, eyesOpen + .2)}" fill="${INK}"/>`
    : `<path d="M${cx - 7} -99 Q${cx} -94 ${cx + 7} -99" stroke="${INK}" stroke-width="3" fill="none" stroke-linecap="round"/>`;
  const mouths = {
    smile: `<path d="M5 -82 Q12 -76 19 -82" stroke="${INK}" stroke-width="3" fill="none" stroke-linecap="round"/>`,
    flat: `<line x1="6" y1="-81" x2="18" y2="-81" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`,
    o: `<ellipse cx="12" cy="-80" rx="5" ry="6.5" fill="#7a2b2b" stroke="${INK}" stroke-width="2"/>`,
    grit: `<rect x="4" y="-85" width="16" height="7" rx="2" fill="#fff" stroke="${INK}" stroke-width="2.5"/>`,
  };
  // scarf tail flutters in the wind (blowing to the left / behind him)
  // when lying down the tail just rests on him instead of flying
  const up = clamp(Math.cos(P.body * Math.PI / 180) * 1.4), sl = 0.35 + 0.65 * up;
  let scarf = `M-6 -70`;
  for (let k = 1; k <= 6; k++) scarf += ` L${-6 - k * 11 * sl * Math.max(wind, .3)} ${-70 + k * 2.5 * up + Math.sin(t * 14 + k * 0.9) * 5 * wind * up}`;
  const torso = `
    ${limb(-4, -58, P.uB, 30, P.fB, 26, 15, C.dark, glove)}
    ${C.pack ? `<rect x="-44" y="-70" width="22" height="58" rx="9" fill="${C.pack}" stroke="${INK}" stroke-width="3"/>` : ''}
    <rect x="-27" y="-74" width="54" height="80" rx="22" fill="${C.jacket}" stroke="${INK}" stroke-width="3.5"/>
    <rect x="-25" y="-28" width="50" height="9" fill="${C.dark}"/>
    <path d="${scarf}" stroke="${C.scarf}" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="6" cy="-98" r="27" fill="${C.skin}" stroke="${INK}" stroke-width="3.5"/>
    ${opts.frost ? `<circle cx="6" cy="-98" r="25" fill="#bfe6ff" opacity="${0.45 * opts.frost}"/>` : ''}
    <path d="M-21 -102 Q6 -142 33 -102 Z" fill="${C.hat}" stroke="${INK}" stroke-width="3"/>
    <circle cx="6" cy="-131" r="8" fill="${C.pom}" stroke="${INK}" stroke-width="2.5"/>
    <rect x="-22" y="-107" width="56" height="9" rx="4" fill="${mix(C.hat, '#000000', .25)}"/>
    ${eye(4)}${eye(20)}
    <circle cx="25" cy="-88" r="4" fill="#ff8a8a" opacity=".5"/>
    ${mouths[opts.mouth || 'flat']}
    <rect x="-14" y="-76" width="30" height="10" rx="5" fill="${C.scarf}" stroke="${INK}" stroke-width="2.5"/>
    ${limb(6, -58, P.uA, 30, P.fA, 26, 15, C.dark, glove)}`;
  return `<ellipse cx="${x}" cy="${ground + 4}" rx="${46 + Math.abs(P.body) * .5}" ry="9" fill="#000" opacity=".18"/>
  <g transform="translate(${x} ${ground - P.hipH}) scale(${flip} 1)">
    ${limb(-8, 0, P.tB, 38, P.sB, 34, 21, mix(C.pants, '#000000', .2), boot)}
    <g transform="rotate(${P.body})">${torso}</g>
    ${limb(8, 0, P.tA, 38, P.sA, 34, 21, C.pants, boot)}
  </g>`;
}

// breath puffs in the cold: call with the mouth position
function breath(mx, my, t, dir = 1, strength = 1) {
  let s = '';
  for (let k = 0; k < 3; k++) {
    const a = ((t + k * 0.55) % 1.65) / 1.65;
    s += `<circle cx="${mx + dir * a * 46}" cy="${my - a * 26}" r="${5 + a * 13}" fill="#fff" opacity="${(1 - a) * 0.55 * strength}"/>`;
  }
  return s;
}

function tent(x, y, c1, c2) {
  return `<g transform="translate(${x} ${y})">
    <path d="M-110 0 L0 -120 L110 0 Z" fill="${c1}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
    <path d="M0 -120 L110 0 L40 0 Z" fill="${c2}"/>
    <path d="M-18 0 L0 -60 L18 0 Z" fill="#3b2a1a" stroke="${INK}" stroke-width="3"/>
    <line x1="0" y1="-120" x2="0" y2="-152" stroke="${INK}" stroke-width="4"/><path d="M0 -152 L32 -144 L0 -136 Z" fill="#e63946" stroke="${INK}" stroke-width="2.5"/></g>`;
}

// thought cloud: what a character is thinking (मन की बात). Puffy cloud, trailing dots toward the head, soft lilac, gently floating.
function thought(x, y, text, scale, w = 290, headDx = -40, t = 0) {
  const h = 120, n = Math.max(5, Math.round(w / 70)), fy = Math.sin(t * 2.2) * 6;
  let puffs = '';
  for (let i = 0; i < n; i++) { const px = -w / 2 + (w / (n - 1)) * i;
    puffs += `<circle cx="${px}" cy="${-h / 2 + 8}" r="${44 + (i % 2) * 10}"/><circle cx="${px}" cy="${h / 2 - 8}" r="${40 + ((i + 1) % 2) * 10}"/>`; }
  const ends = `<circle cx="${-w / 2 - 20}" cy="0" r="52"/><circle cx="${w / 2 + 20}" cy="0" r="52"/><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}"/>`;
  const dots = [0.45, 0.7, 0.9].map((f, i) => `<circle cx="${headDx * f}" cy="${h / 2 + 40 + f * 110}" r="${20 - i * 6}" fill="#f4efff" stroke="${INK}" stroke-width="4"/>`).join('');
  return `<g transform="translate(${x} ${y + fy}) scale(${scale})">${dots}
    <g fill="${INK}" transform="scale(1.04)">${puffs}${ends}</g><g fill="#f4efff">${puffs}${ends}</g>
    <text x="0" y="14" font-size="44" text-anchor="middle" fill="#5a2ea6" font-style="italic">${text}</text>
    <text x="${w / 2 + 6}" y="${-h / 2 + 4}" font-size="34" text-anchor="middle">💭</text></g>`;
}

function bubble(x, y, text, scale, w = 290) {
  return `<g transform="translate(${x} ${y}) scale(${scale})">
    <path d="M${-w / 2} -55 h${w} a22 22 0 0 1 22 22 v58 a22 22 0 0 1 -22 22 h-${w / 2 + 30} l-34 38 l4 -38 h-${w / 2 - 30} a22 22 0 0 1 -22 -22 v-58 a22 22 0 0 1 22 -22z" fill="#fff" stroke="${INK}" stroke-width="5"/>
    <text x="10" y="13" font-size="46" text-anchor="middle" fill="#d62828">${text}</text></g>`;
}
