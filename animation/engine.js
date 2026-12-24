/* AutoReels animation engine.
   Turns an episode spec (window.EP, written by the AI) into frames: render(t).
   Depends on lib.js (math, poses, limb, tent, bubble). window.SCENES = cumulative scene end times. */

const GROUND = 1480, STAGE_L = 200, STAGE_W = 1760, WORLD_L = -500, WORLD_R = 2660;
const sx = f => STAGE_L + clamp(f ?? 0.5, 0, 1) * STAGE_W;
const COLORS = { red: '#e63946', orange: '#ff6b1a', yellow: '#ffc233', green: '#2c9c6a', teal: '#1fa3a3', blue: '#3a86ff',
  navy: '#24305e', purple: '#7b4cc2', pink: '#ff70a6', brown: '#8d5a3b', black: '#2b2b3d', white: '#ececec', grey: '#8a8fa3', maroon: '#7a1f2b' };
const SKIN = { light: '#f6d1a9', medium: '#e0ac69', dark: '#a86b3c' };
const LIGHT = {
  day:   { top: '#5db8f5', bot: '#d4efff', tint: 0 },
  dusk:  { top: '#3b2b6b', bot: '#ff9e6b', tint: 0.22 },
  night: { top: '#070b1c', bot: '#26335e', tint: 0.5 },
};
let L = LIGHT.night;                       // current scene lighting
const tint = c => mix(c, '#141a3a', L.tint);  // darken/blue-shift colours at night

// ---------------------------------------------------------------- timing
function sceneAt(t) {
  const S = window.SCENES; let i = 0;
  while (i < S.length - 1 && t >= S[i]) i++;
  const a = i ? S[i - 1] : 0;
  return { i, a, b: S[i], dt: t - a, dur: S[i] - a, p: clamp((t - a) / (S[i] - a)) };
}

