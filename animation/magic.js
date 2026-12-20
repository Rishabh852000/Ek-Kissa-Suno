// Fairy-tale kit: fairies, wizards, dragons, spells, magic props and settings. Loaded after engine.js.

// ---------------------------------------------------------------- character parts
function fairyWings(t) {        // drawn behind the torso, flutter fast
  const f = 0.55 + 0.45 * Math.abs(Math.sin(t * 16));
  const wing = (rot, rx, ry, c) => `<g transform="translate(-14 -52) rotate(${rot}) scale(${f} 1)">
      <ellipse cx="${-rx}" cy="0" rx="${rx}" ry="${ry}" fill="${c}" opacity=".55" stroke="#ffffff" stroke-width="3"/>
      <ellipse cx="${-rx * 0.9}" cy="0" rx="${rx * 0.55}" ry="${ry * 0.45}" fill="#ffffff" opacity=".35"/></g>`;
  return `<ellipse cx="-40" cy="-60" rx="120" ry="110" fill="#ffd6fb" opacity=".18"/>
    ${wing(-35, 62, 30, '#bfe9ff')}${wing(25, 48, 22, '#ffc6f1')}`;
}
function wandEnd(hand) {        // limb end callback: hand + wand with a glowing star
  return l => hand(l) + `<line x1="0" y1="${l + 6}" x2="0" y2="${l + 62}" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>
    <line x1="0" y1="${l + 6}" x2="0" y2="${l + 60}" stroke="#fff3c4" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="0" cy="${l + 72}" r="26" fill="#fff6b0" opacity=".45"/>
    <path transform="translate(0 ${l + 72})" d="M0 -16 L4.5 -5 L16 -5 L7 2 L10.5 14 L0 7 L-10.5 14 L-7 2 L-16 -5 L-4.5 -5Z" fill="#ffd23f" stroke="${INK}" stroke-width="2.5"/>`;
}
function wizardHat(look) {
  const c = COLORS[look.outfit] || '#3b2f9a', d = mix(c, '#000000', .3);
  let s = `<ellipse cx="6" cy="-114" rx="50" ry="11" fill="${d}" stroke="${INK}" stroke-width="3"/>
    <path d="M-26 -116 Q-6 -170 0 -230 Q30 -236 52 -214 Q22 -212 18 -190 Q30 -150 38 -116 Z" fill="${c}" stroke="${INK}" stroke-width="3.5" stroke-linejoin="round"/>
    <rect x="-24" y="-130" width="60" height="12" fill="#ffd23f" stroke="${INK}" stroke-width="2"/>`;
  for (const [x, y, r] of [[2, -160, 6], [18, -186, 4.5], [-6, -140, 4]]) s += sparkle(x, y, r * 1.6, '#ffe66b', 0);
  return s;
}
function wizardBeard(look) {
  const c = look.age === 'old' ? '#eeeeee' : '#6b4a2b';
  return `<path d="M-18 -92 Q-22 -40 8 -20 Q36 -40 32 -92 Q20 -76 8 -78 Q-6 -76 -18 -92Z" fill="${c}" stroke="${INK}" stroke-width="2.5"/>
    <path d="M0 -86 Q-2 -60 8 -40 M16 -86 Q20 -60 12 -44" stroke="#c9c9c9" stroke-width="2" fill="none"/>`;
}
function robe(look, hipH) {
  const c = COLORS[look.outfit] || COLORS.purple, d = mix(c, '#000000', .25);
  let s = `<path d="M-30 -40 Q-36 ${hipH * .4} -54 ${hipH + 2} L54 ${hipH + 2} Q36 ${hipH * .4} 30 -40 Z" fill="${c}" stroke="${INK}" stroke-width="3.5" stroke-linejoin="round"/>
    <path d="M-54 ${hipH - 10} L54 ${hipH - 10}" stroke="#ffd23f" stroke-width="6"/>`;
  for (let i = 0; i < 4; i++) s += sparkle(-24 + i * 16, 10 + (i % 2) * 30, 7, '#ffe66b', 0);
  return s + `<path d="M0 -40 L0 ${hipH}" stroke="${d}" stroke-width="3"/>`;
}
function staff(x, ground, flip, t, power) {
  const sx_ = x + 52 * flip, top = ground - 300, pulse = 1 + 0.15 * Math.sin(t * 6) + power * 0.6;
  return `<line x1="${sx_}" y1="${ground}" x2="${sx_ - 6 * flip}" y2="${top}" stroke="${INK}" stroke-width="16" stroke-linecap="round"/>
    <line x1="${sx_}" y1="${ground}" x2="${sx_ - 6 * flip}" y2="${top}" stroke="#8a5a2b" stroke-width="10" stroke-linecap="round"/>
    <path d="M${sx_ - 6 * flip - 18} ${top} Q${sx_ - 6 * flip} ${top - 40} ${sx_ - 6 * flip + 18} ${top}" stroke="#8a5a2b" stroke-width="8" fill="none"/>
    <circle cx="${sx_ - 6 * flip}" cy="${top - 24}" r="${60 * pulse}" fill="#7fd8ff" opacity="${.22 + power * .25}"/>
    <circle cx="${sx_ - 6 * flip}" cy="${top - 24}" r="20" fill="#bff0ff" stroke="${INK}" stroke-width="3"/>
    <circle cx="${sx_ - 12 * flip}" cy="${top - 30}" r="6" fill="#ffffff"/>`;
}
const staffTip = (a) => ({ x: a.x + 46 * a.flip, y: GROUND - 324 });