// ---------------------------------------------------------------- people
function head(look, ex, eyesOpen, talking, t) {
  const hairC = look.age === 'old' ? '#d6d6d6' : '#231f20', skin = SKIN[look.skin] || SKIN.medium;
  const fem = look.gender === 'female';
  let back = '', front = '';
  if (look.hair === 'long' || (fem && look.hair !== 'bun' && look.hair !== 'cap' && look.hair !== 'turban'))
    back += `<path d="M-24 -110 Q-34 -60 -22 -52 L30 -52 Q40 -70 34 -110 Z" fill="${hairC}" stroke="${INK}" stroke-width="3"/>`;
  if (look.hair === 'bun') back += `<circle cx="-16" cy="-124" r="12" fill="${hairC}" stroke="${INK}" stroke-width="3"/>`;
  const fringe = `<path d="M-22 -100 Q-24 -130 6 -130 Q36 -130 34 -100 Q22 -116 -6 -112 Q-14 -106 -22 -100Z" fill="${hairC}" stroke="${INK}" stroke-width="3"/>`;
  if (['short', 'long', 'bun'].includes(look.hair)) front += fringe;
  if (look.hair === 'wizhat') front += wizardHat(look);
  if (look.hair === 'bald') front += `<path d="M-23 -96 Q-24 -104 -18 -108" stroke="${hairC}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
  if (look.hair === 'cap') front += `<path d="M-22 -102 Q6 -140 34 -102 Z" fill="${COLORS.red}" stroke="${INK}" stroke-width="3"/><path d="M24 -106 L56 -103 L53 -97 L24 -99Z" fill="${COLORS.red}" stroke="${INK}" stroke-width="3"/>`;
  if (look.hair === 'beanie') front += `<path d="M-22 -102 Q6 -142 34 -102 Z" fill="${COLORS.blue}" stroke="${INK}" stroke-width="3"/><circle cx="6" cy="-131" r="8" fill="#ffd23f" stroke="${INK}" stroke-width="2.5"/><rect x="-23" y="-107" width="58" height="9" rx="4" fill="#2453a8"/>`;
  if (look.hair === 'crown') { front += fringe + `<path d="M-18 -122 L-14 -150 L-2 -134 L8 -156 L18 -134 L30 -150 L32 -122 Z" fill="#ffd23f" stroke="${INK}" stroke-width="3" stroke-linejoin="round"/><circle cx="8" cy="-133" r="4.5" fill="#e63946"/>`;
    if (look.gender === 'female') back += `<path d="M-24 -110 Q-36 -50 -20 -40 L30 -48 Q40 -70 34 -110 Z" fill="${hairC}" stroke="${INK}" stroke-width="3"/>`; }
  if (look.hair === 'turban') front += `<path d="M-24 -102 Q-26 -138 6 -140 Q40 -138 36 -102 Q6 -116 -24 -102Z" fill="${COLORS.orange}" stroke="${INK}" stroke-width="3"/><path d="M-20 -112 Q8 -126 34 -110" stroke="#c94a0c" stroke-width="4" fill="none"/>`;

  // eyes
  const big = ['scared', 'shocked'].includes(ex);
  const eye = cx => {
    if (ex === 'sleeping' || eyesOpen < 0.15) return `<path d="M${cx - 7} -99 Q${cx} -94 ${cx + 7} -99" stroke="${INK}" stroke-width="3" fill="none" stroke-linecap="round"/>`;
    if (ex === 'happy') return `<path d="M${cx - 7} -97 Q${cx} -106 ${cx + 7} -97" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
    const ry = (big ? 10 : 8.5) * eyesOpen;
    return `<ellipse cx="${cx}" cy="-100" rx="${big ? 8.5 : 7}" ry="${ry}" fill="#fff" stroke="${INK}" stroke-width="2.5"/><circle cx="${cx + 2}" cy="-99" r="${big ? 2.6 : 3.8}" fill="${INK}"/>`;
  };
  const brows = {
    angry: `<path d="M-3 -114 L12 -108 M16 -108 L30 -114" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>`,
    sad: `<path d="M-3 -108 L11 -113 M17 -113 L30 -108" stroke="${INK}" stroke-width="3.5" stroke-linecap="round"/>`,
    scared: `<path d="M-3 -110 L11 -117 M17 -117 L30 -110" stroke="${INK}" stroke-width="3.5" stroke-linecap="round"/>`,
    shocked: `<path d="M-3 -118 Q4 -122 11 -118 M17 -118 Q24 -122 30 -118" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`,
    determined: `<path d="M-3 -112 L12 -109 M16 -109 L30 -112" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>`,
  }[ex] || '';
  let mouth;
  if (talking && Math.sin(t * 22) > -0.2) mouth = `<ellipse cx="12" cy="-81" rx="6" ry="${3 + 4 * Math.abs(Math.sin(t * 11))}" fill="#7a2b2b" stroke="${INK}" stroke-width="2"/>`;
  else mouth = {
    happy: `<path d="M3 -84 Q12 -72 21 -84 Z" fill="#7a2b2b" stroke="${INK}" stroke-width="2.5"/>`,
    sad: `<path d="M5 -78 Q12 -85 19 -78" stroke="${INK}" stroke-width="3" fill="none" stroke-linecap="round"/>`,
    scared: `<path d="M4 -80 q3 -4 6 0 t6 0 t6 0" stroke="${INK}" stroke-width="3" fill="none" stroke-linecap="round"/>`,
    shocked: `<ellipse cx="12" cy="-79" rx="6" ry="8.5" fill="#7a2b2b" stroke="${INK}" stroke-width="2.5"/>`,
    angry: `<rect x="4" y="-85" width="16" height="7" rx="2" fill="#fff" stroke="${INK}" stroke-width="2.5"/>`,
    determined: `<rect x="4" y="-85" width="16" height="7" rx="2" fill="#fff" stroke="${INK}" stroke-width="2.5"/>`,
    sleeping: `<ellipse cx="12" cy="-81" rx="3" ry="2.5" fill="#7a2b2b"/>`,
  }[ex] || `<line x1="6" y1="-81" x2="18" y2="-81" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
  let extra = '';
  if (look.mustache) extra += `<path d="M2 -88 Q12 -94 22 -88 Q12 -86 2 -88Z" fill="${hairC}" stroke="${INK}" stroke-width="2"/>`;
  if (look.beard && look.hair === 'wizhat') extra += wizardBeard(look);
  else if (look.beard) extra += `<path d="M-14 -90 Q-12 -62 10 -66 Q30 -66 32 -90 Q20 -74 10 -76 Q-2 -74 -14 -90Z" fill="${hairC}" stroke="${INK}" stroke-width="2.5"/>`;
  if (look.glasses) extra += `<circle cx="4" cy="-100" r="10" fill="none" stroke="${INK}" stroke-width="2.5"/><circle cx="21" cy="-100" r="10" fill="none" stroke="${INK}" stroke-width="2.5"/><line x1="14" y1="-100" x2="11" y2="-100" stroke="${INK}" stroke-width="2.5"/>`;
  if (ex === 'sad' || ex === 'crying') extra += `<path d="M2 -92 q-4 8 0 12 q4 -4 0 -12Z" fill="#7cc4ff" opacity="${0.6 + 0.4 * Math.sin(t * 3)}"/>`;
  if (ex === 'scared') extra += `<path d="M34 -120 q-5 9 0 13 q5 -4 0 -13Z" fill="#9fd8ff" stroke="${INK}" stroke-width="1.5"/>`;
  if (ex === 'sleeping') extra += `<text x="40" y="${-130 - (t * 20) % 30}" font-size="26" fill="#fff" opacity=".8">z</text>`;
  return `${back}<circle cx="6" cy="-98" r="27" fill="${skin}" stroke="${INK}" stroke-width="3.5"/>${front}
    ${eye(4)}${eye(20)}${brows}<circle cx="25" cy="-88" r="4" fill="#ff8a8a" opacity=".45"/>${mouth}${extra}`;
}

function robotHead(t, ex) {
  const eye = ex === 'happy' ? '#6bff9e' : ex === 'angry' ? '#ff4d4d' : '#5fe3ff', blink = Math.sin(t * 2.3) > 0.97 ? 0.2 : 1;
  return `<line x1="6" y1="-128" x2="6" y2="-150" stroke="${INK}" stroke-width="4"/><circle cx="6" cy="-154" r="7" fill="#ff4d4d" opacity="${0.5 + 0.5 * Math.sin(t * 6)}"/>
    <rect x="-24" y="-128" width="60" height="54" rx="12" fill="#c9d2de" stroke="${INK}" stroke-width="3.5"/>
    <rect x="-16" y="-116" width="44" height="22" rx="8" fill="#1b2433"/>
    <rect x="-10" y="-110" width="10" height="${10 * blink}" rx="3" fill="${eye}"/><rect x="12" y="-110" width="10" height="${10 * blink}" rx="3" fill="${eye}"/>
    <rect x="-6" y="-86" width="24" height="5" rx="2" fill="#8792a3"/><circle cx="-26" cy="-100" r="6" fill="#8792a3" stroke="${INK}" stroke-width="2.5"/>`;
}

function person(x, ground, P, look, o) {
  const outfit = o.robot ? '#aab4c3' : (COLORS[look.outfit] || COLORS.blue), pants = o.robot ? '#7d8797' : (COLORS[look.pants] || COLORS.navy);
  const dark = mix(outfit, '#000000', .25), skin = o.robot ? '#c9d2de' : (SKIN[look.skin] || SKIN.medium);
  const boot = l => `<rect x="-11" y="${l - 6}" width="30" height="15" rx="7" fill="${INK}"/>`;
  const hand = l => `<circle cx="0" cy="${l + 4}" r="9.5" fill="${INK}"/><circle cx="0" cy="${l + 4}" r="7" fill="${skin}"/>`;
  const fem = look.gender === 'female';
  const torsoShape = fem
    ? `<path d="M-24 -74 Q0 -80 24 -74 L34 10 Q0 16 -34 10 Z" fill="${outfit}" stroke="${INK}" stroke-width="3.5" stroke-linejoin="round"/>`
    : `<rect x="-27" y="-74" width="54" height="80" rx="22" fill="${outfit}" stroke="${INK}" stroke-width="3.5"/><rect x="-25" y="-28" width="50" height="8" fill="${dark}"/>`;
  let scarf = '';
  if (o.cold) {
    const up = clamp(Math.cos(P.body * Math.PI / 180) * 1.4), sl = 0.35 + 0.65 * up;
    let d = `M-6 -70`;
    for (let k = 1; k <= 6; k++) d += ` L${-6 - k * 11 * sl} ${-70 + k * 2.5 * up + Math.sin(o.t * 14 + k) * 5 * up}`;
    scarf = `<path d="${d}" stroke="${COLORS.red}" stroke-width="11" fill="none" stroke-linecap="round"/><rect x="-14" y="-76" width="30" height="10" rx="5" fill="${COLORS.red}" stroke="${INK}" stroke-width="2.5"/>`;
  }
  const scale = look.age === 'child' ? 0.72 : 1;
  const torso = `${o.gear ? gearUnder(o.gear) : ''}${o.wings ? fairyWings(o.t) : ''}${limb(-4, -58, P.uB, 30, P.fB, 26, 14, dark, hand)}${torsoShape}${scarf}
    ${o.robot ? robotHead(o.t, o.ex) : head(look, o.ex, o.eyes, o.talking, o.t)}${o.gear ? gearOver(o.gear) : ''}${limb(6, -58, P.uA, 30, P.fA, 26, 14, dark, o.wand ? wandEnd(hand) : hand)}`;
  const legB = limb(-8, 0, P.tB, 38, P.sB, 34, 20, mix(pants, '#000000', .2), boot), legA = limb(8, 0, P.tA, 38, P.sA, 34, 20, pants, boot);
  const shadow = o.noShadow ? '' : `<ellipse cx="${x}" cy="${ground + 4}" rx="${(44 + Math.abs(P.body) * .5) * scale}" ry="9" fill="#000" opacity=".2"/>`;
  return `${shadow}
  <g transform="translate(${x} ${ground - P.hipH * scale}) scale(${o.flip * scale} ${scale})" opacity="${o.opacity ?? 1}">
    ${o.robe ? legB + legA + robe(look, P.hipH) + `<g transform="rotate(${P.body})">${torso}</g>`
             : legB + `<g transform="rotate(${P.body})">${torso}</g>` + legA}</g>`;
}

function ghost(x, ground, o) {
  const bob = Math.sin(o.t * 2.2) * 10, y = ground - 40 + bob - (o.rise || 0);
  let hem = '';
  for (let k = 0; k <= 8; k++) hem += ` L${-60 + k * 15} ${8 + Math.sin(o.t * 6 + k) * 7 + (k % 2) * 8}`;
  const eyes = o.eyes ? `<circle cx="-8" cy="-150" r="4" fill="#ff2a2a"/><circle cx="10" cy="-150" r="4" fill="#ff2a2a"/>` : '';
  return `<g transform="translate(${x} ${y}) scale(${o.flip} 1)" opacity="${o.opacity}">
    <ellipse cx="0" cy="${44 - bob}" rx="50" ry="8" fill="#000" opacity=".25"/>
    <path d="M-32 -120 Q-40 -60 -60 8 ${hem} L60 8 Q40 -60 32 -120 Z" fill="#eef3ff" stroke="#b9c3e6" stroke-width="3"/>
    <path d="M-26 -110 Q-46 -60 -40 -40 M28 -110 Q48 -60 42 -40" stroke="#dde5ff" stroke-width="12" stroke-linecap="round" fill="none"/>
    <circle cx="0" cy="-150" r="30" fill="#dfe6f5"/>
    <path d="M-34 -160 Q0 -200 34 -160 L38 -80 Q28 -90 20 -78 Q10 -92 0 -76 Q-10 -92 -20 -78 Q-28 -90 -38 -80 Z" fill="#0c0c12"/>
    ${eyes}
    <ellipse cx="0" cy="-60" rx="80" ry="140" fill="#cfe0ff" opacity=".12"/></g>`;
}

// ---------------------------------------------------------------- actions -> pose
window.HUMAN_ON = () => !(window.EP && window.EP.style === 'classic');
function actorState(c, sc, t) {
  const { p, dt } = sc;
  let x = sx(c.x), P = { ...POSES.STAND }, flip = 1, ex = c.expression || 'neutral', eyes = 1, talking = false;
  const tx = c.to_x == null ? null : sx(c.to_x);
  const move = (speed) => { const k = seg(p, 0.03, 0.82); return tx == null ? x : lerp(x, tx, k); };
  let op = 1, lift = 0;
  const breathe = () => { P.hipH += Math.sin(t * 2.4) * 1.2; P.uA += Math.sin(t * 2.4) * 2; P.body += Math.sin(t * 1.3 + x * .01) * 0.5; };
  switch (c.action) {
    case 'walk': { x = move(); const moving = tx != null && p < 0.82; P = moving ? walk(POSES.STAND, dt * 7.5, 1, 26) : { ...POSES.STAND }; if (!moving) breathe(); break; }
    case 'run': { x = move(); const moving = tx != null && p < 0.82;
      P = moving ? walk({ ...POSES.STAND, body: 7, uA: -10, fA: -80, uB: 10, fB: -80, hipH: 78 }, dt * 13, 1.2, 34) : { ...POSES.STAND, body: 0 };
      if (moving) { P.uA = -55 * Math.sin(dt * 13); P.uB = 55 * Math.sin(dt * 13); } break; }
    case 'fall': P = track(p, [[0.1, POSES.STAND], [0.25, POSES.KNEEL2], [0.4, POSES.LIE]]); if (p > 0.4) eyes = 0; break;
    case 'lie': case 'sleep': P = { ...POSES.LIE }; P.hipH += Math.sin(t * 1.5) * 1; if (c.action === 'sleep') ex = 'sleeping'; else eyes = 0.0; break;
    case 'sit': P = { ...POSES.SIT, body: -1 }; breathe(); break;
    case 'get_up': P = track(p, [[0.05, POSES.LIE], [0.25, POSES.SIT], [0.45, POSES.KNEEL1], [0.7, POSES.STAND]]); eyes = p < 0.05 ? 0 : 1; break;
    case 'kneel': P = track(p, [[0, POSES.STAND], [0.2, POSES.KNEEL1]]); break;
    case 'shock': { const k = ease(seg(p, 0.05, 0.18)); P = blend(POSES.STAND, POSES.SHOCK, k); P.hipH += Math.sin(seg(p, 0.05, 0.25) * Math.PI) * 30; ex = c.expression || 'shocked'; if (window.HUMAN_ON()) { P.uA = lerp(8, -128, k); P.fA = lerp(-12, -34, k); P.uB = lerp(-8, 128, k); P.fB = lerp(-12, 34, k); } break; }
    case 'scared': P = { ...POSES.STAND, body: -2, tA: -18, sA: 34, tB: -8, sB: 26, hipH: 70, uA: -130, fA: -70, uB: 120, fB: 60 }; x += Math.sin(t * 45) * 2.2; ex = c.expression || 'scared'; break;
    case 'talk': P = { ...POSES.STAND }; P.uA = -35 + 22 * Math.sin(dt * 5); P.fA = -50 + 15 * Math.sin(dt * 7); if (window.HUMAN_ON()) { P.uA = 4 + 9 * Math.sin(dt * 2.3); P.fA = -88 + 20 * Math.sin(dt * 3.4 + 1); P.uB = -8 + 4 * Math.sin(dt * 1.9); } breathe(); talking = true; break;
    case 'phone_call': P = { ...POSES.STAND, uA: -49, fA: -138, lA: [31, 50], fB: -20 }; breathe(); talking = c.expression !== 'shocked' && Math.sin(dt * 1.7) > -.3; break;
    case 'point': P = { ...POSES.STAND, uA: -88, fA: -4 }; breathe(); break;
    case 'cry': P = { ...POSES.STAND, body: 4, uA: -150, fA: -110, uB: 150, fB: 110, hipH: 77 }; P.body += Math.sin(t * 9) * 1; if (window.HUMAN_ON()) P = { ...POSES.STAND, body: 3 + Math.sin(t * 8) * .8, uA: 13, fA: 148, uB: -6, fB: -14, hipH: 79 }; ex = 'sad'; break;
    case 'look_back': P = { ...POSES.STAND }; breathe(); break;
    case 'cast_spell': P = { ...POSES.STAND, body: 0, uA: lerp(-20, -125, ease(seg(p, 0, 0.2))), fA: -20 }; breathe(); ex = c.expression || 'determined'; break;
    case 'appear': P = { ...POSES.STAND }; breathe(); op = ease(seg(p, 0, 0.4)); break;
    case 'vanish': P = { ...POSES.STAND }; breathe(); op = 1 - ease(seg(p, 0.3, 0.75)); break;
    case 'hug': P = { ...POSES.STAND, uA: -75, fA: -25, uB: -60, fB: -25, body: 2 + Math.sin(t * 3) * 1 }; if (window.HUMAN_ON()) { P.uA = -46; P.fA = -58; P.lA = [40, 34]; P.uB = -20; P.fB = -70; } break;
    case 'falling': P = { ...POSES.STAND, uA: -150 + Math.sin(t * 14) * 20, fA: -30, uB: -130 - Math.sin(t * 14) * 20, fB: -30, tA: -25 + Math.sin(t * 11) * 15, sA: 40, tB: 20 - Math.sin(t * 11) * 15, sB: 40 }; lift = lerp(420, 140, p) + Math.sin(t * 6) * 10; break;
    case 'swim': P = { ...POSES.STAND, tA: Math.sin(t * 7) * 24, sA: 14, tB: -Math.sin(t * 7) * 24, sB: 14, uA: -100 + Math.sin(t * 3.5) * 14, fA: -8, uB: 20 + Math.sin(t * 3.5) * 25, fB: -15 }; break;
    case 'tumble': P = { ...POSES.STAND, uA: -140 + Math.sin(t * 12) * 24, fA: -20, uB: 130 - Math.sin(t * 12) * 24, fB: 20, tA: -24, sA: 30, tB: 20, sB: 30 }; break;
    case 'float': P = { ...POSES.STAND, tA: -14, sA: 30, tB: 6, sB: 36, uA: -40, fA: -40, uB: 30 }; lift = 110 + Math.sin(t * 2.6) * 14; break;
    default: P = { ...POSES.STAND }; breathe();
  }
  // facing
  if (c.facing === 'left') flip = -1; else if (c.facing === 'right') flip = 1;
  else if (tx != null && tx < sx(c.x)) flip = -1; else if (tx == null && sx(c.x) > 1080 && !['lie', 'sleep', 'fall'].includes(c.action)) flip = -1;
  if (c.action === 'look_back' && p > 0.3) flip = -flip;
  // blink
  if (eyes === 1 && Math.abs(Math.sin(t * 1.7 + x)) > 0.992) eyes = 0.1;
  const pair = v => Array.isArray(v) ? lerp(v[0], v[1], ease(p)) : v || 0;
  lift += pair(c.y); const rot = pair(c.rot) + (c.action === 'tumble' ? 400 * ease(seg(p, 0, .7)) : 0);
  return { x, P, flip, ex, eyes, talking, op, lift, rot, s: c.s || 1, gear: c.gear };
}

function genie(x, ground, o) {
  const bob = Math.sin(o.t * 2.4) * 12, y = ground - 120 + bob;
  let tail = `M-40 40 Q-60 120 -10 170 Q30 200 10 240 Q60 200 40 150 Q20 110 40 40 Z`;
  return `<g transform="translate(${x} ${y}) scale(${o.flip} 1)" opacity="${o.opacity}">
    <ellipse cx="0" cy="40" rx="170" ry="210" fill="#7fd8ff" opacity=".13"/>
    <path d="${tail}" fill="#3aa0ff" stroke="${INK}" stroke-width="4" opacity=".95"/>
    <path d="M-60 -60 Q-70 40 -40 60 L40 60 Q70 40 60 -60 Z" fill="#3aa0ff" stroke="${INK}" stroke-width="4"/>
    <path d="M-56 -50 Q-120 -40 -110 -110" stroke="#3aa0ff" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-56 -50 Q-120 -40 -110 -110" stroke="${INK}" stroke-width="4" fill="none" opacity=".0"/>
    <path d="M56 -50 Q120 -60 ${110 + Math.sin(o.t * 3) * 10} -120" stroke="#3aa0ff" stroke-width="26" fill="none" stroke-linecap="round"/>
    <rect x="-64" y="-20" width="128" height="18" fill="#ffd23f" stroke="${INK}" stroke-width="3"/>
    <circle cx="0" cy="-110" r="46" fill="#4fb3ff" stroke="${INK}" stroke-width="4"/>
    <path d="M-40 -140 Q0 -200 40 -140 Z" fill="#7b4cc2" stroke="${INK}" stroke-width="4"/><circle cx="0" cy="-160" r="8" fill="#ffd23f" stroke="${INK}" stroke-width="2"/>
    <ellipse cx="-14" cy="-114" rx="7" ry="9" fill="#fff" stroke="${INK}" stroke-width="2.5"/><ellipse cx="14" cy="-114" rx="7" ry="9" fill="#fff" stroke="${INK}" stroke-width="2.5"/>
    <circle cx="-12" cy="-112" r="3.5" fill="${INK}"/><circle cx="16" cy="-112" r="3.5" fill="${INK}"/>
    <path d="M-18 -88 Q0 -70 18 -88" stroke="${INK}" stroke-width="4" fill="none" stroke-linecap="round"/>
    <path d="M-14 -96 Q-30 -104 -40 -92 M14 -96 Q30 -104 40 -92" stroke="${INK}" stroke-width="5" fill="none" stroke-linecap="round"/></g>`;
}
function sparkle(x, y, r, c = '#fff6b0', rot = 0) {
  return `<path transform="translate(${x} ${y}) rotate(${rot}) scale(${r / 10})" d="M0 -10 Q1.5 -1.5 10 0 Q1.5 1.5 0 10 Q-1.5 1.5 -10 0 Q-1.5 -1.5 0 -10Z" fill="${c}"/>`;
}
function spellBurst(x, y, t, p) {   // glitter swirl around a point
  let s = `<circle cx="${x}" cy="${y}" r="${60 + 40 * Math.sin(t * 8)}" fill="#fff3a0" opacity=".35"/>`;
  for (let i = 0; i < 18; i++) {
    const a = i / 18 * Math.PI * 2 + t * 3, d = 40 + ((t * 120 + i * 23) % 160);
    s += sparkle(x + Math.cos(a) * d, y + Math.sin(a) * d, 7 + rnd(i) * 9, ['#fff6b0', '#ff9ff3', '#7fd8ff', '#b6ff9e'][i % 4], t * 90 + i * 20);
  }
  return s;
}
function castle(x, y) {
  const wall = tint('#e9d8ff'), roof = tint('#7b4cc2'), win = L.tint > .3 ? '#ffd56b' : tint('#5a7bd6');
  const tower = (tx, h, w) => `<rect x="${tx - w / 2}" y="${-h}" width="${w}" height="${h}" fill="${wall}" stroke="${INK}" stroke-width="4"/>
    <path d="M${tx - w / 2 - 15} ${-h} L${tx} ${-h - w * 1.4} L${tx + w / 2 + 15} ${-h} Z" fill="${roof}" stroke="${INK}" stroke-width="4"/>
    <path d="M${tx} ${-h - w * 1.4} v-40 l30 12 l-30 12" fill="#ff70a6" stroke="${INK}" stroke-width="3"/>
    <path d="M${tx - 14} ${-h + 120} v-40 a14 14 0 0 1 28 0 v40z" fill="${win}" stroke="${INK}" stroke-width="3"/>`;
  return `<g transform="translate(${x} ${y})">${tower(-420, 620, 150)}${tower(420, 620, 150)}${tower(-200, 480, 120)}${tower(200, 480, 120)}
    <rect x="-330" y="-420" width="660" height="420" fill="${wall}" stroke="${INK}" stroke-width="5"/>${tower(0, 820, 190)}
    <path d="M-80 0 v-170 a80 80 0 0 1 160 0 v170z" fill="${tint('#8d5a3b')}" stroke="${INK}" stroke-width="5"/>
    ${[-230, 230].map(wx => `<path d="M${wx - 30} -230 v-60 a30 30 0 0 1 60 0 v60z" fill="${win}" stroke="${INK}" stroke-width="3"/>`).join('')}</g>`;
}
function magicLamp(x, y, t) {
  return `<g transform="translate(${x} ${y})"><circle cx="0" cy="-40" r="${70 + 8 * Math.sin(t * 4)}" fill="#ffd23f" opacity=".2"/>
    <path d="M-60 -10 Q-60 -60 0 -60 Q50 -60 60 -30 L110 -60 Q100 -20 60 -10 Z" fill="#ffc233" stroke="${INK}" stroke-width="4"/>
    <path d="M-60 -30 Q-100 -40 -90 -10 Q-80 0 -58 -16" fill="none" stroke="${INK}" stroke-width="7"/>
    <ellipse cx="0" cy="-62" rx="26" ry="9" fill="#e0a100" stroke="${INK}" stroke-width="3"/><rect x="-40" y="-10" width="80" height="12" rx="5" fill="#e0a100" stroke="${INK}" stroke-width="3"/>
    ${sparkle(30, -90 - (t * 30) % 40, 9, '#fff6b0', t * 120)}${sparkle(-30, -80 - (t * 25 + 20) % 40, 7, '#fff6b0', t * 90)}</g>`;
}
function treasure(x, y, t) {
  return `<g transform="translate(${x} ${y})"><circle cx="0" cy="-70" r="110" fill="#ffd23f" opacity="${0.18 + 0.06 * Math.sin(t * 5)}"/>
    <rect x="-90" y="-80" width="180" height="80" fill="#8d5a3b" stroke="${INK}" stroke-width="5"/><path d="M-90 -80 Q0 -150 90 -80 Z" fill="#a66b45" stroke="${INK}" stroke-width="5"/>
    <rect x="-12" y="-95" width="24" height="34" rx="4" fill="#ffd23f" stroke="${INK}" stroke-width="3"/><rect x="-90" y="-60" width="180" height="12" fill="#ffd23f"/>
    ${sparkle(-50, -120, 10, '#fff6b0', t * 100)}${sparkle(55, -135, 8, '#fff', -t * 80)}</g>`;
}
function mushroom(x, y, s, c) {
  return `<g transform="translate(${x} ${y}) scale(${s})"><circle cx="0" cy="-50" r="60" fill="${c}" opacity=".18"/><rect x="-8" y="-40" width="16" height="40" fill="#f3e9d2" stroke="${INK}" stroke-width="3"/>
    <path d="M-40 -38 Q0 -90 40 -38 Z" fill="${c}" stroke="${INK}" stroke-width="3"/><circle cx="-12" cy="-55" r="5" fill="#fff"/><circle cx="12" cy="-48" r="4" fill="#fff"/></g>`;
}

function ghostState(c, sc, t) {
  const { p } = sc;
  let x = sx(c.x), op = 0.88, eyes = false, rise = 0;
  const tx = c.to_x == null ? null : sx(c.to_x);
  if (tx != null) x = lerp(x, tx, ease(seg(p, 0.05, 0.9)));
  if (c.action === 'appear') op = 0.88 * ease(seg(p, 0, 0.45)) * (Math.sin(t * 40) > -0.6 || p > 0.5 ? 1 : 0.2);
  if (c.action === 'vanish') op = 0.88 * (1 - ease(seg(p, 0.3, 0.75)));
  if (['shocked', 'angry', 'scared'].includes(c.expression) || c.action === 'approach') eyes = p > 0.4;
  const flip = c.facing === 'left' ? -1 : c.facing === 'right' ? 1 : (x > 1080 ? -1 : 1);
  return { x, op, eyes, rise, flip };
}

// ---------------------------------------------------------------- settings
function tree(x, y, s = 1) {
  return `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-14" y="-160" width="28" height="160" fill="${tint('#7a4e2d')}" stroke="${INK}" stroke-width="3"/>
    <circle cx="0" cy="-190" r="70" fill="${tint('#3f9b4b')}" stroke="${INK}" stroke-width="3"/><circle cx="-50" cy="-150" r="50" fill="${tint('#4fb35c')}" stroke="${INK}" stroke-width="3"/><circle cx="50" cy="-150" r="50" fill="${tint('#3a8f45')}" stroke="${INK}" stroke-width="3"/></g>`;
}
function deadTree(x, y, s = 1) {
  return `<g transform="translate(${x} ${y}) scale(${s})" fill="none" stroke="#120f18" stroke-linecap="round">
    <path d="M0 0 L4 -200 M2 -120 L-60 -190 M3 -160 L60 -230 M-30 -160 L-70 -170 M30 -205 L40 -260 M4 -200 L-20 -260" stroke-width="16"/></g>`;
}
function pine(x, y, s, c) {
  return `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-10" y="-40" width="20" height="40" fill="#2a1d14"/>
    <path d="M0 -300 L-70 -150 L-40 -150 L-100 -40 L100 -40 L40 -150 L70 -150 Z" fill="${c}"/></g>`;
}
function hut(x, y) {
  return `<g transform="translate(${x} ${y})"><rect x="-120" y="-150" width="240" height="150" fill="${tint('#c98b5a')}" stroke="${INK}" stroke-width="4"/>
    <path d="M-150 -140 L0 -260 L150 -140 Z" fill="${tint('#b8862b')}" stroke="${INK}" stroke-width="4"/>
    <rect x="-30" y="-95" width="60" height="95" fill="${tint('#5b3a26')}" stroke="${INK}" stroke-width="3"/>
    <rect x="55" y="-110" width="45" height="40" fill="${L.tint > .4 ? '#ffcf6b' : tint('#3b2a1a')}" stroke="${INK}" stroke-width="3"/></g>`;
}
function car(x, y, c = '#e63946') {
  return `<g transform="translate(${x} ${y})"><path d="M-150 -30 L-150 -80 L-90 -85 L-55 -140 L70 -140 L110 -85 L150 -78 L150 -30 Z" fill="${tint(c)}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
    <path d="M-45 -128 L-5 -128 L-5 -88 L-75 -88 Z M8 -128 L62 -128 L92 -88 L8 -88 Z" fill="${tint('#bfe6ff')}" stroke="${INK}" stroke-width="3"/>
    <circle cx="-90" cy="-25" r="30" fill="${INK}"/><circle cx="-90" cy="-25" r="13" fill="#999"/><circle cx="95" cy="-25" r="30" fill="${INK}"/><circle cx="95" cy="-25" r="13" fill="#999"/>
    ${L.tint > .4 ? `<path d="M150 -70 L420 -120 L420 -10 Z" fill="#fff6c2" opacity=".25"/>` : ''}</g>`;
}
function lampPost(x, y) {
  const on = L.tint > 0.15;
  return `<g transform="translate(${x} ${y})"><rect x="-6" y="-330" width="12" height="330" fill="${tint('#3a3f55')}"/>
    <path d="M0 -330 Q40 -350 60 -320" stroke="${tint('#3a3f55')}" stroke-width="10" fill="none"/><rect x="45" y="-322" width="32" height="18" rx="4" fill="${on ? '#fff3b0' : '#ccc'}"/>
    ${on ? `<path d="M61 -305 L-40 0 L160 0 Z" fill="#fff3b0" opacity=".13"/><circle cx="61" cy="-312" r="40" fill="#fff3b0" opacity=".25"/>` : ''}</g>`;
}
function rock(x, y) { return `<path transform="translate(${x} ${y})" d="M-70 0 Q-60 -60 -10 -70 Q50 -66 70 0 Z" fill="${tint('#8d8f9e')}" stroke="${INK}" stroke-width="4"/>`; }
function campfire(x, y, t) {
  const f = 1 + Math.sin(t * 17) * .08;
  return `<g transform="translate(${x} ${y})"><circle cx="0" cy="-60" r="160" fill="#ffb347" opacity=".15"/>
    <path d="M-50 0 L50 -18 M-50 -18 L50 0" stroke="#5b3a26" stroke-width="14" stroke-linecap="round"/>
    <path transform="scale(1 ${f})" d="M0 -100 Q30 -50 25 -15 Q0 0 -25 -15 Q-30 -50 0 -100Z" fill="#ff7b1a"/><path transform="scale(1 ${f * 1.1})" d="M0 -60 Q15 -30 12 -12 Q0 -4 -12 -12 Q-15 -30 0 -60Z" fill="#ffe066"/></g>`;
}
function candle(x, y, t) {
  return `<g transform="translate(${x} ${y})"><circle cx="0" cy="-70" r="70" fill="#ffcf6b" opacity=".18"/><rect x="-9" y="-50" width="18" height="50" fill="#f5efe0" stroke="${INK}" stroke-width="2"/>
    <path d="M0 ${-78 + Math.sin(t * 15) * 2} Q7 -62 0 -54 Q-7 -62 0 ${-78 + Math.sin(t * 15) * 2}Z" fill="#ffb347"/></g>`;
}
function phoneViral(x, y, t) {
  let hearts = '';
  for (let i = 0; i < 6; i++) { const ph = (t * 0.6 + i / 6) % 1;
    hearts += `<path transform="translate(${70 + Math.sin(i * 2 + t) * 30} ${-260 - ph * 260}) scale(${1.4 * (1 - ph * .4)})" d="M0 6 C-12 -6 -6 -16 0 -8 C6 -16 12 -6 0 6Z" fill="#ff3b5c" opacity="${1 - ph}"/>`; }
  return `<g transform="translate(${x} ${y})"><rect x="-80" y="-330" width="160" height="300" rx="22" fill="#1b1d26" stroke="${INK}" stroke-width="5"/>
    <rect x="-68" y="-312" width="136" height="252" rx="10" fill="#2f6bff"/><circle cx="0" cy="-186" r="34" fill="#fff" opacity=".9"/>
    <path d="M-10 -204 L18 -186 L-10 -168Z" fill="#2f6bff"/><text x="0" y="-80" font-size="26" fill="#fff" text-anchor="middle">${Math.floor(1 + t * 37) % 990}K 👁</text>
    <rect x="-12" y="-30" width="24" height="30" fill="${INK}"/><rect x="-40" y="0" width="80" height="10" rx="5" fill="${INK}"/>${hearts}</g>`;
}
function tvNews(x, y, t) {
  return `<g transform="translate(${x} ${y})"><rect x="-150" y="-330" width="300" height="200" rx="14" fill="#1b1d26" stroke="${INK}" stroke-width="5"/>
    <rect x="-136" y="-316" width="272" height="150" fill="#14306b"/><rect x="-136" y="-200" width="272" height="34" fill="#e63946"/>
    <text x="0" y="-176" font-size="24" fill="#fff" text-anchor="middle" font-family="sans-serif">BREAKING NEWS</text>
    <circle cx="-100" cy="-290" r="7" fill="#ff3b3b" opacity="${0.4 + 0.6 * Math.abs(Math.sin(t * 3))}"/>
    <rect x="-90" y="-130" width="16" height="130" fill="${INK}"/><rect x="74" y="-130" width="16" height="130" fill="${INK}"/></g>`;
}
function trophy(x, y, t) {
  return `<g transform="translate(${x} ${y})"><circle cx="0" cy="-150" r="${110 + 8 * Math.sin(t * 4)}" fill="#ffd23f" opacity=".18"/>
    <rect x="-60" y="-40" width="120" height="40" rx="6" fill="#8d5a3b" stroke="${INK}" stroke-width="4"/><rect x="-14" y="-100" width="28" height="60" fill="#e0a100" stroke="${INK}" stroke-width="4"/>
    <path d="M-70 -230 L70 -230 Q66 -110 0 -100 Q-66 -110 -70 -230Z" fill="#ffc233" stroke="${INK}" stroke-width="4"/>
    <path d="M-70 -210 Q-115 -200 -100 -160 Q-90 -140 -62 -150 M70 -210 Q115 -200 100 -160 Q90 -140 62 -150" fill="none" stroke="#e0a100" stroke-width="10"/>
    ${sparkle(-40, -250, 10, '#fff', t * 90)}${sparkle(50, -200, 8, '#fff', -t * 70)}</g>`;
}
function rocket(x, y, t) {
  const f = 1 + 0.15 * Math.sin(t * 30);
  return `<g transform="translate(${x} ${y})"><rect x="-110" y="-30" width="220" height="30" fill="#7d8597" stroke="${INK}" stroke-width="4"/>
    <path d="M0 -620 Q60 -520 60 -380 L60 -120 L-60 -120 L-60 -380 Q-60 -520 0 -620Z" fill="#f2f4f8" stroke="${INK}" stroke-width="5"/>
    <path d="M-60 -200 L-110 -100 L-60 -120Z M60 -200 L110 -100 L60 -120Z" fill="#e63946" stroke="${INK}" stroke-width="4"/>
    <circle cx="0" cy="-420" r="26" fill="#5fb8ff" stroke="${INK}" stroke-width="4"/><text x="0" y="-260" font-size="30" fill="#ff7b1a" text-anchor="middle" font-family="sans-serif" transform="rotate(-90 0 -260)">INDIA</text>
    <path transform="scale(1 ${f})" d="M-40 -120 Q0 -10 40 -120Z" fill="#ffb347" opacity=".9"/></g>`;
}
const PROPS = { tree: (x, t) => tree(x, GROUND), dead_tree: (x, t) => deadTree(x, GROUND, 1.2), car: (x, t) => car(x, GROUND), lamp_post: (x, t) => lampPost(x, GROUND),
  tent: (x, t) => tent(x, GROUND + 4, tint('#ffc233'), tint('#e0a100')), rock: (x, t) => rock(x, GROUND), campfire: (x, t) => campfire(x, GROUND, t), candle: (x, t) => candle(x, GROUND - 160, t),
  magic_lamp: (x, t) => magicLamp(x, GROUND, t), treasure: (x, t) => treasure(x, GROUND, t), castle: (x, t) => castle(x, GROUND - 20),
  phone_viral: (x, t) => phoneViral(x, GROUND, t), tv_news: (x, t) => tvNews(x, GROUND, t), trophy: (x, t) => trophy(x, GROUND, t), rocket: (x, t) => rocket(x, GROUND, t) };

function moon(x, y) { return `<circle cx="${x}" cy="${y}" r="190" fill="#fff8dc" opacity=".12"/><circle cx="${x}" cy="${y}" r="80" fill="#fff6d5"/><circle cx="${x - 22}" cy="${y - 15}" r="14" fill="#e9e0bb"/><circle cx="${x + 25}" cy="${y + 20}" r="10" fill="#e9e0bb"/>`; }

// each setting: far(t) drawn with parallax, near(t) in world space. interior: no sky.
const SETTINGS = {
  mountain_snow: {
    far: () => `<path d="M-900 1350 L-500 980 L-200 1180 L150 880 L420 1080 L700 720 L980 1050 L1300 850 L1600 1100 L1900 900 L2300 1120 L2700 920 L3100 1350 Z" fill="${tint('#7d8fc4')}"/>
      <path d="M700 720 L770 860 L735 845 L700 900 L665 850 L630 870 Z M150 880 L200 950 L150 940 L110 960 Z M1900 900 L1950 980 L1900 970 L1860 990Z" fill="${tint('#ffffff')}"/>`,
    near: () => `<path d="M-900 ${GROUND - 40} Q200 ${GROUND - 80} 900 ${GROUND - 40} T3100 ${GROUND - 40} L3100 3000 L-900 3000Z" fill="${tint('#d6def0')}"/><rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#f3f6ff')}"/>`,
    cold: true,
  },
  city: {
    far: t => { let s = ''; for (let i = 0; i < 26; i++) { const x = -900 + i * 160, h = 380 + rnd(i) * 520; s += `<rect x="${x}" y="${GROUND - 120 - h}" width="150" height="${h}" fill="${tint('#4a5578')}"/>`; } return s; },
    near: t => {
      let s = '';
      for (let i = 0; i < 18; i++) {
        const x = -800 + i * 230, h = 300 + rnd(i + 40) * 420, c = ['#6c7aa1', '#8b6f9e', '#5f8aa6', '#a07a6a'][i % 4];
        s += `<rect x="${x}" y="${GROUND - 60 - h}" width="210" height="${h}" fill="${tint(c)}" stroke="${INK}" stroke-width="3"/>`;
        for (let r = 0; r < Math.floor(h / 70) - 1; r++) for (let k = 0; k < 3; k++) {
          const lit = L.tint > .3 ? rnd(i * 31 + r * 7 + k) > .45 : false;
          s += `<rect x="${x + 22 + k * 62}" y="${GROUND - 20 - h + 30 + r * 70}" width="40" height="42" fill="${lit ? '#ffd56b' : tint('#cfe6ff')}" opacity=".95"/>`;
        }
      }
      s += `<rect x="-900" y="${GROUND - 60}" width="4000" height="60" fill="${tint('#b9b4ad')}"/><rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#3d3f4a')}"/>`;
      for (let i = 0; i < 14; i++) s += `<rect x="${-800 + i * 300}" y="${GROUND + 110}" width="150" height="16" fill="${tint('#e8e8e8')}"/>`;
      for (let i = 0; i < 6; i++) s += lampPost(-500 + i * 640, GROUND);
      return s;
    },
  },
  village: {
    far: () => `<path d="M-900 1250 Q-400 1050 100 1200 Q600 1080 1100 1210 Q1700 1060 2300 1200 Q2800 1100 3100 1250 L3100 1500 L-900 1500Z" fill="${tint('#6fbf6b')}"/>`,
    near: t => `<rect x="-900" y="${GROUND - 120}" width="4000" height="140" fill="${tint('#8fd16b')}"/>
      ${hut(-250, GROUND - 40)}${hut(1600, GROUND - 40)}${tree(250, GROUND - 30, 0.9)}${tree(2350, GROUND - 30, 1)}
      <rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#c9a26b')}"/><path d="M-900 ${GROUND} L3100 ${GROUND}" stroke="${tint('#a8854f')}" stroke-width="5"/>`,
  },
  haveli: {
    far: () => `${deadTree(-200, GROUND - 60, 1.3)}${deadTree(2500, GROUND - 60, 1.5)}`,
    near: t => {
      const lit = k => (Math.sin(t * 3 + k) > 0.6 ? '#ffb347' : '#3b2a1a');
      let s = `<g transform="translate(1080 ${GROUND - 40})">
        <rect x="-560" y="-640" width="1120" height="640" fill="#2a2433" stroke="${INK}" stroke-width="5"/>
        <path d="M-620 -630 L0 -900 L620 -630 Z" fill="#1c1824" stroke="${INK}" stroke-width="5"/>
        <rect x="-760" y="-470" width="220" height="470" fill="#241f2d" stroke="${INK}" stroke-width="5"/><rect x="540" y="-470" width="220" height="470" fill="#241f2d" stroke="${INK}" stroke-width="5"/>
        <path d="M-780 -460 L-650 -560 L-520 -460Z M520 -460 L650 -560 L780 -460Z" fill="#1c1824" stroke="${INK}" stroke-width="4"/>`;
      for (let i = 0; i < 4; i++) s += `<path d="M${-440 + i * 260} -330 v-150 a60 60 0 0 1 120 0 v150z" fill="${i === 2 ? lit(i) : '#14111b'}" stroke="${INK}" stroke-width="4"/>`;
      s += `<path d="M-90 0 v-230 a90 90 0 0 1 180 0 v230z" fill="#0d0b12" stroke="${INK}" stroke-width="5"/>
        <path d="M-20 -560 L20 -560 L20 -520 L-20 -520Z" fill="#ffb347" opacity="${0.5 + 0.5 * Math.sin(t * 2)}"/></g>`;
      for (let i = 0; i < 40; i++) s += `<line x1="${-700 + i * 50}" y1="${GROUND - 10}" x2="${-700 + i * 50}" y2="${GROUND - 120}" stroke="#0d0b12" stroke-width="7"/>`;
      s += `<rect x="-900" y="${GROUND - 120}" width="4000" height="8" fill="#0d0b12"/><rect x="-900" y="${GROUND}" width="4000" height="1500" fill="#1d2a22"/>`;
      return s;
    },
    spooky: true,
  },
  station: {   // Indian railway platform: a long train behind, canopy roof, pillars, name board, bench
    far: t => { let s = ''; for (let i = 0; i < 22; i++) { const x = -900 + i * 190, h = 260 + rnd(i + 9) * 360; s += `<rect x="${x}" y="${GROUND - 330 - h}" width="170" height="${h}" fill="${tint('#4a5578')}"/>`; } return s; },
    near: t => {
      let s = '';
      // train coaches (Indian Railways blue) on the track behind the platform
      for (let i = 0; i < 7; i++) {
        const x = -900 + i * 560;
        s += `<rect x="${x}" y="${GROUND - 470}" width="540" height="300" rx="26" fill="${tint('#2b5aa8')}" stroke="${INK}" stroke-width="6"/>
          <rect x="${x}" y="${GROUND - 300}" width="540" height="22" fill="${tint('#f2f2f2')}"/>
          <rect x="${x + 470}" y="${GROUND - 440}" width="52" height="250" fill="${tint('#1d3f7a')}" stroke="${INK}" stroke-width="4"/>`;
        for (let k = 0; k < 6; k++) { const lit = L.tint > .3 && rnd(i * 13 + k) > .3;
          s += `<rect x="${x + 28 + k * 72}" y="${GROUND - 430}" width="54" height="70" rx="8" fill="${lit ? '#ffd56b' : tint('#cfe6ff')}" stroke="${INK}" stroke-width="3"/>
            <line x1="${x + 28 + k * 72}" y1="${GROUND - 395}" x2="${x + 82 + k * 72}" y2="${GROUND - 395}" stroke="${INK}" stroke-width="3"/>`; }
      }
      // canopy roof and pillars
      s += `<rect x="-900" y="${GROUND - 900}" width="4000" height="60" fill="${tint('#8a4b2a')}" stroke="${INK}" stroke-width="5"/>
        <path d="M-900 ${GROUND - 840} L3100 ${GROUND - 840} L3100 ${GROUND - 810} L-900 ${GROUND - 810}Z" fill="${tint('#6b3a20')}"/>`;
      for (let i = 0; i < 9; i++) s += `<rect x="${-700 + i * 460}" y="${GROUND - 840}" width="34" height="840" fill="${tint('#c9a14a')}" stroke="${INK}" stroke-width="4"/>`;
      // yellow station name board
      s += `<g transform="translate(1080 ${GROUND - 590})"><rect x="-230" y="-60" width="460" height="120" rx="8" fill="#ffd23f" stroke="${INK}" stroke-width="6"/>
          <text y="18" font-size="${Math.min(54, 760 / Math.max([...(window.STATION_NAME || TX().station)].length, 1))}" text-anchor="middle" fill="${INK}" font-weight="bold">${window.STATION_NAME || TX().station}</text>
          <rect x="-150" y="60" width="12" height="40" fill="${INK}"/><rect x="138" y="60" width="12" height="40" fill="${INK}"/></g>`;
      // platform: edge stripe and floor
      s += `<rect x="-900" y="${GROUND - 170}" width="4000" height="170" fill="${tint('#9c968c')}"/><rect x="-900" y="${GROUND - 170}" width="4000" height="16" fill="#ffd23f"/>
        <rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#7d776e')}"/>`;
      s += `<g transform="translate(560 ${GROUND})"><rect x="-120" y="-70" width="240" height="20" fill="${tint('#5b3a26')}" stroke="${INK}" stroke-width="4"/><rect x="-110" y="-50" width="12" height="50" fill="${INK}"/><rect x="98" y="-50" width="12" height="50" fill="${INK}"/></g>`;
      return s;
    },
  },
  train: {      // inside a moving coach: windows with scenery rushing past, berths, gentle rocking
    interior: true,
    near: t => {
      const bob = Math.sin(t * 9) * 3;
      let s = `<g transform="translate(0 ${bob})"><rect x="-900" y="0" width="4000" height="${GROUND}" fill="${tint('#5e8a8f')}"/>`;
      for (let i = 0; i < 9; i++) {
        const x = -800 + i * 440, wy = GROUND - 760;
        // outside view: sky band, scrolling poles and trees
        let out = `<rect x="${x}" y="${wy}" width="300" height="240" fill="${L.tint > .3 ? '#0b1026' : '#9fd3ff'}"/><rect x="${x}" y="${wy + 170}" width="300" height="70" fill="${L.tint > .3 ? '#1b2a1f' : '#6fbf6b'}"/>`;
        for (let k = 0; k < 3; k++) { const px = x + ((k * 130 - t * 900) % 300 + 300) % 300;
          out += `<rect x="${px}" y="${wy + 40}" width="10" height="200" fill="${INK}" opacity=".7"/>`; }
        s += `<clipPath id="w${i}"><rect x="${x}" y="${wy}" width="300" height="240" rx="14"/></clipPath><g clip-path="url(#w${i})">${out}</g>
          <rect x="${x}" y="${wy}" width="300" height="240" rx="14" fill="none" stroke="${INK}" stroke-width="8"/>
          <line x1="${x}" y1="${wy + 80}" x2="${x + 300}" y2="${wy + 80}" stroke="${INK}" stroke-width="5"/><line x1="${x}" y1="${wy + 160}" x2="${x + 300}" y2="${wy + 160}" stroke="${INK}" stroke-width="5"/>`;
      }
      // upper berths and seats
      s += `<rect x="-900" y="${GROUND - 1000}" width="4000" height="50" fill="${tint('#2f4f5a')}" stroke="${INK}" stroke-width="4"/>
        <rect x="-900" y="${GROUND - 240}" width="4000" height="90" fill="${tint('#2b5aa8')}" stroke="${INK}" stroke-width="5"/>
        <rect x="-900" y="${GROUND - 150}" width="4000" height="150" fill="${tint('#3a3f4a')}"/></g>
        <rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#4a4f5a')}"/>`;
      return s;
    },
  },
  room: {
    interior: true,
    near: t => {
      const wall = tint('#6b5a80'), stripe = tint('#5d4d72');
      let s = `<rect x="-900" y="0" width="4000" height="${GROUND}" fill="${wall}"/>`;
      for (let i = 0; i < 50; i++) s += `<rect x="${-900 + i * 80}" y="0" width="30" height="${GROUND}" fill="${stripe}"/>`;
      s += `<rect x="-900" y="${GROUND - 160}" width="4000" height="160" fill="${tint('#4a3b30')}"/>
        <g transform="translate(1080 ${GROUND - 560})"><rect x="-150" y="-220" width="300" height="340" fill="#0b1026" stroke="${INK}" stroke-width="10"/>
          ${moon(40, -130).replace(/r="190"/, 'r="90"')}<line x1="0" y1="-220" x2="0" y2="120" stroke="${INK}" stroke-width="8"/><line x1="-150" y1="-50" x2="150" y2="-50" stroke="${INK}" stroke-width="8"/>
          <path d="M-190 -240 Q-130 -40 -${170 + Math.sin(t * 1.5) * 15} 140 L-150 140 L-150 -240Z" fill="${tint('#7a1f2b')}" stroke="${INK}" stroke-width="4"/>
          <path d="M190 -240 Q130 -40 ${170 + Math.sin(t * 1.3) * 15} 140 L150 140 L150 -240Z" fill="${tint('#7a1f2b')}" stroke="${INK}" stroke-width="4"/></g>
        <g transform="translate(2050 ${GROUND})"><rect x="-120" y="-460" width="240" height="460" fill="${tint('#5b3a26')}" stroke="${INK}" stroke-width="6"/>
          <path d="M-120 -460 L-40 -430 L-40 -20 L-120 0Z" fill="#050408"/><circle cx="80" cy="-230" r="10" fill="#d4af37"/></g>
        <g transform="translate(150 ${GROUND})"><rect x="-200" y="-150" width="400" height="90" fill="${tint('#e8e1d4')}" stroke="${INK}" stroke-width="4"/>
          <rect x="-220" y="-260" width="30" height="260" fill="${tint('#5b3a26')}" stroke="${INK}" stroke-width="4"/><rect x="-200" y="-70" width="400" height="70" fill="${tint('#5b3a26')}" stroke="${INK}" stroke-width="4"/>
          <ellipse cx="-130" cy="-165" rx="60" ry="25" fill="#fff" stroke="${INK}" stroke-width="3"/></g>
        <g transform="translate(600 ${GROUND - 620}) rotate(${-6 + Math.sin(t * .8) * 1.5})"><rect x="-70" y="-90" width="140" height="180" fill="${tint('#d4af37')}" stroke="${INK}" stroke-width="4"/><rect x="-50" y="-70" width="100" height="140" fill="${tint('#3a3550')}"/><circle cx="0" cy="-20" r="24" fill="${tint('#bfb2a0')}"/></g>
        <rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#6b4430')}"/>`;
      for (let i = 0; i < 30; i++) s += `<line x1="-900" y1="${GROUND + 40 + i * 50}" x2="3100" y2="${GROUND + 40 + i * 50}" stroke="${tint('#5b3a26')}" stroke-width="4"/>`;
      return s;
    },
    spooky: true,
  },
  forest: {
    far: () => { let s = ''; for (let i = 0; i < 26; i++) s += pine(-900 + i * 160, GROUND - 60, 1.1 + rnd(i) * .5, tint('#2f5a4a')); return s; },
    near: t => { let s = ''; for (let i = 0; i < 14; i++) s += pine(-700 + i * 300 + rnd(i + 9) * 80, GROUND - 5, 1.5 + rnd(i + 3) * .5, tint('#3d7a5a'));
      return s + `<rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#4a5a3a')}"/><path d="M-900 ${GROUND + 40} Q1000 ${GROUND + 10} 3100 ${GROUND + 50}" stroke="${tint('#7a6a4a')}" stroke-width="60" fill="none" opacity=".6"/>`; },
    spooky: true,
  },
  palace: {
    far: () => `<path d="M-900 1300 Q-300 1150 300 1260 Q900 1150 1500 1250 Q2200 1140 3100 1300 L3100 1500 L-900 1500Z" fill="${tint('#8fd18b')}"/>`,
    near: t => `${castle(1080, GROUND - 140)}<rect x="-900" y="${GROUND - 140}" width="4000" height="160" fill="${tint('#7cc46b')}"/>
      ${tree(-150, GROUND - 120, .9)}${tree(2300, GROUND - 120, 1)}
      <rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#9ad27c')}"/><path d="M780 ${GROUND} L1380 ${GROUND} L1700 3000 L460 3000 Z" fill="${tint('#e8d3a8')}"/>`,
  },
  magic_forest: {
    far: () => { let s = ''; for (let i = 0; i < 26; i++) s += pine(-900 + i * 160, GROUND - 60, 1.1 + rnd(i) * .5, tint('#3b2f7a')); return s; },
    near: t => {
      let s = ''; for (let i = 0; i < 14; i++) s += pine(-700 + i * 300 + rnd(i + 9) * 80, GROUND - 5, 1.5 + rnd(i + 3) * .5, tint('#4b3b9a'));
      s += `<rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#3c6b5a')}"/>`;
      for (let i = 0; i < 16; i++) s += mushroom(-700 + i * 250 + rnd(i + 30) * 90, GROUND - 10 - rnd(i + 2) * 30, .55 + rnd(i) * .35, ['#ff70a6', '#7fd8ff', '#b6ff9e', '#ffd23f'][i % 4]);
      for (let i = 0; i < 40; i++) {   // fireflies
        const fx = -700 + rnd(i + 50) * 3400 + Math.sin(t * .8 + i) * 40, fy = GROUND - 80 - rnd(i + 70) * 700 + Math.cos(t * 1.1 + i) * 30;
        s += `<circle cx="${fx}" cy="${fy}" r="${4 + rnd(i) * 4}" fill="#fff6b0" opacity="${0.4 + 0.6 * Math.abs(Math.sin(t * 2 + i))}"/>`;
      }
      return s;
    },
  },
  office: {
    interior: true,
    near: t => {
      let s = `<rect x="-900" y="0" width="4000" height="${GROUND}" fill="${tint('#dfe4ea')}"/>
        <rect x="200" y="${GROUND - 900}" width="1760" height="560" fill="${tint(L.tint > .3 ? '#1b2a4a' : '#9fd3ff')}" stroke="${INK}" stroke-width="8"/>`;
      for (let i = 0; i < 12; i++) { const h = 150 + rnd(i) * 300; s += `<rect x="${230 + i * 145}" y="${GROUND - 340 - h}" width="120" height="${h}" fill="${tint('#4a5578')}" opacity=".85"/>`; }
      for (let i = 0; i < 4; i++) s += `<line x1="${200 + i * 440}" y1="${GROUND - 900}" x2="${200 + i * 440}" y2="${GROUND - 340}" stroke="${INK}" stroke-width="8"/>`;
      for (let i = 0; i < 3; i++) {
        const x = -100 + i * 1050;
        s += `<g transform="translate(${x} ${GROUND})"><rect x="-160" y="-170" width="320" height="20" fill="${tint('#8d6e4f')}" stroke="${INK}" stroke-width="4"/><rect x="-140" y="-150" width="16" height="150" fill="${tint('#6b4f36')}"/><rect x="124" y="-150" width="16" height="150" fill="${tint('#6b4f36')}"/>
          <rect x="-60" y="-300" width="140" height="100" rx="6" fill="${INK}"/><rect x="-52" y="-292" width="124" height="84" fill="${L.tint > .3 ? '#5fd0ff' : '#9fe0ff'}"/><rect x="0" y="-200" width="20" height="30" fill="${INK}"/></g>`;
      }
      s += `<rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#7d8597')}"/>`;
      return s;
    },
  },
};