// ---------------------------------------------------------------- dragon
function dragonState(c, sc, t) {
  const { p } = sc;
  let x = sx(c.x), op = 1, lift = 0, fire = false, eyes = 1, talking = false, sleep = false;
  const tx = c.to_x == null ? null : sx(c.to_x);
  if (tx != null) x = lerp(x, tx, ease(seg(p, 0.05, 0.85)));
  if (c.action === 'float' || c.action === 'run' || c.action === 'approach') lift = 260 + Math.sin(t * 2.2) * 25;
  if (c.action === 'cast_spell') fire = p > 0.15 && p < 0.9;
  if (c.action === 'talk') talking = true;
  if (c.action === 'sleep' || c.action === 'lie') { sleep = true; eyes = 0; }
  if (c.action === 'appear') op = ease(seg(p, 0, 0.4));
  if (c.action === 'vanish') op = 1 - ease(seg(p, 0.3, 0.75));
  const flip = c.facing === 'left' ? -1 : c.facing === 'right' ? 1 : (tx != null ? (tx < sx(c.x) ? -1 : 1) : (x > 1080 ? -1 : 1));
  return { x, op, lift, fire, eyes, talking, sleep, flip, ex: c.expression || 'neutral' };
}
function dragon(x, ground, o, look, t) {
  const c = COLORS[look.outfit] || COLORS.green, d = mix(c, '#000000', .3), belly = mix(c, '#fff3c4', .6);
  const flap = o.lift > 0 ? Math.sin(t * 9) * 32 : Math.sin(t * 1.8) * 8, br = Math.sin(t * 2.4) * 3;
  const sleepY = o.sleep ? 60 : 0, mouthOpen = o.fire || (o.talking && Math.sin(t * 20) > 0);
  const angry = ['angry', 'determined'].includes(o.ex), happy = o.ex === 'happy';
  const S = look.age === 'child' ? 0.55 : 1.25;
  let s = `<ellipse cx="${x}" cy="${ground + 6}" rx="${(170 - o.lift * .2) * S / 1.25}" ry="16" fill="#000" opacity="${.22 - o.lift * .0004}"/>
    <g transform="translate(${x} ${ground - o.lift + sleepY * S}) scale(${o.flip * S} ${S})" opacity="${o.op}">
    <path d="M-80 -70 Q-200 -40 -240 -110 Q-260 -150 -300 -130" stroke="${INK}" stroke-width="34" fill="none" stroke-linecap="round"/>
    <path d="M-80 -70 Q-200 -40 -240 -110 Q-260 -150 -300 -130" stroke="${c}" stroke-width="26" fill="none" stroke-linecap="round"/>
    <path d="M-300 -130 L-340 -160 L-320 -112 Z" fill="${d}" stroke="${INK}" stroke-width="3"/>
    <g transform="translate(-10 -170) rotate(${-flap})"><path d="M0 0 L-60 -170 L-110 -120 L-150 -150 L-170 -60 L-210 -70 L-170 10 Z" fill="${d}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
      <path d="M0 0 L-60 -170 M0 0 L-150 -150 M0 0 L-210 -70" stroke="${INK}" stroke-width="3" opacity=".5"/></g>`;
  if (!o.sleep) s += `<rect x="-70" y="-60" width="34" height="62" rx="14" fill="${d}" stroke="${INK}" stroke-width="3.5"/><rect x="40" y="-60" width="34" height="62" rx="14" fill="${d}" stroke="${INK}" stroke-width="3.5"/>`;
  s += `<ellipse cx="0" cy="${-110 + br}" rx="115" ry="82" fill="${c}" stroke="${INK}" stroke-width="4.5"/>
    <ellipse cx="22" cy="${-92 + br}" rx="70" ry="52" fill="${belly}"/>`;
  for (let i = 0; i < 5; i++) s += `<path d="M${-80 + i * 34} ${-176 + Math.abs(i - 2) * 6 + br} l14 -26 l14 26 Z" fill="${d}" stroke="${INK}" stroke-width="2.5"/>`;
  if (!o.sleep) s += `<rect x="-30" y="-60" width="30" height="62" rx="13" fill="${c}" stroke="${INK}" stroke-width="3.5"/><rect x="72" y="-60" width="30" height="62" rx="13" fill="${c}" stroke="${INK}" stroke-width="3.5"/>`;
  s += `<path d="M60 ${-150 + br} Q100 -200 110 -250" stroke="${INK}" stroke-width="58" fill="none" stroke-linecap="round"/>
    <path d="M60 ${-150 + br} Q100 -200 110 -250" stroke="${c}" stroke-width="50" fill="none" stroke-linecap="round"/>
    <g transform="translate(120 -268)">
      <path d="M-20 -30 L-34 -70 L-4 -40 Z M10 -36 L8 -78 L28 -40 Z" fill="#fff3c4" stroke="${INK}" stroke-width="3"/>
      <ellipse cx="0" cy="0" rx="60" ry="44" fill="${c}" stroke="${INK}" stroke-width="4.5"/>
      <path d="M30 -6 Q90 -10 96 ${mouthOpen ? 6 : 14} Q90 ${mouthOpen ? 18 : 28} 30 ${mouthOpen ? 34 : 30}" fill="${c}" stroke="${INK}" stroke-width="4"/>
      ${mouthOpen ? `<path d="M40 14 Q70 22 92 12 Q80 40 40 34 Z" fill="#7a2b2b" stroke="${INK}" stroke-width="3"/>` : `<path d="M44 22 Q70 26 92 20" stroke="${INK}" stroke-width="3" fill="none"/>`}
      <circle cx="84" cy="2" r="4" fill="${INK}"/>`;
  if (o.eyes > 0.5) s += `<ellipse cx="10" cy="-12" rx="15" ry="${o.ex === 'shocked' || o.ex === 'scared' ? 18 : 15}" fill="#fff" stroke="${INK}" stroke-width="3"/>
      <ellipse cx="${14}" cy="-10" rx="5" ry="${angry ? 9 : 7}" fill="${angry ? '#d62828' : INK}"/>
      ${angry ? `<path d="M-6 -32 L28 -22" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>` : ''}`;
  else s += `<path d="M-2 -10 Q10 -2 24 -10" stroke="${INK}" stroke-width="4" fill="none"/>`;
  if (happy) s += `<circle cx="40" cy="14" r="9" fill="#ff8a8a" opacity=".5"/>`;
  s += `</g>`;
  if (o.sleep) s += `<text x="190" y="${-330 - (t * 30) % 40}" font-size="44" fill="#fff" opacity=".85" transform="scale(${o.flip} 1)">z</text>`;
  if (o.fire) {          // fire breath out of the mouth
    let f = '';
    for (let i = 0; i < 9; i++) {
      const k = (t * 3 + i / 9) % 1, fx = 220 + k * 420, fy = -262 + Math.sin(t * 20 + i) * 18 - k * 30, r = 26 + k * 70;
      f += `<circle cx="${fx}" cy="${fy}" r="${r}" fill="${['#ffd23f', '#ff8c1a', '#ff4d1a'][i % 3]}" opacity="${0.85 * (1 - k * 0.7)}"/>`;
    }
    s += `<g>${f}<path d="M210 -268 L640 -330 L640 -170 Z" fill="#fff3a0" opacity=".35"/></g>`;
  }
  return s + `</g>`;
}

// ---------------------------------------------------------------- spells
function spellBeam(x1, y1, x2, y2, t, k) {     // k 0..1: how far the beam has reached
  const ex = lerp(x1, x2, k), ey = lerp(y1, y2, k), len = Math.hypot(ex - x1, ey - y1);
  if (len < 4) return '';
  const nx = -(ey - y1) / len, ny = (ex - x1) / len;
  let d = `M${x1} ${y1}`;
  for (let i = 1; i <= 16; i++) { const f = i / 16, w = Math.sin(f * 14 - t * 30) * 16 * Math.sin(f * Math.PI);
    d += ` L${lerp(x1, ex, f) + nx * w} ${lerp(y1, ey, f) + ny * w}`; }
  let s = `<path d="${d}" stroke="#7fd8ff" stroke-width="44" fill="none" opacity=".25" stroke-linecap="round"/>
    <path d="${d}" stroke="#d6a8ff" stroke-width="20" fill="none" opacity=".7" stroke-linecap="round"/>
    <path d="${d}" stroke="#ffffff" stroke-width="7" fill="none" stroke-linecap="round"/>`;
  for (let i = 0; i < 10; i++) { const f = (i / 10 + t * 1.5) % 1;
    s += sparkle(lerp(x1, ex, f) + nx * Math.sin(i * 3) * 30, lerp(y1, ey, f) + ny * Math.cos(i * 2) * 30, 9 + rnd(i) * 8, ['#fff6b0', '#ff9ff3', '#7fd8ff'][i % 3], t * 200 + i * 40); }
  return s + `<circle cx="${ex}" cy="${ey}" r="${34 + 10 * Math.sin(t * 25)}" fill="#ffffff" opacity=".8"/>`;
}
function magicCircle(x, y, t, k) {
  const r = 230 * ease(k);
  if (r < 5) return '';
  let s = `<g transform="translate(${x} ${y}) scale(1 .28)">
    <circle r="${r + 40}" fill="#b388ff" opacity=".18"/>
    <circle r="${r}" fill="none" stroke="#e2c6ff" stroke-width="10"/>
    <circle r="${r * .78}" fill="none" stroke="#fff6b0" stroke-width="5" stroke-dasharray="20 14" transform="rotate(${t * 40})"/>
    <g transform="rotate(${-t * 30})"><path d="M0 ${-r * .7} L${r * .6} ${r * .35} L${-r * .6} ${r * .35} Z M0 ${r * .7} L${r * .6} ${-r * .35} L${-r * .6} ${-r * .35} Z" fill="none" stroke="#e2c6ff" stroke-width="5"/></g>`;
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2 + t; s += `<circle cx="${Math.cos(a) * r * .9}" cy="${Math.sin(a) * r * .9}" r="10" fill="#fff6b0"/>`; }
  s += `</g><path d="M${x - r * .8} ${y} L${x - r * .5} ${y - 900} L${x + r * .5} ${y - 900} L${x + r * .8} ${y} Z" fill="#d6b8ff" opacity="${.18 * k}"/>`;
  for (let i = 0; i < 14; i++) { const f = (t * 0.6 + i / 14) % 1; s += sparkle(x + (rnd(i) - .5) * r * 1.4, y - f * 700, 8, '#fff6b0', t * 90); }
  return s;
}
function portal(x, y, t, k) {
  const sc = ease(k);
  if (sc < 0.02) return '';
  let s = `<g transform="translate(${x} ${y}) scale(${sc})"><ellipse rx="200" ry="290" fill="#2a0f5c" stroke="#d6a8ff" stroke-width="14"/>`;
  for (let i = 0; i < 6; i++) s += `<ellipse rx="${180 - i * 28}" ry="${265 - i * 40}" fill="none" stroke="${['#7fd8ff', '#ff9ff3', '#b388ff'][i % 3]}" stroke-width="10" opacity=".7"
      stroke-dasharray="${60 + i * 10} 40" transform="rotate(${t * (60 + i * 25) * (i % 2 ? 1 : -1)})"/>`;
  s += `<ellipse rx="50" ry="70" fill="#ffffff" opacity="${.5 + .3 * Math.sin(t * 6)}"/><ellipse rx="240" ry="330" fill="#b388ff" opacity=".15"/></g>`;
  return s;
}
function glowAura(x, y, t) {
  return `<ellipse cx="${x}" cy="${y}" rx="${150 + 12 * Math.sin(t * 4)}" ry="${200 + 12 * Math.sin(t * 4)}" fill="#ffe680" opacity=".28"/>
    <ellipse cx="${x}" cy="${y}" rx="90" ry="130" fill="#fffbe0" opacity=".25"/>` + spellBurst(x, y - 40, t, 1);
}
function transformPuff(x, y, t, p) {            // colourful smoke burst that hides a transformation
  const k = seg(p, 0.2, 0.45), out = seg(p, 0.6, 0.95), op = Math.min(1, k * 3) * (1 - out);
  if (op <= 0) return '';
  let s = '';
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + t * .5, d = 40 + k * 120;
    s += `<circle cx="${x + Math.cos(a) * d}" cy="${y + Math.sin(a) * d * .8}" r="${70 + rnd(i) * 40}" fill="${['#ffd6fb', '#e2c6ff', '#c6f0ff', '#fff6d0'][i % 4]}" opacity="${op}"/>`; }
  s += `<circle cx="${x}" cy="${y}" r="${110}" fill="#ffffff" opacity="${op}"/>`;
  s = `<g transform="translate(${x} ${y}) scale(.6) translate(${-x} ${-y})">${s}</g>`;
  return s + spellBurst(x, y, t, p);
}