// ---------------------------------------------------------------- overlays
function weather(kind, t, amount = 1) {
  let s = '';
  if (kind === 'rain') {
    for (let i = 0; i < 150; i++) {
      const sp = 1800 + rnd(i) * 900, y = ((rnd(i + 5) * 2200 + t * sp) % 2200) - 150, x = ((rnd(i + 9) * 1300 + t * 300) % 1300) - 110;
      s += `<line x1="${x}" y1="${y}" x2="${x - 14}" y2="${y + 55}" stroke="#bcd7ff" stroke-width="3" opacity=".55"/>`;
    }
  } else if (kind === 'snow' || kind === 'blizzard') {
    const storm = kind === 'blizzard' ? 1 : 0.25, n = Math.round(120 * storm) + 30;
    for (let i = 0; i < n; i++) {
      const sp = 240 + rnd(i) * 380, drift = 260 * storm + 40;
      const y = ((rnd(i + 11) * 2100 + t * sp) % 2100) - 90, x = 1240 - ((rnd(i + 23) * 1400 + t * drift + Math.sin(t + i) * 20) % 1400);
      const r = 2 + rnd(i + 41) * 4, len = storm * 15;
      s += len > 3 ? `<line x1="${x}" y1="${y}" x2="${x + len * .6}" y2="${y - len}" stroke="#fff" stroke-width="${r}" stroke-linecap="round" opacity=".8"/>` : `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" opacity=".85"/>`;
    }
  }
  return s;
}
function fogLayer(t) {
  let s = '';
  for (let i = 0; i < 14; i++) s += `<ellipse cx="${((rnd(i) * 3600 + t * (25 + rnd(i + 2) * 30)) % 3600) - 700}" cy="${GROUND - 40 - rnd(i + 4) * 160}" rx="${300 + rnd(i + 6) * 200}" ry="${60 + rnd(i + 8) * 40}" fill="#dfe6ff" opacity="${0.07 + rnd(i + 3) * 0.08}"/>`;
  return s;
}
function pill(text, y, t, delay = 0) {
  const w = Math.min(1000, 60 + [...text].length * 25), k = back(clamp((t - delay) / 0.5));
  return `<g transform="translate(540 ${y}) scale(${k})"><rect x="${-w / 2}" y="-42" width="${w}" height="76" rx="38" fill="#0d1224" opacity=".85" stroke="#ffffff33" stroke-width="2"/>
    <circle cx="${-w / 2 + 40}" cy="-4" r="11" fill="#ff3b3b" opacity="${0.5 + 0.5 * Math.abs(Math.sin(t * 3))}"/>
    <text x="16" y="9" font-size="36" fill="#fff" text-anchor="middle">${text}</text></g>`;
}