// ---------------------------------------------------------------- props
function crystalBall(x, y, t) {
  return `<g transform="translate(${x} ${y})"><path d="M-50 0 L-36 -30 L36 -30 L50 0 Z" fill="#8a5a2b" stroke="${INK}" stroke-width="4"/>
    <circle cx="0" cy="-86" r="${90 + 8 * Math.sin(t * 3)}" fill="#b388ff" opacity=".2"/>
    <circle cx="0" cy="-86" r="58" fill="#cbb3ff" stroke="${INK}" stroke-width="4" opacity=".95"/>
    <path d="M-30 -90 Q0 ${-120 + 10 * Math.sin(t * 2)} 30 -80" stroke="#ffffff" stroke-width="6" fill="none" opacity=".7"/>
    <circle cx="-20" cy="-108" r="10" fill="#ffffff" opacity=".8"/>${sparkle(18, -70, 10 + 4 * Math.sin(t * 5), '#fff6b0', t * 60)}</g>`;
}
function magicBook(x, y, t) {
  const fy = y - 170 + Math.sin(t * 2) * 14;
  return `<g transform="translate(${x} ${fy}) rotate(${Math.sin(t) * 4})"><ellipse cx="0" cy="0" rx="150" ry="100" fill="#fff6b0" opacity=".25"/>
    <path d="M0 10 Q-50 -10 -100 4 L-100 -60 Q-50 -74 0 -54 Z" fill="#fffaf0" stroke="${INK}" stroke-width="4"/>
    <path d="M0 10 Q50 -10 100 4 L100 -60 Q50 -74 0 -54 Z" fill="#fffaf0" stroke="${INK}" stroke-width="4"/>
    <path d="M-104 8 L-104 14 Q-50 2 0 18 Q50 2 104 14 L104 8" fill="#7b2b4c" stroke="${INK}" stroke-width="4"/>
    <path d="M-80 -40 h55 M-80 -26 h48 M25 -40 h55 M30 -26 h48" stroke="#b388ff" stroke-width="5"/>
    ${spellBurst(0, -70, t, 1)}</g>`;
}
function potion(x, y, t) {
  let bub = '';
  for (let i = 0; i < 4; i++) { const f = (t * .8 + i / 4) % 1; bub += `<circle cx="${(rnd(i) - .5) * 30}" cy="${-120 - f * 90}" r="${6 + i * 2}" fill="#b6ff9e" opacity="${1 - f}"/>`; }
  return `<g transform="translate(${x} ${y})"><ellipse cx="0" cy="-50" rx="80" ry="70" fill="#b6ff9e" opacity=".2"/>
    <path d="M-16 -118 L-16 -88 Q-56 -70 -56 -36 Q-56 0 0 0 Q56 0 56 -36 Q56 -70 16 -88 L16 -118 Z" fill="#e8fff0" stroke="${INK}" stroke-width="4"/>
    <path d="M-50 -46 Q0 ${-58 + 5 * Math.sin(t * 4)} 50 -46 Q52 -4 0 -4 Q-52 -4 -50 -46Z" fill="#59e36b"/>
    <rect x="-20" y="-132" width="40" height="18" rx="4" fill="#8a5a2b" stroke="${INK}" stroke-width="3"/>${bub}</g>`;
}
function magicMirror(x, y, t) {
  const sh = (t * 0.5) % 1;
  return `<g transform="translate(${x} ${y})"><rect x="-10" y="-40" width="20" height="40" fill="#b88a2b" stroke="${INK}" stroke-width="3"/>
    <ellipse cx="0" cy="-210" rx="112" ry="172" fill="#ffd23f" stroke="${INK}" stroke-width="5"/>
    <ellipse cx="0" cy="-210" rx="88" ry="148" fill="#bfe3ff" stroke="${INK}" stroke-width="3"/>
    <path d="M${-80 + sh * 160} -340 L${-40 + sh * 160} -340 L${-100 + sh * 160} -80 L${-140 + sh * 160} -80 Z" fill="#ffffff" opacity=".5"/>
    ${sparkle(-60, -360, 12, '#fff6b0', t * 50)}${sparkle(70, -60, 10, '#fff6b0', -t * 50)}</g>`;
}
function magicGem(x, y, t) {     // a glowing teardrop gem (a dragon's tear, a wishing stone...)
  const fy = y - 190 + Math.sin(t * 2.4) * 12;
  return `<g transform="translate(${x} ${fy})"><circle r="${70 + 10 * Math.sin(t * 5)}" fill="#7fd8ff" opacity=".3"/><circle r="40" fill="#e6fbff" opacity=".4"/>
    <path d="M0 -42 Q30 -4 26 16 Q20 40 0 40 Q-20 40 -26 16 Q-30 -4 0 -42Z" fill="#8fe3ff" stroke="${INK}" stroke-width="3.5"/>
    <path d="M-8 -10 Q-14 8 -6 20" stroke="#ffffff" stroke-width="5" fill="none" stroke-linecap="round"/>${sparkle(22, -30, 9, '#ffffff', t * 80)}</g>`;
}
Object.assign(PROPS, {
  magic_gem: (x, t) => magicGem(x, GROUND, t),
  crystal_ball: (x, t) => crystalBall(x, GROUND, t), magic_book: (x, t) => magicBook(x, GROUND, t),
  potion: (x, t) => potion(x, GROUND, t), magic_mirror: (x, t) => magicMirror(x, GROUND, t),
});

// ---------------------------------------------------------------- settings
function crystal(x, y, s, c, t) {
  return `<g transform="translate(${x} ${y}) scale(${s})"><ellipse cx="0" cy="-60" rx="80" ry="90" fill="${c}" opacity="${.15 + .08 * Math.sin(t * 2 + x)}"/>
    <path d="M-30 0 L-40 -70 L-14 -130 L0 0 Z M0 0 L10 -170 L36 -90 L30 0 Z" fill="${c}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>
    <path d="M-14 -120 L-24 -70 M12 -150 L18 -100" stroke="#ffffff" stroke-width="4" opacity=".7"/></g>`;
}
function goldPile(x, y) {
  let s = `<path transform="translate(${x} ${y})" d="M-200 0 Q-120 -110 0 -130 Q120 -110 200 0 Z" fill="#ffc233" stroke="${INK}" stroke-width="4"/>`;
  for (let i = 0; i < 14; i++) s += `<ellipse cx="${x - 150 + rnd(i) * 300}" cy="${y - 10 - rnd(i + 5) * 90}" rx="16" ry="9" fill="#ffe066" stroke="${INK}" stroke-width="2"/>`;
  return s;
}
function cloudPuff(x, y, s, c = '#ffffff') {
  return `<g transform="translate(${x} ${y}) scale(${s})" fill="${c}"><circle cx="-90" cy="0" r="70"/><circle cx="0" cy="-40" r="100"/><circle cx="100" cy="0" r="75"/><rect x="-160" y="0" width="330" height="70" rx="35"/></g>`;
}
Object.assign(SETTINGS, {
  cave: {
    interior: true,
    near: t => {
      let s = `<rect x="-900" y="0" width="4000" height="${GROUND}" fill="${tint('#2a2340')}"/>
        <path d="M-900 ${GROUND - 900} Q0 ${GROUND - 1150} 1080 ${GROUND - 1000} Q2200 ${GROUND - 1150} 3100 ${GROUND - 900} L3100 ${GROUND} L-900 ${GROUND} Z" fill="${tint('#3a3058')}"/>`;
      for (let i = 0; i < 16; i++) s += `<path d="M${-800 + i * 240} ${GROUND - 1250} l50 ${220 + rnd(i) * 220} l50 ${-220 - rnd(i) * 220} Z" fill="${tint('#1e1830')}"/>`;
      s += goldPile(700, GROUND) + goldPile(1550, GROUND + 10);
      for (let i = 0; i < 12; i++) s += crystal(-700 + i * 330 + rnd(i) * 80, GROUND - 4, .8 + rnd(i + 4) * .6, ['#7fd8ff', '#ff9ff3', '#b388ff'][i % 3], t);
      return s + `<rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#2f2740')}"/>`;
    },
  },
  sky: {
    far: t => { let s = ''; for (let i = 0; i < 10; i++) s += cloudPuff(-700 + i * 420 + Math.sin(t * .2 + i) * 30, 700 + rnd(i) * 450, .8 + rnd(i + 2) * .6, tint('#e9f2ff')); return s; },
    near: t => {
      let s = '';
      for (let i = 0; i < 20; i++) s += cloudPuff(-800 + i * 210, GROUND + 30 + (i % 2) * 20, 1.1, tint('#ffffff'));
      s += `<rect x="-900" y="${GROUND + 70}" width="4000" height="1500" fill="${tint('#f4f8ff')}"/>`;
      for (let i = 0; i < 6; i++) s += cloudPuff(-600 + i * 640, GROUND - 900 - rnd(i) * 300, .6, tint('#ffffff'));
      return s;
    },
  },
});
const MAGIC_PLACES = ['magic_forest', 'palace', 'cave', 'sky'];
function magicDust(t) {           // drifting glitter in the air of magic places
  let s = '';
  for (let i = 0; i < 34; i++) {
    const x = -600 + rnd(i + 200) * 3300 + Math.sin(t * .6 + i) * 60, y = GROUND - 60 - ((t * 40 + rnd(i + 300) * 900) % 900);
    s += sparkle(x, y, 5 + rnd(i) * 7, ['#fff6b0', '#ffd6fb', '#c6f0ff'][i % 3], t * 40 + i * 30);
  }
  return `<g opacity=".8">${s}</g>`;
}