// channel handle watermark: small, semi-transparent, hops between corners every 8 s so it can't simply be cropped out
function watermark(t) {
  const h = window.HANDLE; if (!h) return '';
  const spots = [[1000, 420, 'end'], [60, 1250, 'start'], [80, 420, 'start']];   // clear of captions and the app's buttons
  const i = Math.floor(t / 8) % spots.length, k = t % 8, op = 0.55 * Math.min(1, k / 0.4, (8 - k) / 0.4);
  const [x, y, anchor] = spots[i];
  return `<text x="${x}" y="${y}" font-size="34" text-anchor="${anchor}" fill="#fff" opacity="${op}" stroke="#000" stroke-width="5" paint-order="stroke" font-family="Arial, sans-serif">${h}</text>`;
}

// on-screen words per language (episode.language)
const I18N = {
  hi: { part: 'Part', soon: n => `Part ${n} जल्द...`, end: 'समाप्त', follow: 'Follow करें', like: 'Like करें', share: 'Share करें', station: 'स्टेशन', latin: false },
  en: { part: 'Part', soon: n => `Part ${n} coming soon...`, end: 'The End', follow: 'Follow', like: 'Like', share: 'Share', station: 'Station', latin: true },
  de: { part: 'Teil', soon: n => `Teil ${n} kommt bald...`, end: 'Ende', follow: 'Folgen', like: 'Liken', share: 'Teilen', station: 'Bahnhof', latin: true } };