// ---------------------------------------------------------------- frog (for "turned into a frog")
function frog(x, ground, o, look, t) {
  const hop = o.hop ? Math.abs(Math.sin(t * 6)) * 40 : 0, c = COLORS[look.outfit] || '#59c94a', d = mix(c, '#000000', .3);
  const s = 0.9;
  return `<ellipse cx="${x}" cy="${ground + 4}" rx="60" ry="9" fill="#000" opacity=".2"/>
  <g transform="translate(${x} ${ground - hop}) scale(${o.flip * s} ${s})" opacity="${o.op}">
    <ellipse cx="-30" cy="-12" rx="34" ry="14" fill="${d}" stroke="${INK}" stroke-width="3"/><ellipse cx="34" cy="-12" rx="34" ry="14" fill="${d}" stroke="${INK}" stroke-width="3"/>
    <ellipse cx="0" cy="-55" rx="62" ry="50" fill="${c}" stroke="${INK}" stroke-width="4"/>
    <ellipse cx="6" cy="-42" rx="38" ry="26" fill="#d9f7b0"/>
    <circle cx="-22" cy="-104" r="20" fill="${c}" stroke="${INK}" stroke-width="3.5"/><circle cx="24" cy="-104" r="20" fill="${c}" stroke="${INK}" stroke-width="3.5"/>
    <circle cx="-20" cy="-106" r="11" fill="#fff"/><circle cx="26" cy="-106" r="11" fill="#fff"/>
    <circle cx="-16" cy="-104" r="5.5" fill="${INK}"/><circle cx="30" cy="-104" r="5.5" fill="${INK}"/>
    ${o.talking && Math.sin(t * 20) > 0 ? `<ellipse cx="14" cy="-66" rx="20" ry="9" fill="#7a2b2b" stroke="${INK}" stroke-width="2.5"/>` : `<path d="M-14 -70 Q12 -54 40 -70" stroke="${INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`}
    ${look.hair === 'crown' || look.hair === 'wizhat' ? `<path d="M-18 -128 L-14 -152 L-2 -138 L6 -158 L16 -138 L28 -152 L30 -128 Z" fill="#ffd23f" stroke="${INK}" stroke-width="3"/>` : ''}
  </g>`;
}
function frogState(c, sc, t) {
  const { p } = sc, tx = c.to_x == null ? null : sx(c.to_x);
  let x = sx(c.x); if (tx != null) x = lerp(x, tx, ease(seg(p, 0.05, 0.85)));
  const op = c.action === 'appear' ? ease(seg(p, 0.3, 0.6)) : c.action === 'vanish' ? 1 - ease(seg(p, 0.3, 0.75)) : 1;
  const flip = c.facing === 'left' ? -1 : c.facing === 'right' ? 1 : (x > 1080 ? -1 : 1);
  return { x, op, flip, hop: ['walk', 'run', 'shock', 'approach'].includes(c.action) || (tx != null && p < 0.85), talking: c.action === 'talk', lift: 0 };
}
// stone: an actor with action "stone" is grey and frozen; with expression "shocked" we see the spell turn them
function stoneK(c, sc) { return c.action !== 'stone' ? 0 : (c.expression === 'shocked' ? ease(seg(sc.p, 0.25, 0.55)) : 1); }