// Hindi end card by platform: YouTube asks to subscribe and press the bell, Instagram to follow, like and share
const NEXT_HI = { youtube: ['आगे क्या होता है,', 'देखने के लिए सब्सक्राइब कीजिए'], instagram: ['आगे क्या होता है,', 'देखने के लिए फॉलो कीजिए'] };
const TX = () => I18N[(window.EP && window.EP.language) || 'hi'] || I18N.hi;
const SERIAL = () => window.EP && window.EP.total_parts > 1;     // one-video stories show no part label

// big colourful story title (top) + "Part N" stamp for the first ~1.8 s
const TITLE_COLORS = { horror: ['#ff3b3b', '#ff9a1a'], true_story: ['#ffe14d', '#ff8a00'], trending: ['#4de1ff', '#2f7bff'], magic: ['#ff9ff3', '#a259ff'] };
function titleBlock(EP, t) {
  const [c1, c2] = TITLE_COLORS[EP.series_type] || TITLE_COLORS.true_story;
  const n = [...EP.story_title].length, cw = TX().latin ? 0.6 : 0.52, fs = clamp((TX().latin ? 1450 : 1350) / Math.max(n, 1), 64, 104), w = Math.min(900, n * fs * cw + 80);   // fits under TikTok/Reels top bar, inside the side margins
  const k = back(clamp((t - 0.1) / 0.45)), wob = Math.sin(t * 2.2) * 1.0, pulse = 1 + 0.015 * Math.sin(t * 3);
  const badgeK = SERIAL() ? back(clamp((t - 1.55) / 0.35)) : 0;
  return `<defs><linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs>
    <g transform="translate(540 285) rotate(${wob}) scale(${k * pulse})">
      <rect x="${-w / 2}" y="${-fs * 0.95}" width="${w}" height="${fs * 1.3}" rx="${fs * 0.3}" fill="#0b0618" opacity=".78" stroke="${c1}" stroke-width="7"/>
      <text y="${fs * 0.08}" font-size="${fs}" font-weight="900" text-anchor="middle" fill="#000" opacity=".55" transform="translate(7 8)">${EP.story_title}</text>
      <text y="${fs * 0.08}" font-size="${fs}" font-weight="900" text-anchor="middle" fill="url(#tg)" stroke="#120a0a" stroke-width="${fs * 0.14}" stroke-linejoin="round" paint-order="stroke">${EP.story_title}</text></g>
    <g transform="translate(540 ${285 + fs * 0.62}) scale(${badgeK})"><rect x="-105" y="-36" width="210" height="68" rx="18" fill="${c1}" stroke="#120a0a" stroke-width="6"/>
      <text y="15" font-size="46" fill="#fff" text-anchor="middle" stroke="#120a0a" stroke-width="6" paint-order="stroke">${TX().part} ${EP.part}</text></g>`;
}
function partStamp(EP, t) {
  if (t > 1.9 || !SERIAL()) return '';
  const [c1, c2] = TITLE_COLORS[EP.series_type] || TITLE_COLORS.true_story;
  const inK = back(clamp(t / 0.35)), out = seg(t, 1.35, 1.75);
  const sc = inK * (1 - out * 0.75), y = lerp(860, 300, ease(out)), op = 1 - seg(t, 1.6, 1.85);
  const shake = t < 0.5 ? Math.sin(t * 70) * 8 * (1 - t / 0.5) : 0;
  return `<rect width="1080" height="1920" fill="#000" opacity="${0.55 * (1 - out)}"/>
    <g transform="translate(${540 + shake} ${y}) scale(${sc}) rotate(${-6 * (1 - out)})" opacity="${op}">
      <rect x="-330" y="-150" width="660" height="230" rx="40" fill="${c1}" stroke="#120a0a" stroke-width="12"/>
      <rect x="-310" y="-130" width="620" height="190" rx="30" fill="none" stroke="#fff" stroke-width="6" stroke-dasharray="26 18" opacity=".7"/>
      <text y="30" font-size="170" fill="#fff" text-anchor="middle" stroke="#120a0a" stroke-width="16" paint-order="stroke">${TX().part} ${EP.part}</text></g>`;
}

// ---------------------------------------------------------------- frame
// ---------------------------------------------------------------- cinematic layers
const GRADE = { day: ['#ffb36b', 0.07, '#2b6cff', 0.05], dusk: ['#ff6a3d', 0.16, '#5b2b8c', 0.14], night: ['#1fa3a3', 0.10, '#0b1240', 0.22] };
function grade(time) {           // warm top / cool bottom colour grade
  const [c1, a1, c2, a2] = GRADE[time] || GRADE.night;
  return `<defs><linearGradient id="grd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c1}" stop-opacity="${a1}"/>
    <stop offset=".5" stop-color="${c1}" stop-opacity="0"/><stop offset="1" stop-color="${c2}" stop-opacity="${a2}"/></linearGradient></defs>
    <rect width="1080" height="1920" fill="url(#grd)"/>`;
}
function godRays(t, time) {
  if (time === 'night') return '';
  const c = time === 'dusk' ? '#ffd08a' : '#fffbe0';
  let s = '';
  for (let i = 0; i < 5; i++) {
    const x = 120 + i * 210 + Math.sin(t * 0.3 + i) * 40, w = 70 + rnd(i + 3) * 90;
    s += `<path d="M${x - 260} -40 L${x - 260 + w} -40 L${x + 260 + w * 2} 1500 L${x + 260} 1500 Z" fill="${c}" opacity="${0.05 + 0.03 * Math.sin(t * 0.8 + i * 2)}"/>`;
  }
  return s;
}
let GRAIN = '';
function grain(t) {              // light film grain: cheap random specks, new pattern every 2 frames
  const f = Math.floor(t * 15);
  let s = '';
  for (let i = 0; i < 220; i++) {
    const x = rnd(i * 7 + f * 131) * 1080, y = rnd(i * 13 + f * 71) * 1920, w = 2 + rnd(i + f) * 3;
    s += `<rect x="${x}" y="${y}" width="${w}" height="${w}" fill="${i % 2 ? '#fff' : '#000'}" opacity=".10"/>`;
  }
  return s;
}
// blurred foreground silhouettes that slide faster than the world: 2D parallax that reads as 3D depth
function foreground(setting, cx, z, t) {
  const shapes = {
    forest: i => `<path d="M0 0 Q60 -260 20 -520 Q120 -300 150 0 Z" fill="#0d1a12"/><ellipse cx="60" cy="-520" rx="120" ry="90" fill="#0f2416"/>`,
    magic_forest: i => `<path d="M0 0 Q60 -260 20 -520 Q120 -300 150 0 Z" fill="#160f2e"/><ellipse cx="60" cy="-520" rx="120" ry="90" fill="#1f1646"/>`,
    village: i => i % 2 ? `<path d="M0 0 Q40 -160 10 -300 M30 0 Q90 -200 70 -330 M60 0 Q120 -150 140 -260" stroke="#2e4a1d" stroke-width="16" fill="none" stroke-linecap="round"/>`
                        : `<ellipse cx="60" cy="-40" rx="170" ry="80" fill="#3b2a1a"/>`,
    mountain_snow: i => `<path d="M-60 0 Q0 -200 120 -230 Q230 -180 260 0 Z" fill="#dfe6f7"/>`,
    city: i => i % 2 ? `<rect x="0" y="-700" width="44" height="700" fill="#14161f"/><rect x="-30" y="-720" width="110" height="24" fill="#14161f"/>`
                     : `<rect x="-40" y="-120" width="260" height="120" rx="20" fill="#1a1c26"/>`,
    palace: i => `<ellipse cx="60" cy="-60" rx="180" ry="110" fill="#24461f"/>`,
    cave: i => `<path d="M0 0 L60 -420 L120 0 Z" fill="#120e1e"/>`,
    mine: i => `<path d="M-40 0 Q0 -260 60 -430 Q130 -250 170 0 Z" fill="#140e0a"/>`,
    sky: i => `<g fill="#ffffff"><circle cx="0" cy="-60" r="120"/><circle cx="140" cy="-40" r="100"/></g>`,
    haveli: i => `<path d="M0 0 L10 -380 M10 -250 L-60 -330 M8 -300 L70 -380" stroke="#07060b" stroke-width="22" stroke-linecap="round"/>`,
    room: i => i % 2 ? `<rect x="0" y="-900" width="140" height="900" fill="#1a1020"/>` : `<rect x="-40" y="-260" width="300" height="260" rx="30" fill="#1d1418"/>`,
    office: i => `<rect x="0" y="-380" width="60" height="380" fill="#1b2230"/><ellipse cx="30" cy="-420" rx="110" ry="70" fill="#1f3b2a"/>`,
  }[setting];
  if (!shapes) return '';
  let s = '';
  const period = 3400, speed = 1.7 * z;
  for (let i = 0; i < 2; i++) {                      // two shapes, low in the frame, sliding past the corners
    const x = ((i * 1700 - cx * speed) % period + period) % period - 600;
    s += `<g transform="translate(${x} ${2080 + i * 30}) scale(${0.85 + i * 0.2})">${shapes(i)}</g>`;
  }
  return `<g filter="url(#fgblur)" opacity=".85">${s}</g>`;
}

function render(t) {
  { const s0 = sceneAt(t), e0 = window.EP.scenes[s0.i].effects || []; window.FROZEN = 0;      // slow motion / freeze-frame
    if (e0.includes('slowmo')) t = s0.a + s0.dt * .5;
    if (e0.includes('freeze') && s0.p > .5) { window.FROZEN = s0.dt - s0.dur * .5; t = s0.a + s0.dur * .5; } }
  const EP = window.EP, S = window.SCENES, sc = sceneAt(t), spec = EP.scenes[sc.i];
  const set = (window.HUMAN_ON() && EP.series_type !== 'horror' && HSETS[spec.setting]) || SETTINGS[spec.setting] || SETTINGS.village;
  // station name board: the latest station scene's card, e.g. "बुरहानपुर"
  window.STATION_NAME = ''; for (let i = 0; i <= sc.i; i++) { const s_ = EP.scenes[i]; if (s_.setting === 'station' && s_.card) window.STATION_NAME = s_.card; }
  L = LIGHT[spec.time] || LIGHT.night;
  if (window.HUMAN_ON() && EP.series_type !== 'horror') L = { ...L, ...(L.tint > .4 ? { tint: .34, top: '#0d1a4a', bot: '#3f4fa8' } : L.tint > .1 ? { tint: .1, top: '#5a3fa0', bot: '#ff9a5c' } : { top: '#38a9f5', bot: '#c9efff' }) };      // clear, colourful light
  window.SC = sc; window.SP = spec;
  const cast = Object.fromEntries(EP.cast.map(c => [c.id, c]));
  const fx_ = spec.effects || [];

  // actors
  const actors = (spec.characters || []).filter(c => cast[c.id]).map(c => {
    const cm = cast[c.id];
    if (cm.kind === 'ghost' || cm.kind === 'genie') return { id: c.id, ghost: true, tall: true, genie: cm.kind === 'genie', action: c.action, ...ghostState(c, sc, t) };
    if (cm.kind === 'dragon') return { id: c.id, ghost: true, tall: cm.look.age !== 'child', dragon: true, baby: cm.look.age === 'child', look: cm.look, action: c.action, ...dragonState(c, sc, t) };
    if (cm.kind === 'robot' && cm.look.age === 'child') return { id: c.id, ghost: true, bot: true, baby: true, look: cm.look, action: c.action, ...frogState(c, sc, t) };
    if (cm.kind === 'frog') return { id: c.id, ghost: true, frog: true, look: cm.look, action: c.action, ...frogState(c, sc, t) };
    const a = { id: c.id, look: cm.kind === 'wizard' ? { ...cm.look, hair: 'wizhat' } : cm.look, robot: cm.kind === 'robot',
      fairy: cm.kind === 'fairy', wizard: cm.kind === 'wizard', action: c.action, stone: stoneK(c, sc), ...actorState(c, sc, t) };
    if (a.fairy) {                 // fairies always hover, legs dangling, wand ready
      if (!['sit', 'sleep', 'lie', 'fall', 'kneel', 'cry', 'get_up'].includes(c.action)) {
        a.lift = Math.max(a.lift, 120 + Math.sin(t * 2.6 + 1) * 16);
        if (!['walk', 'run'].includes(c.action)) { a.P.tA = -14; a.P.sA = 30; a.P.tB = 6; a.P.sB = 38; }
        if (c.action !== 'cast_spell' && c.action !== 'point') { a.P.uA = -70 + Math.sin(t * 2) * 10; a.P.fA = -55; }
      }
    }
    return a;
  });
  // characters in one scene always stand close enough to stay big on screen (max ~320 px apart: a vertical frame is narrow)
  window.ACT = Object.fromEntries(actors.map(a => [a.id, a]));
  if (actors.length > 1 && !spec.view) {
    const xs = actors.map(a => a.x), mid = (Math.min(...xs) + Math.max(...xs)) / 2, spread = Math.max(...xs) - Math.min(...xs);
    const far_ = window.HUMAN_ON() && actors.every(a => !a.ghost) && actors.length < 3 ? 205 : 260; if (spread > far_) for (const a of actors) a.x = mid + (a.x - mid) * far_ / spread;
  }
  const focus = actors.find(a => a.id === spec.focus) || actors[0];
  const avgX = actors.length ? actors.reduce((s, a) => s + a.x, 0) / actors.length : 1080;
  const fX = focus ? focus.x : 1080, k = ease(sc.p);

  // camera
  let cx, cy, z;
  switch (spec.camera) {
    case 'wide': cx = avgX; cy = GROUND - 240; z = lerp(1.35, 1.5, k); break;
    case 'close': cx = fX + 10;
      if (focus && focus.frog) { cy = GROUND - 90; z = lerp(2.6, 2.9, k); }
      else if (focus && focus.dragon && !focus.baby) { cx = fX + 140 * focus.flip; cy = GROUND - focus.lift - 320; z = lerp(1.6, 1.8, k); }
      else if (focus && focus.ghost) { cy = GROUND - 330; z = lerp(1.75, 1.95, k); }
      else if (focus && focus.lift) { cy = GROUND - focus.lift - 190; z = lerp(2.3, 2.6, k); }                    // genies/ghosts are tall: frame the face
      else { cy = GROUND - (focus && focus.P ? focus.P.hipH + 100 : 180); z = lerp(2.45, 2.75, k); } break;
    case 'zoom_in': cx = lerp(avgX, fX + 10, k); cy = lerp(GROUND - 280, GROUND - 170, k); z = lerp(1.2, 2.4, k); break;
    case 'pan': cx = lerp(fX - 380, fX + 380, k); cy = GROUND - 180; z = 1.35; break;
    case 'follow': cx = fX + 60; cy = GROUND - 150; z = 1.55; break;
    case 'zoom_out': cx = lerp(fX + 10, avgX, k); cy = lerp(GROUND - 190, GROUND - 300, k); z = lerp(2.6, 1.15, k); break;      // reveal
    case 'crane_up': cx = avgX; cy = lerp(GROUND - 40, GROUND - 480, k); z = lerp(1.6, 1.2, k); break;                         // rise up and away
    case 'crane_down': cx = fX; cy = lerp(GROUND - 620, GROUND - 170, k); z = lerp(1.15, 1.7, k); break;                       // descend onto the subject
    case 'dolly': cx = lerp(fX - 300, fX + 220, k); cy = GROUND - 170; z = lerp(1.65, 1.95, k); break;                          // sideways track + push
    case 'crash_zoom': { const q = easeOut(seg(sc.p, 0.02, 0.22)); cx = lerp(avgX, fX + 10, q); cy = lerp(GROUND - 280, GROUND - 175, q); z = lerp(1.15, 2.7, q); break; }
    case 'orbit': cx = fX + Math.sin(sc.p * Math.PI - Math.PI / 2) * 260; cy = GROUND - 170; z = 1.7 + 0.15 * Math.sin(sc.p * Math.PI); break;
    default: cx = fX + 10; cy = GROUND - 150; z = lerp(1.55, 1.72, k);
  }
  const HU = window.HUMAN_ON(), hum = focus && !focus.ghost && !focus.robot && focus.look ? focus : null;
  const camP = HU && sc.i === S.length - 1 ? clamp(sc.dt / Math.max(1.5, sc.dur - 2.9)) : sc.p, kg = HU ? glide(camP) : k;      // the last move finishes before the end card
  if (HU && hum) [cx, cy, z] = humanCam(spec.camera, hum, avgX, kg, camP, sc.i % 2 ? 1 : -1);
  if (HU && hum && (spec.props || []).length && !['close', 'crash_zoom'].includes(spec.camera)) { z = Math.min(z, 2.3); cy = Math.min(cy, GROUND - 170); }
  // big dragons: frame the head (and the fire), not the belly
  if (focus && focus.dragon && !focus.baby && spec.camera !== 'close') { cy = Math.min(cy, GROUND - focus.lift - 300); z = Math.min(z, 1.55); cx = focus.x + 170 * focus.flip; }
  // dialogue: the camera moves in on whoever is speaking (over-the-shoulder style)
  const spk = actors.find(a => a.id === spec.speaker);
  const company = HU && (actors.length > 1 || (spec.props || []).length > 0);      // someone or something else must stay visible
  const talkShot = spk && !(company && !spk.ghost) && ['medium', 'wide', 'follow', 'pan'].includes(spec.camera);
  if (talkShot) { const side = sc.i % 2 ? 1 : -1; cx = lerp(spk.x + side * 140, spk.x + side * 40, k); cy = GROUND - 175; z = lerp(1.95, 2.3, k); if (HU && !spk.ghost && !spk.robot) { cx = lerp(spk.x + side * 70, spk.x - side * 12, kg); cy = GROUND - faceY(spk) + lerp(74, 44, kg); z = lerp(2.7, 4.4, kg); } }
  // camera roll: every move carries a slow tilt so no shot is ever flat; orbit swings, tense scenes lean
  const sgn = sc.i % 2 ? 1 : -1;
  const ROLL = { orbit: lerp(-2, 2, k), dolly: lerp(-1, 1, k) * sgn, crane_up: lerp(0, -1.5, k) * sgn, crane_down: lerp(1.5, 0, k) * sgn,
    zoom_in: lerp(0, 1, k) * sgn, zoom_out: lerp(-1.2, 0, k) * sgn, pan: lerp(-.8, .8, k), close: .6 * sgn, crash_zoom: 1.5 * sgn * easeOut(seg(sc.p, 0.02, 0.22)),
    follow: Math.sin(t * 1.3) * 1.2, wide: lerp(-1, 1, k) * sgn };
  let rot = talkShot ? lerp(2, 0.5, k) * sgn : (ROLL[spec.camera] ?? lerp(-1.2, 1.2, k) * sgn);
  if (fx_.some(e => ['shake', 'heartbeat', 'red_flash'].includes(e))) rot += 1.2 * Math.sin(sc.p * Math.PI);
  if (['ocean', 'liner_sea'].includes(spec.setting)) { const st = spec.time === 'night' && spec.weather === 'rain'; rot += Math.sin(t * 1.15) * (st ? 5 : 1.4); }      // the horizon rocks as if the camera floated too
  // keep everyone in frame (except in close-ups)
  const HERO = ['phone_viral', 'tv_news', 'rocket', 'trophy', 'magic_lamp', 'treasure', 'car', 'campfire', 'rockfall', 'tent', 'hospital_bed', 'door'];
  const heroX = (spec.props || []).filter(p => HERO.includes(p.type)).map(p => sx(p.x));
  if (!talkShot && actors.length + heroX.length > 1 && !['close', 'crash_zoom'].includes(spec.camera)) {
    const xs = actors.map(a => a.x).concat(heroX), lo = Math.min(...xs), hi = Math.max(...xs);
    const fit = 1080 / (hi - lo + (HU ? 215 : 340)); if (HU && hum) {       // two or more people: still a real camera move, ending as close as everybody fits
      const out = ['zoom_out', 'crane_up'].includes(spec.camera), kk = out ? 1 - kg : kg, side = sc.i % 2 ? 1 : -1; z = lerp(.68, 1, kk) * Math.min(fit, 3.7);
      cx = (lo + hi) / 2 + lerp(-120, 0, kk) * side + (focus.x - (lo + hi) / 2) * .16 * kk; cy = smin(cy, GROUND - lerp(230, 165, kk)); }
    else { z = Math.max(Math.min(z, fit), Math.min(1.7, fit)); cx = (lo + hi) / 2; }
    
  }
  if (spec.view) { const v = spec.view, w = v.length > 3 ? v.slice(3) : [v[0], v[1], v[2] * 1.07]; cx = lerp(v[0], w[0], k); cy = lerp(v[1], w[1], k); z = lerp(v[2], w[2], k); }   // framing fixed by the writer
  if (HU && hum && spec.bubble && spec.bubble.text && !spec.view) {       // leave room between the title and the head for the bubble
    const th = spec.bubble.kind === 'think', b_ = clamp(1.5 / z + .3, .55, 1.1) * (th ? .72 : 1), w_ = actors.find(a => a.id === spec.bubble.by && !a.ghost && a.P) || hum;
    cy = smin(cy, GROUND - faceY(w_) - 34 - (th ? 200 : 150) * b_ + 530 / z); }
  z *= 1 + 0.09 * (1 - easeOut(seg(sc.dt, 0, 0.35)));              // punch-in on every cut
  // transitions into every new scene, in rotation: whip-pan, spin-zoom, vertical whip
  const whip = sc.i > 0 ? 1 - easeOut(seg(sc.dt, 0, sc.i % 3 === 1 ? 0.32 : 0.22)) : 0;
  const tr = sc.i % 3;
  if (tr === 0) cx += whip * sgn * 420 / z;
  else if (tr === 1) { rot += whip * 16 * sgn; z *= 1 + 0.35 * whip; }
  else cy += whip * 380 / z;
  { const hh = HU ? Math.min(1, 2 / z) : 1; cx += Math.sin(t * 0.7) * 8 * hh; cy += Math.cos(t * 0.9) * 6 * hh; }           // handheld drift
  const half = 540 / z; cx = clamp(cx, WORLD_L + half, WORLD_R - half);
  const shake = fx_.includes('shake') ? 9 * (1 - seg(sc.p, 0.2, 1) * .6) : 0;
  const cam = `translate(${540 + Math.sin(t * 41) * shake} ${960 + Math.cos(t * 33) * shake}) rotate(${rot}) scale(${z}) translate(${-cx} ${-cy})`;

  // ---- draw
  let g = `<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${L.top}"/><stop offset="1" stop-color="${L.bot}"/></linearGradient>
    <radialGradient id="vig" cx=".5" cy=".47" r=".78"><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="${HU && !set.spooky ? .3 : set.spooky ? .82 : .55}"/></radialGradient>
    <filter id="farblur" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${(HU ? .6 + z * .5 : 2 + z).toFixed(3)}"/></filter>
    <filter id="dof" x="0" y="0" width="100%" height="100%"><feGaussianBlur stdDeviation="${(.42 * ease(seg(z, 1.7, 5))).toFixed(3)}"/></filter>
    <filter id="fgblur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
    <filter id="stoneF"><feColorMatrix type="saturate" values="${(1 - Math.max(0, ...actors.map(a => a.stone || 0))).toFixed(2)}"/><feComponentTransfer><feFuncR type="linear" slope=".85" intercept=".08"/><feFuncG type="linear" slope=".85" intercept=".08"/><feFuncB type="linear" slope=".9" intercept=".1"/></feComponentTransfer></filter>
    <filter id="whipblur" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="${tr === 0 ? (whip * 38).toFixed(1) + ' 0' : tr === 1 ? (whip * 14).toFixed(1) : '0 ' + (whip * 34).toFixed(1)}"/></filter></defs>
    <rect width="1080" height="1920" fill="url(#sky)"/>`;
  if (!set.interior && spec.time === 'night') {
    for (let i = 0; i < 60; i++) g += `<circle cx="${rnd(i) * 1080}" cy="${rnd(i + 99) * 900}" r="${1 + rnd(i + 7) * 2}" fill="#fff" opacity="${0.4 + 0.6 * Math.abs(Math.sin(t * 2 + i))}"/>`;
    g += moon(800 - (cx - 1080) * 0.05, 330);
  }
  if (!set.interior && spec.time === 'dusk') g += `<circle cx="${760 - (cx - 1080) * 0.05}" cy="900" r="260" fill="#ffcf7a" opacity=".45"/>`;
  g += `<g ${whip > 0.04 ? 'filter="url(#whipblur)"' : ''}><g transform="${cam}">`; if (HU) document.getElementById('s').style.filter = EP.series_type === 'horror' ? '' : 'saturate(1.32) contrast(1.05)';
  // depth: when the camera moves in or sideways, the walls behind move less than the people (feet stay on the same ground line)
  const deep = HU && !spec.view && !(spec.props || []).length && hum, dz = deep ? 1 - .1 * clamp((z - 1.4) / 4) : 1, dx = deep ? (cx - (focus ? focus.x : cx)) * .22 : 0;
  if (set.far) g += `<g transform="translate(${(cx - 1080) * 0.45} ${(cy - 1300) * 0.3})" filter="url(#farblur)">${set.far(t)}</g>`;
  const dof = HU && !spec.view && hum ? 1 : 0;            // close shots: the room behind goes soft, the face stays sharp
  g += `<g transform="translate(${cx + dx} ${GROUND}) scale(${dz}) translate(${-cx} ${-GROUND})" ${dof > 0 ? 'filter="url(#dof)"' : ''}>${set.near(t)}</g>`;
  for (const pr of spec.props || []) if (PROPS[pr.type]) {
    let px = sx(pr.x);
    if (['magic_lamp', 'treasure', 'candle', 'rock', 'campfire', 'trophy', 'phone_viral', 'tv_news'].includes(pr.type))
      for (const a of actors) if (Math.abs(a.x - px) < 110) px = a.x + (px >= a.x ? 110 : -110);
    g += `<g data-k="${pr.type}">${PROPS[pr.type](px, t)}</g>`;
  }
  if (!set.interior && (spec.weather === 'fog' || set.spooky)) g += fogLayer(t);   // fog behind the actors
  if (MAGIC_PLACES.includes(spec.setting) || EP.series_type === 'magic') g += magicDust(t);
  if (focus && fx_.includes('portal')) g += portal(focus.x - 260 * (focus.flip || 1), GROUND - 300, t, seg(sc.p, 0.05, 0.35));
  if (focus && fx_.includes('magic_circle')) g += magicCircle(focus.x, GROUND, t, seg(sc.p, 0.05, 0.35));
  if (focus && fx_.includes('glow')) g += glowAura(focus.dragon ? focus.x + 150 * focus.flip * (focus.baby ? .45 : 1) : focus.x, GROUND - (focus.lift || 0) - (focus.dragon ? (focus.baby ? 150 : 330) : 120), t);
  // people first, ghosts on top
  for (const a of actors.filter(a => !a.ghost)) {
    if (a.wizard) g += staff(a.x, GROUND, a.flip, t, a.action === 'cast_spell' ? seg(sc.p, 0.1, 0.3) : 0);
    if (a.lift && !['ocean', 'underwater', 'liner_sea', 'under_keel'].includes(spec.setting)) g += `<ellipse cx="${a.x}" cy="${GROUND + 4}" rx="${40 - a.lift * .1}" ry="8" fill="#000" opacity=".15"/>`;
    if (a.fairy) g += `<ellipse cx="${a.x}" cy="${GROUND - a.lift - 110}" rx="120" ry="150" fill="#ffd6fb" opacity="${.18 + .06 * Math.sin(t * 3)}"/>`;
    if (['appear', 'vanish'].includes(a.action) && sc.p < 0.8) g += spellBurst(a.x, GROUND - a.lift - 110, t, sc.p);
    let body = person(a.x, GROUND - a.lift, a.stone > .5 ? POSES.STAND : a.P, a.look, { flip: a.flip, ex: a.stone > .5 ? 'neutral' : a.ex, eyes: a.stone > .5 ? 0.6 : a.eyes, action: a.action, seed: a.seed, turn: a.turn,
      talking: a.talking && !a.stone, t, cold: set.cold && !a.robot, robot: a.robot, wings: a.fairy, wand: a.fairy, robe: a.wizard, noShadow: !!a.lift || (!!a.gear && !CARRY.includes(a.gear)) || !!set.front, opacity: a.op, gear: a.gear });
    if (a.rot || (a.s && a.s !== 1)) body = `<g transform="translate(${a.x} ${GROUND - a.lift - 100}) rotate(${a.rot || 0}) scale(${a.s || 1}) translate(${-a.x} ${-(GROUND - a.lift - 100)})">${body}</g>`;
    body = `<g data-k="${a.id}">${body}</g>`;
    g += a.stone ? `<g filter="url(#stoneF)">${body}</g>` + (a.stone < 1 ? spellBurst(a.x, GROUND - 120, t, sc.p) : '') : body;
    if (a.fairy) for (let i = 0; i < 6; i++) { const f = (t * .9 + i / 6) % 1; g += sparkle(a.x - a.flip * (30 + f * 160), GROUND - a.lift - 60 + f * 90 + Math.sin(t * 4 + i) * 12, 9 * (1 - f) + 3, '#fff6b0', t * 120 + i * 40); }
    if (set.cold && a.eyes > 0.3 && Math.abs(a.P.body) < 25) g += breath(a.x + 30 * a.flip, GROUND - a.P.hipH - 82, t, a.flip);
  }
  for (const a of actors.filter(a => a.ghost)) g += a.bot ? claudeBot(a.x, GROUND, a, t) : a.frog ? frog(a.x, GROUND, a, a.look, t) : a.dragon ? dragon(a.x, GROUND, a, a.look, t) : a.genie ? genie(a.x, GROUND, { t, flip: a.flip, opacity: a.op })
                                                         : ghost(a.x, GROUND, { t, flip: a.flip, opacity: a.op, eyes: a.eyes });
  for (const pr of spec.props || []) if (typeof FRONT_PROPS !== 'undefined' && FRONT_PROPS[pr.type]) g += `<g data-k="${pr.type}">${FRONT_PROPS[pr.type](sx(pr.x), t)}</g>`;
  if (set.front) g += set.front(t);
  // spells: glitter at the raised hand
  for (const a of actors.filter(a => a.action === 'cast_spell' && !a.ghost)) {
    const o = a.wizard ? staffTip(a) : { x: a.x + (a.fairy ? 70 : 95) * a.flip, y: GROUND - a.lift - a.P.hipH - (a.fairy ? 160 : 150) };
    if (sc.p > 0.12) g += spellBurst(o.x, o.y, t, sc.p);
    const tgt = actors.filter(b => b !== a).sort((b1, b2) => Math.abs(b1.x - a.x) - Math.abs(b2.x - a.x))[0];
    const bk = seg(sc.p, 0.22, 0.45), fade = 1 - seg(sc.p, 0.85, 1);
    if (tgt || fx_.includes('spell_beam')) {
      const tx = tgt ? tgt.x : o.x + 520 * a.flip, ty = tgt ? GROUND - (tgt.lift || 0) - (tgt.dragon ? 250 : tgt.ghost ? 200 : 120) : o.y + 40;
      if (bk > 0 && fade > 0) g += `<g opacity="${fade}">${spellBeam(o.x, o.y, tx, ty, t, bk)}</g>`;
      if (bk >= 1 && fade > 0) g += spellBurst(tx, ty, t, sc.p);
    }
  }
  if (focus && fx_.includes('transform')) g += transformPuff(focus.x, GROUND - (focus.lift || 0) - (focus.tall ? 200 : 110), t, sc.p);
  if (fx_.includes('magic_burst') && focus) { const bk = seg(sc.p, 0.15, 0.5);
    g += `<circle cx="${focus.x}" cy="${GROUND - 140}" r="${bk * 700}" fill="none" stroke="#fff3a0" stroke-width="${30 * (1 - bk)}" opacity="${1 - bk}"/>` + spellBurst(focus.x, GROUND - 160, t, sc.p); }
  if (spec.bubble && spec.bubble.text) {
    const who = actors.find(a => a.id === spec.bubble.by) || focus;
    if (who) { const bk = back(seg(sc.p, 0.12, 0.3)); const bw = Math.max(200, [...spec.bubble.text].length * (TX().latin ? 29 : 24));
      const think = spec.bubble.kind === 'think';
      const bs = Math.min(clamp(1.5 / z + .3, .55, 1.1) * (think ? .72 : 1), 470 / z / (bw / 2 + (think ? 80 : 50))), half = (bw / 2 + (think ? 80 : 50)) * bs, pad = 40 / z;
      const bx = clamp(who.x + 40, cx - 540 / z + half + pad, cx + 540 / z - half - pad);   // never cut at the screen edge
      // never above the title plate (screen y ~360): clamp in world units
      const topY = cy + (420 - 960) / z + (think ? 115 : 80) * bs;
      g += think
        ? thought(bx, Math.max(GROUND - (who.lift || 0) - (who.frog ? 230 : who.baby ? 340 : who.dragon ? 560 : who.ghost ? 440 : 345), topY), spec.bubble.text, bk * bs, bw, (who.x + (HU && who.P ? 46 : 0) - bx) / Math.max(bs, .3), t)
        : bubble(bx, Math.max(GROUND - (who.lift || 0) - (who.frog ? 220 : who.baby ? 320 : who.dragon ? 540 : who.ghost ? 430 : 330), topY), spec.bubble.text, bk * bs, bw); }
  }
  g += `</g>`;
  g += (HU && (z > 2.6 || spec.view) ? '' : foreground(spec.setting, cx, z, t)) + `</g>`;
  if (!set.interior) g += godRays(t, spec.time);

  // ---- screen overlays
  g += weather(spec.weather, t);
  if (fx_.includes('darkness') || set.spooky && spec.time === 'night') g += `<rect width="1080" height="1920" fill="#000" opacity="${fx_.includes('darkness') ? .35 : .12}"/>`;
  if (fx_.includes('flicker') && rnd(Math.floor(t * 9)) > 0.55) g += `<rect width="1080" height="1920" fill="#000" opacity=".6"/>`;
  if (fx_.includes('heartbeat') || fx_.includes('red_flash')) {
    const beat = Math.pow(Math.max(0, Math.sin(sc.dt * Math.PI * 1.15)), 10);
    g += `<rect width="1080" height="1920" fill="#ff1a1a" opacity="${(fx_.includes('red_flash') ? .3 : .15) * beat}"/>`;
  }
  if (fx_.includes('sparkles')) for (let i = 0; i < 40; i++) {
    const y = 1920 - ((rnd(i) * 2000 + t * (60 + rnd(i + 3) * 80)) % 2000), x = rnd(i + 7) * 1080 + Math.sin(t + i) * 30;
    g += sparkle(x, y, 6 + rnd(i + 9) * 10, ['#fff6b0', '#ff9ff3', '#7fd8ff'][i % 3], t * 60 + i * 40).replace('<path', `<path opacity="${0.4 + 0.6 * Math.abs(Math.sin(t * 3 + i))}"`);
  }
  if (fx_.includes('lightning')) for (const lp of [0.12, 0.55]) if (sc.p > lp && sc.p < lp + 0.1 / sc.dur) g += `<rect width="1080" height="1920" fill="#fff" opacity=".7"/>`;
  if (fx_.includes('fireworks')) g += fireworks(t);
  if ((spec.effects || []).includes('confetti')) g += confetti(t);
  if (window.FROZEN > 0) g += `<rect x="16" y="16" width="1048" height="1888" fill="none" stroke="#fff" stroke-width="32"/><rect width="1080" height="1920" fill="#fff" opacity="${.9 * (1 - seg(window.FROZEN, 0, .25))}"/>`;
  if (HU) { paperLayer(t); g += `<rect width="1080" height="1920" fill="${spec.time === 'night' ? '#2a3f9a' : '#ffb347'}" opacity="${spec.time === 'night' ? .05 : .04}"/>`; }
  g += grade(spec.time) + (HU ? '' : grain(t));
  g += `<rect width="1080" height="1920" fill="url(#vig)"/>`;

  // title, cards, headline
  if (!window.THUMB && EP.show_title !== false) g += titleBlock(EP, t);
  if (!window.THUMB) g += watermark(t);
  if (fx_.includes('helmet_cam')) g += `<g stroke="#fff" stroke-width="10" fill="none" opacity=".9"><path d="M70 480 V390 H160 M920 390 H1010 V480 M70 1300 V1390 H160 M920 1390 H1010 V1300"/></g><circle cx="120" cy="450" r="18" fill="#ff2a2a" opacity="${t % 1 < .6 ? 1 : .15}"/><text x="152" y="467" font-size="48" fill="#fff" font-family="Consolas,monospace" font-weight="700">REC</text>`;
  if (spec.headline) {
    const hk = easeOut(seg(sc.dt, 0.1, 0.5));
    g += `<g transform="translate(${lerp(-1080, 0, hk)} 0)"><rect x="40" y="380" width="190" height="64" fill="#e63946" stroke="${INK}" stroke-width="4"/><text x="135" y="424" font-size="34" fill="#fff" text-anchor="middle" font-family="sans-serif">BREAKING</text>
      <rect x="230" y="380" width="810" height="64" fill="#fff" stroke="${INK}" stroke-width="4"/><text x="250" y="425" font-size="36" fill="${INK}">${spec.headline}</text></g>`;
  }
  if (spec.card && (sc.dt < 1.7 || EP.buttons === false)) {
    const ck = back(seg(sc.dt, 0, .35)), co = EP.buttons === false ? 1 : 1 - seg(sc.dt, 1.3, 1.7), w = Math.max(320, [...spec.card].length * 34);
    g += `<g transform="translate(540 520) scale(${ck})" opacity="${co}"><rect x="${-w / 2}" y="-62" width="${w}" height="100" rx="20" fill="#ffd23f" stroke="${INK}" stroke-width="5"/>
      <text y="8" font-size="56" fill="${INK}" text-anchor="middle">${spec.card}</text></g>`;
  }
  const T = S[S.length - 1], endK = seg(t, T - 3.1, T - 2.5);
  // end card: the channel's logo (it carries the channel name) stands where "The End" used to be, the buttons come below it
  const logoOn = endK > 0 && !EP.end_text && !window.COVER && !window.THUMB, lang_ = EP.language === 'de' ? 'de' : EP.language === 'en' ? '' : 'hi';
  for (const l of ['hi', 'de']) { const im = document.getElementById('logo_' + l); if (im) { const on = logoOn && l === lang_; im.style.opacity = on ? endK : 0; im.style.transform = `scale(${on ? Math.max(.01, back(endK)) * (1 + .012 * Math.sin(t * 3)) : 1})`; } }
  if (endK > 0) {
    const more = EP.part < EP.total_parts;
    const next = more && NEXT_HI[EP.platform], yt = EP.platform === 'youtube';
    g += `<rect width="1080" height="1920" fill="#0b1026" opacity="${(EP.buttons === false ? 0.3 : 0.88) * endK}"/><g transform="translate(540 ${more && logoOn && lang_ ? 1460 : 760}) scale(${back(endK)})" opacity="${endK}">
      <text font-size="${more ? 104 : EP.end_text ? Math.min(120, 1650 / [...EP.end_text].length) : 120}" fill="#ffd23f" text-anchor="middle" stroke="#000" stroke-width="9" paint-order="stroke">${next ? '' : more ? TX().soon(EP.part + 1) : (EP.end_text || (logoOn && lang_ ? '' : TX().end))}</text></g>`;
    if (next) next.forEach((l, i) => { const nk = back(seg(t, T - 2.7 + i * .25, T - 2.3 + i * .25)); if (nk > 0) g += `<g transform="translate(540 ${1440 + i * 104}) scale(${nk})"><text font-size="${i ? 72 : 80}" fill="${i ? '#fff' : '#ffd23f'}" text-anchor="middle" stroke="#000" stroke-width="9" paint-order="stroke">${l}</text></g>`; });
    // three action buttons pop in one after another: Follow, Like, Share
    const icons = {
      subscribe: `<rect x="-52" y="-37" width="104" height="74" rx="20" fill="#fff"/><path d="M-15 -20 L23 0 L-15 20Z" fill="#e60023"/>`,
      follow: `<path d="M0 -34 C-22 -34 -30 -16 -30 2 L-30 18 L-40 30 L40 30 L30 18 L30 2 C30 -16 22 -34 0 -34Z" fill="#fff"/><circle cy="40" r="9" fill="#fff"/>`,
      like: `<path d="M-36 -2 h16 v40 h-16z M-14 38 V-2 L6 -36 C12 -44 24 -38 20 -26 L14 -8 H36 C44 -8 48 0 46 8 L38 32 C36 38 32 40 26 40 Z" fill="#fff"/>`,
      share: `<g transform="rotate(-20)"><path d="M-44 -6 L44 -40 L14 42 L2 8 Z" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round"/>
        <path d="M2 8 L44 -40" stroke="#fff" stroke-width="8" stroke-linecap="round"/></g>` };   // Instagram-style paper plane
    const btns = yt ? [['subscribe', 'Subscribe करें', '#e60023'], ['follow', 'बेल दबाएँ', '#f5a300']] : [['follow', TX().follow, '#e63946'], ['like', TX().like, '#2f6bff'], ['share', TX().share, '#1fa95b']];
    if (EP.buttons !== false) btns.forEach(([k, label, col], i) => {
      const bk = seg(t, T - 2.6 + i * 0.28, T - 2.2 + i * 0.28);
      if (bk <= 0) return;
      const x = 540 + (i - (btns.length - 1) / 2) * (yt ? 400 : 320), pulse = 1 + 0.06 * Math.sin(t * 9 + i);
      g += `<g transform="translate(${x} ${logoOn && lang_ ? 1130 : 1060}) scale(${back(bk) * pulse})"><circle r="98" fill="${col}" stroke="#fff" stroke-width="8"/>${icons[k]}
        <text y="170" font-size="46" fill="#fff" text-anchor="middle" stroke="#000" stroke-width="6" paint-order="stroke">${label}</text></g>`;
    });
  }
  if (window.COVER) {               // thumbnail / Reels cover: no part stamp, big hook text
    const txt = window.COVER, n = [...txt].length, fs = clamp(2100 / Math.max(n, 1), 120, 210);
    g += `<defs><linearGradient id="cvg" x1="0" y1="0" x2="0" y2="1"><stop offset=".35" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".9"/></linearGradient></defs>
      <rect width="1080" height="1920" fill="url(#cvg)"/>
      <g transform="translate(540 1430) rotate(-4)">
        <rect x="${-Math.min(1000, n * fs * 0.5 + 80) / 2}" y="${fs * 0.25}" width="${Math.min(1000, n * fs * 0.5 + 80)}" height="${fs * 0.22}" fill="#e63946"/>
        <text font-size="${fs}" font-weight="900" text-anchor="middle" fill="#ffd23f" stroke="#000" stroke-width="${fs * 0.13}" stroke-linejoin="round" paint-order="stroke">${txt}</text></g>`;
  } else if (!window.THUMB) g += partStamp(EP, t);
  document.getElementById('s').innerHTML = g;
}
