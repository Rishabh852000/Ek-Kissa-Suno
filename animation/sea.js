// ---------------------------------------------------------------- sea kit: storm sea, tugboat, sunken wreck, flooded cabin, divers
// window.SC = scene clock {p, dt, i}, window.SP = the scene spec. K(tag, svg) marks an object so tools/check_scenes.py can prove it is visible.
const K = (tag, svg) => `<g data-k="${tag}">${svg}</g>`;
const has = k => (window.SP.props || []).some(p => p.type === k);
const px_ = (k, d = .5) => { const p = (window.SP.props || []).find(q => q.type === k); return sx(p ? p.x : d); };
const lin = (id, a, b) => `<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
const ST = `stroke="${INK}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"`;
const HARRISON = { gender: 'male', age: 'adult', skin: 'dark', hair: 'short', outfit: 'teal', pants: 'navy' };
function wave(y, amp, len, sp, col, t, op = 1) {
  let d = `M-900 ${y}`;
  for (let x = -900; x <= 3100; x += 30) d += ` L${x} ${(y + Math.sin(x / len + t * sp) * amp + Math.sin(x / len * 2.3 - t * sp * .7) * amp * .3).toFixed(1)}`;
  return `<path d="${d} L3100 3200 L-900 3200Z" fill="${col}" opacity="${op}"/>`;
}
function bubbles(x, y, n, h, t, w = 60, seed = 0) {
  let s = ''; for (let i = 0; i < n; i++) { const k = (t * (.25 + rnd(i + seed) * .3) + rnd(i + 9 + seed)) % 1;
    s += `<circle cx="${x + (rnd(i + 3 + seed) - .5) * w + Math.sin(t * 3 + i) * 8}" cy="${y - k * h}" r="${4 + rnd(i + 5 + seed) * 10}" fill="#dff7ff" fill-opacity=".25" stroke="#e8fbff" stroke-width="3" opacity="${1 - k}"/>`; }
  return s;
}
function mini(x, y, s, look, pose, ex = 'neutral', t = 0, o = {}) {
  return `<g transform="translate(${x} ${y}) scale(${s})">${person(0, 0, pose || POSES.STAND, look, { flip: o.flip || 1, ex, eyes: 1, t, noShadow: true, ...o })}</g>`;
}
function tug(o = {}) {   // side view, 0/0 = middle of the waterline, about 660 wide
  const tyres = [-230, -130, -30, 70, 170].map(x => `<circle cx="${x}" cy="10" r="24" fill="none" stroke="#1b1e27" stroke-width="15"/>`).join('');
  return `<g ${ST}><path d="M-300 70 L-345 70 M-345 40 L-345 100" stroke="#c9a227" stroke-width="14"/>
    <rect x="-70" y="-300" width="70" height="110" fill="#f2b632"/><rect x="-70" y="-275" width="70" height="26" fill="#1b1e27"/>
    <line x1="90" y1="-300" x2="90" y2="-390"/><path d="M90 -390 L150 -368 L90 -346Z" fill="#2fae66"/>
    <rect x="-130" y="-190" width="300" height="150" fill="#fdf6e6"/><rect x="0" y="-300" width="170" height="112" fill="#fdf6e6"/><rect x="-14" y="-316" width="200" height="22" fill="#e4572e"/>
    <rect x="22" y="-280" width="56" height="52" fill="#8fdcff"/><rect x="94" y="-280" width="56" height="52" fill="#8fdcff"/>
    ${[-90, -10, 70].map(x => `<circle cx="${x}" cy="-120" r="24" fill="#8fdcff"/>`).join('')}<rect x="112" y="-150" width="42" height="110" fill="#e4572e"/>
    ${o.crew || ''}
    <path d="M-320 -60 L330 -60 Q350 -90 380 -100 Q360 30 280 110 L-250 110 Q-320 90 -320 -60Z" fill="#d33f2f"/><path d="M-316 30 Q-300 95 -250 110 L280 110 Q320 75 340 30Z" fill="#7d2018"/>
    <path d="M-320 -48 L338 -48" stroke="#fff" stroke-width="10"/></g>${tyres}<text x="265" y="-8" font-size="30" fill="#fff" text-anchor="middle" font-family="Arial Black">J-4</text>`;
}
function crew12(t) {
  let s = ''; const cols = ['orange', 'yellow', 'blue', 'green', 'red', 'purple'];
  for (let i = 0; i < 12; i++) s += mini(-292 + i * 51, -44 + Math.abs(Math.sin(t * 3 + i)) * -5, .72, i === 6 ? HARRISON : { gender: 'male', age: 'adult', skin: ['dark', 'medium', 'dark'][i % 3], hair: i % 2 ? 'cap' : 'short', outfit: cols[i % 6], pants: 'navy', beard: i % 5 === 0 }, null, 'happy', t);
  return s;
}
function palm(x, y, s) { return `<g transform="translate(${x} ${y}) scale(${s})"><path d="M0 0 Q20 -120 50 -220" stroke="${INK}" stroke-width="30" fill="none"/><path d="M0 0 Q20 -120 50 -220" stroke="#9a6b3f" stroke-width="21" fill="none"/>
  ${[-160, -115, -65, -15, 35].map(a => `<path transform="translate(50 -220) rotate(${a})" d="M0 0 Q70 -45 150 10 Q70 0 0 0Z" fill="#2f9e57" stroke="${INK}" stroke-width="4"/>`).join('')}</g>`; }
function diveShip(t) {
  return `<g transform="rotate(${Math.sin(t * 1.2)})"><g ${ST}><rect x="-250" y="-190" width="230" height="130" fill="#fff"/><rect x="-220" y="-270" width="140" height="82" fill="#fff"/><rect x="-206" y="-250" width="112" height="36" fill="#8fdcff"/>
    ${[-215, -155, -95].map(x => `<rect x="${x}" y="-150" width="36" height="36" fill="#8fdcff"/>`).join('')}<path d="M110 -60 L110 -260 L250 -300" fill="none" stroke-width="22"/><path d="M110 -60 L110 -260 L250 -300" fill="none" stroke="#f2b632" stroke-width="13"/>
    <path d="M-330 -70 L360 -70 Q340 40 270 80 L-270 80 Q-330 50 -330 -70Z" fill="#ff8a1f"/></g><text x="0" y="22" font-size="46" fill="#fff" text-anchor="middle" font-family="Arial Black" stroke="${INK}" stroke-width="7" paint-order="stroke">RETTUNG</text></g>`;
}
function fish(x, y, s, c, t) { return `<g transform="translate(${x} ${y + Math.sin(t * 2 + x) * 6}) scale(${s})" stroke="${INK}" stroke-width="4"><path d="M-34 0 L-66 -24 L-60 0 L-66 24Z" fill="${c}"/><ellipse rx="42" ry="24" fill="${c}"/><circle cx="20" cy="-6" r="6" fill="#fff"/><circle cx="22" cy="-6" r="2" fill="${INK}"/></g>`; }
function crab(x, y, s, t) { const w = Math.sin(t * 9 + x) * 6; return `<g transform="translate(${x + Math.sin(t * 2 + x) * 8} ${y}) scale(${s})" stroke="${INK}" stroke-width="4" stroke-linecap="round"><path d="M-24 6 L-44 ${20 + w} M-18 12 L-34 ${28 - w} M24 6 L44 ${20 - w} M18 12 L34 ${28 + w} M-22 -8 L-40 -24 M22 -8 L40 -24" fill="none" stroke-width="7"/>
  <circle cx="-44" cy="${-32 + w / 2}" r="13" fill="#ff6b3d"/><circle cx="44" cy="${-32 - w / 2}" r="13" fill="#ff6b3d"/><ellipse rx="31" ry="21" fill="#ff6b3d"/><circle cx="-10" cy="-20" r="7" fill="#fff"/><circle cx="10" cy="-20" r="7" fill="#fff"/><circle cx="-9" cy="-20" r="2.5" fill="${INK}"/><circle cx="11" cy="-20" r="2.5" fill="${INK}"/></g>`; }
const SKY = { night: ['#16213f', '#51658f'], dusk: ['#4b2f7d', '#ff9e6b'], day: ['#4fb4f2', '#d9f3ff'] };
const FLOOR = GROUND + 40, SURF = 760;
function bighand(col, line, glove, k = 1) {   // open hand reaching up, wrist at 0/0
  const f = (x, y, r, l) => k < 1 ? '' : `<rect x="-19" y="${-l}" width="38" height="${l * k + 20}" rx="19" fill="${col}" stroke="${INK}" stroke-width="6" transform="translate(${x} ${y}) rotate(${r})"/>`;
  return `<rect x="-52" y="-30" width="104" height="640" rx="40" fill="${col}" stroke="${INK}" stroke-width="6"/>${glove ? `<rect x="-60" y="0" width="120" height="46" rx="12" fill="#ffd23f" stroke="${INK}" stroke-width="6"/>` : ''}
    ${f(-52, -150, -16, 120)}${f(-18, -172, -5, 145)}${f(18, -172, 5, 138)}${f(50, -150, 15, 108)}${f(66, -60, 52, 105)}<rect x="-72" y="-185" width="144" height="180" rx="50" fill="${col}" stroke="${INK}" stroke-width="6"/>
    <path d="M-40 -110 Q0 -80 44 -112 M-36 -66 Q-4 -40 20 -30" stroke="${line}" stroke-width="6" fill="none" stroke-linecap="round"/>`;
}
function cabinShell(inner, dark) { return `<rect x="-900" y="-1600" width="4000" height="5000" fill="${dark || '#10202c'}"/>${inner}`; }
const RW = 330, RT = GROUND - 620;   // cabin: 660 wide, 620 high, centred on x=1080
function toiletRoom(t) {
  let s = `<rect x="${1080 - RW}" y="${RT}" width="${RW * 2}" height="620" fill="#bfe6e4"/>`;
  for (let i = 0; i <= 8; i++) s += `<path d="M${1080 - RW + i * 82.5} ${RT} V${GROUND}" stroke="#93cbc9" stroke-width="4"/>`;
  for (let i = 0; i <= 7; i++) s += `<path d="M${1080 - RW} ${RT + i * 82} H${1080 + RW}" stroke="#93cbc9" stroke-width="4"/>`;
  s += K('toilet', `<g transform="translate(1215 ${GROUND}) scale(1.15)" ${ST}><rect x="18" y="-175" width="62" height="92" rx="8" fill="#fff"/><path d="M-62 -92 H54 Q54 -30 14 -24 L20 0 H-26 L-22 -26 Q-56 -40 -62 -92Z" fill="#fff"/><ellipse cx="-4" cy="-92" rx="62" ry="13" fill="#e8f1f5"/><rect x="34" y="-190" width="30" height="14" rx="5" fill="#9fb4bf"/></g>`);
  s += `<g ${ST}><rect x="790" y="${GROUND - 330}" width="128" height="330" fill="#e4572e"/><circle cx="895" cy="${GROUND - 160}" r="9" fill="#ffd23f"/><circle cx="854" cy="${GROUND - 255}" r="28" fill="#8fdcff"/></g>`;
  s += K('clock', `<g transform="translate(1080 ${GROUND - 372})" ${ST}><circle r="54" fill="#fff"/><path d="M0 0 L0 -40" stroke-width="7"/><path d="M0 0 L14 25" stroke-width="10"/>${[0, 90, 180, 270].map(a => `<path d="M0 -48 V-42" transform="rotate(${a})"/>`).join('')}</g>`);
  return s + `<rect x="${1080 - RW}" y="${RT}" width="${RW * 2}" height="620" fill="none" stroke="#5b7383" stroke-width="26"/>`;
}
const lvl = () => { const l = window.SP.level; if (l == null) return 0; return Array.isArray(l) ? lerp(l[0], l[1], ease(clamp(window.SC.p * 1.15))) : l; };
function water(y, t, x0, x1, bottom, op = .62) {
  let d = `M${x0} ${y}`; for (let x = x0; x <= x1; x += 15) d += ` L${x} ${(y + Math.sin(x / 38 + t * 2.6) * 6).toFixed(1)}`;
  return `<path d="${d} L${x1} ${bottom} L${x0} ${bottom}Z" fill="#1f8fc0" opacity="${op}"/><path d="${d}" fill="none" stroke="#c9f4ff" stroke-width="7" opacity=".9"/>`;
}
Object.assign(SETTINGS, {
  sea: { interior: true,
    near: t => {
      const S = SKY[window.SP.time], p = window.SC.p, storm = window.SP.time === 'night', W = 1350, A = storm ? 34 : 9;
      let s = `<defs>${lin('seasky', ...S)}</defs><rect x="-900" y="-900" width="4000" height="2300" fill="url(#seasky)"/>`;
      if (storm) for (let i = 0; i < 9; i++) s += cloudPuff(-300 + i * 330 + Math.sin(t * .3 + i) * 40, 560 + rnd(i) * 170, 1.3, '#33415f');
      if (window.SP.time === 'dusk') s += `<circle cx="1080" cy="1290" r="190" fill="#ffd98a"/>`;
      if (has('coast')) s += K('coast', `<path d="M560 1330 Q700 1230 900 1262 Q1010 1280 1080 1335Z" fill="#3f7d56" stroke="${INK}" stroke-width="5"/>${palm(720, 1262, .62)}${palm(850, 1268, .5)}${palm(640, 1290, .45)}`);
      const back = storm ? '#2c5f86' : '#3aa7c9', mid = storm ? '#23507a' : '#2b8fb8', fr = storm ? '#1a3f66' : '#1f79a6';
      s += wave(W - 26, A * .8, 120, 1.3, back, t);
      if (has('big_wave')) { const q = easeOut(seg(p, .02, .55)), x = lerp(1900, 1190, q); s += K('big_wave', `<g transform="translate(${x} 1480)"><path d="M900 200 L900 -260 Q620 -640 200 -760 Q-120 -820 -270 -560 Q-120 -650 0 -560 Q120 -440 40 -200 Q0 0 -120 200Z" fill="#2f86b5" stroke="${INK}" stroke-width="6"/>
          <path d="M160 -700 Q-120 -770 -262 -565 M260 -600 Q60 -640 90 -300 M420 -560 Q240 -520 220 -160 M620 -470 Q420 -380 400 -60" stroke="#c9f0ff" stroke-width="16" fill="none" stroke-linecap="round"/>${[...Array(14)].map((_, i) => `<circle cx="${-270 + rnd(i) * 330}" cy="${-560 - rnd(i + 4) * 190 + Math.sin(t * 7 + i) * 16}" r="${14 + rnd(i + 8) * 24}" fill="#fff"/>`).join('')}</g>`); }
      if (has('tug')) { const x = px_('tug'); let r = Math.sin(t * 1.7) * (storm ? 7 : 2), y = W - 10 + Math.sin(t * 1.7 + 1) * (storm ? 16 : 5);
        if (has('big_wave')) r -= 24 * ease(seg(p, .4, .9));
        if (has('sinking')) { const q = ease(seg(p, .02, .5)); r = -172 * q; y += 20 * q + 330 * ease(seg(p, .5, 1)); }
        s += K('tug', `<g transform="translate(${x} ${y}) rotate(${r})">${tug({ crew: has('crew12') ? K('crew12', crew12(t)) : '' })}</g>`); }
      s += wave(W + 46, A, 150, 1.7, mid, t, has('sinking') ? .72 : 1);
      if (has('sinking')) s += bubbles(px_('tug'), W + 120, 26, 170, t, 420);
      if (has('candles11')) { let c = ''; for (let i = 0; i < 11; i++) { const r = i < 5 ? 0 : 1, x = 1080 + (r ? (i - 7.5) * 138 : (i - 2) * 150), y = 1445 + r * 110 + Math.sin(t * 1.5 + i) * 7, f = 1 + .12 * Math.sin(t * 9 + i * 2);
          c += `<g transform="translate(${x} ${y})"><circle cy="-62" r="62" fill="#ffcf5a" opacity=".3"/><g ${ST}><rect x="-13" y="-44" width="26" height="46" fill="#fff6dc"/><path d="M-44 0 H44 Q32 26 0 26 Q-32 26 -44 0Z" fill="#c98a4b"/></g><path transform="translate(0 -46) scale(1 ${f})" d="M0 -36 Q17 -12 0 0 Q-17 -12 0 -36Z" fill="#ffb01f"/></g>`; }
        s += K('candles11', c); }
      return s + (has('candles11') ? '' : wave(W + 130, A * 1.2, 190, 2.1, fr, t));
    } },
  deep: { interior: true,   // cut through the sea: surface on top, wreck on the bottom
    near: t => {
      const p = window.SC.p; let s = `<defs>${lin('deepw', '#35b3d6', '#0c3a63')}${lin('deepsky', '#6cc4f5', '#e3f6ff')}</defs><rect x="-900" y="-900" width="4000" height="2200" fill="url(#deepsky)"/>
        <rect x="-900" y="${SURF}" width="4000" height="${FLOOR - SURF + 60}" fill="url(#deepw)"/>`;
      for (let i = 0; i < 7; i++) s += `<path d="M${200 + i * 330} ${SURF} l120 0 l-150 640 l-190 0Z" fill="#dffaff" opacity="${.05 + .04 * Math.sin(t + i)}"/>`;
      if (has('dive_ship')) s += K('dive_ship', `<g transform="translate(${px_('dive_ship')} ${SURF - 20})">${diveShip(t)}</g>`) + `<path d="M${px_('dive_ship') + 250} ${SURF - 320} V${FLOOR - 200}" stroke="#ffe9a8" stroke-width="7"/>`;
      s += water(SURF, t, -900, 3100, SURF + 60, .5);
      for (let i = 0; i < 5; i++) { const x = ((i * 410 + t * 45) % 1700) + 250; s += fish(x, 1010 + rnd(i) * 230, .75, ['#ffb52e', '#ff7f6b', '#ffe066'][i % 3], t); }
      s += `<path d="M-900 ${FLOOR} Q300 ${FLOOR - 40} 1080 ${FLOOR} T3100 ${FLOOR - 10} V3200 H-900Z" fill="#c9a76b"/><path d="M-900 ${FLOOR + 70} Q900 ${FLOOR + 30} 3100 ${FLOOR + 80} V3200 H-900Z" fill="#a98650"/>`;
      for (let i = 0; i < 9; i++) { const x = 480 + i * 160 + rnd(i) * 60; if (i % 2) s += `<path d="M${x} ${FLOOR + 14} q-22 -50 ${Math.sin(t + i) * 14} -100 q22 -40 ${Math.sin(t + i) * 10} -70" stroke="#2f9e6a" stroke-width="15" fill="none" stroke-linecap="round"/>`; else s += `<g transform="translate(${x} ${FLOOR + 16})" ${ST}><path d="M0 0 V-52 M0 -22 L-26 -50 M0 -30 L26 -60" stroke="#ff7aa2" stroke-width="15" fill="none"/></g>`; }
      if (has('wreck')) { const x = px_('wreck'), y = FLOOR - 170; s += K('wreck', `<g transform="translate(${x} ${y}) rotate(-4) scale(1 -1)">${tug()}</g>`) + `<path d="M-900 ${FLOOR + 6} H${x - 330} Q${x} ${FLOOR - 44} ${x + 330} ${FLOOR + 6} H3100 V3200 H-900Z" fill="#c9a76b"/><path d="M-900 ${FLOOR + 80} Q900 ${FLOOR + 40} 3100 ${FLOOR + 90} V3200 H-900Z" fill="#a98650"/>`;
        if (has('cutaway')) s += K('cutaway', `<g transform="translate(${x + 10} ${y + 22})"><clipPath id="cutc"><circle r="148"/></clipPath><circle r="156" fill="#ffd23f" stroke="${INK}" stroke-width="7"/><g clip-path="url(#cutc)"><rect x="-160" y="-160" width="320" height="320" fill="#4a7185"/><circle cx="0" cy="-60" r="150" fill="#ffe9a8" opacity=".3"/>
            ${mini(0, 122, 1.12, HARRISON, { ...POSES.STAND, uA: -62 + Math.sin(t * 6) * 12, fA: -30 }, 'scared', t)}${water(48, t, -160, 160, 170, .6)}</g></g>`); s += bubbles(x + 210, y - 60, 9, 420, t, 40); }
      if (has('depth')) s += K('depth', `<g transform="translate(${px_('depth')} 0)"><path d="M0 ${SURF + 22} V${lerp(SURF + 60, FLOOR - 26, ease(seg(p, .05, .5)))}" stroke="#fff" stroke-width="12"/><path d="M-26 ${SURF + 46} L0 ${SURF + 14} L26 ${SURF + 46}" fill="none" stroke="#fff" stroke-width="12"/><g transform="translate(0 1080)"><rect x="-92" y="-54" width="184" height="100" rx="22" fill="#e63946" ${ST}/><text y="20" font-size="66" text-anchor="middle" fill="#fff" font-family="Arial Black">30 m</text></g></g>`);
      if (has('certificate')) s += '';
      return s;
    } },
  galley: { interior: true,
    near: t => cabinShell(`<rect x="500" y="${RT - 200}" width="1160" height="820" fill="#ffe2b0"/><rect x="500" y="${GROUND}" width="1160" height="800" fill="#b5764a"/>${[0, 1, 2, 3, 4].map(i => `<path d="M500 ${GROUND + 60 + i * 80} H1660" stroke="#8f5a36" stroke-width="5"/>`).join('')}
      <g ${ST}><circle cx="930" cy="${GROUND - 400}" r="74" fill="#c98a4b"/><circle cx="930" cy="${GROUND - 400}" r="54" fill="#6fc6ee"/><path d="M880 ${GROUND - 385} q25 -14 50 0 t50 0" fill="none" stroke="#fff"/>
      <rect x="1060" y="${GROUND - 480}" width="330" height="16" fill="#8f5a36"/>${[1100, 1185, 1270].map((x, i) => `<path d="M${x} ${GROUND - 464} v34" /><circle cx="${x}" cy="${GROUND - 395}" r="35" fill="${['#5b6b7a', '#d9793b', '#5b6b7a'][i]}"/>`).join('')}</g>
      ${K('stove', `<g transform="translate(1235 ${GROUND})" ${ST}><rect x="-125" y="-150" width="250" height="150" fill="#eef3f6"/><rect x="-90" y="-105" width="180" height="82" rx="8" fill="#33404d"/><rect x="-125" y="-168" width="250" height="20" fill="#33404d"/><path d="M-78 -168 V-262 H62 V-168Z" fill="#9fb4bf"/><path d="M-96 -240 H-78 M62 -240 H80" stroke-width="12"/><rect x="-86" y="-276" width="156" height="16" rx="7" fill="#c9d6dd"/></g>${[0, 1, 2].map(i => { const k = (t * .5 + i / 3) % 1; return `<path d="M${1185 + i * 40} ${GROUND - 290 - k * 110} q14 -22 0 -44 q-14 -22 0 -44" stroke="#fff" stroke-width="10" fill="none" opacity="${.9 * (1 - k)}" stroke-linecap="round"/>`; }).join('')}`)}`, '#3b2a20') },
  ship_toilet: { interior: true,
    near: t => { const r = has('capsize') ? -180 * ease(seg(window.SC.p, .02, .5)) : 0;
      return cabinShell(K('room', `<g transform="rotate(${r} 1080 ${GROUND - 310})">${toiletRoom(t)}</g>`), '#24424f'); },
    front: t => { if (!has('capsize')) return ''; const y = GROUND - lvl(); let s = K('water', water(y, t, 750, 1410, GROUND));
      s += `<path d="M750 ${GROUND - 470} Q880 ${GROUND - 440} 900 ${y + 20} L820 ${y + 20} Q800 ${GROUND - 390} 750 ${GROUND - 400}Z" fill="#bdf0ff" opacity=".9"/>`; return s + bubbles(870, y + 90, 14, 110, t, 160); } },
  air_room: { interior: true,   // the flooded cabin, upside down: table and chair hang from above, the lamp sticks up from below
    near: t => { const dark = window.SP.time === 'night';
      return cabinShell(`<rect x="${1080 - RW}" y="${RT}" width="${RW * 2}" height="620" fill="#4f7f92"/>${[0, 1, 2, 3].map(i => `<path d="M${850 + i * 155} ${RT} V${GROUND}" stroke="#3f6a7c" stroke-width="6"/>`).join('')}
        <circle cx="1080" cy="${GROUND - 330}" r="340" fill="#ffe9a8" opacity="${dark ? .06 : .16}"/>
        <g ${ST}><g transform="translate(925 ${RT + 12})"><rect x="-105" y="112" width="210" height="18" fill="#c98a4b"/><path d="M-85 0 V112 M85 0 V112" stroke-width="16"/><path d="M-85 0 V112 M85 0 V112" stroke="#c98a4b" stroke-width="8"/></g>
        <g transform="translate(1275 ${RT + 12})"><path d="M-40 0 V92 M40 0 V92" stroke-width="13"/><rect x="-52" y="86" width="104" height="16" fill="#e4572e"/><rect x="38" y="92" width="16" height="104" fill="#e4572e"/></g>
        <circle cx="1330" cy="${GROUND - 330}" r="50" fill="#c9a227"/><circle cx="1330" cy="${GROUND - 330}" r="35" fill="#123a57"/>
        <g transform="translate(1000 ${GROUND - 10})"><path d="M0 0 V-34"/><path d="M-32 -34 H32 L18 -68 H-18Z" fill="#d9e2e7"/></g></g>
        ${has('mattress') ? K('mattress', `<g ${ST}>${[0, 1, 2].map(i => `<rect x="${930 + i * 8}" y="${GROUND - 62 - i * 54}" width="300" height="50" rx="20" fill="${['#f7f1e3', '#9fc9ff', '#f7f1e3'][i]}"/><path d="M${985 + i * 8} ${GROUND - 60 - i * 54} v46 M${1080 + i * 8} ${GROUND - 60 - i * 54} v46 M${1175 + i * 8} ${GROUND - 60 - i * 54} v46" stroke="#7d93ad" stroke-width="4"/>`).join('')}</g>`) : ''}
        <rect x="${1080 - RW}" y="${RT}" width="${RW * 2}" height="620" fill="none" stroke="#2c4653" stroke-width="26"/>`, '#0c1f2b'); },
    front: t => { const y = GROUND - lvl(), p = window.SC.p; let s = K('water', water(y, t, 763, 1397, GROUND - 12, lvl() > 400 ? .34 : .58)) + bubbles(1330, GROUND - 20, 7, lvl(), t, 80);
      if (has('light')) { const q = window.SC.p, o = has('light_off') ? 1 - ease(seg(q, .3, .8)) : ease(seg(q, .1, .4)); s += K('light', `<g opacity="${o}"><path d="M770 ${GROUND - 70} L1370 ${y + 10} L1370 ${GROUND - 14} Z" fill="#fff7b8" opacity=".32"/><circle cx="800" cy="${GROUND - 66}" r="78" fill="#fffbe0" opacity=".45"/><circle cx="800" cy="${GROUND - 66}" r="34" fill="#fff"/></g>`); }
      if (has('crabs')) s += K('crabs', crab(1175, GROUND - 105, .9, t) + crab(968, GROUND - 85, .9, t) + crab(1205, GROUND - 40, .8, t));
      if (has('arrows')) s += K('arrows', [845, 1310].map(x => `<path transform="translate(${x} ${y - 60 - 18 * Math.sin(t * 5)})" d="M-15 46 V0 H-36 L0 -46 L36 0 H15 V46Z" fill="#ff4b4b" stroke="${INK}" stroke-width="5"/>`).join(''));
      if (has('cola')) { const a = window.ACT && window.ACT.harrison; const bx = a ? a.x + 72 * a.flip : 1150, by = a ? GROUND - a.lift - 84 : GROUND - 260; s += K('cola', `<g transform="translate(${bx} ${by}) scale(1.25)" ${ST} stroke-width="4"><path d="M-15 38 V-2 Q-15 -16 -7 -26 V-46 H7 V-26 Q15 -16 15 -2 V38Z" fill="#5a2413"/><rect x="-15" y="0" width="30" height="20" fill="#e63946"/><rect x="-9" y="-54" width="18" height="10" fill="#e63946"/></g>`); }
      if (has('wife_thought')) { const k = back(seg(p, .1, .3)); s += K('wife_thought', `<g transform="translate(1215 ${GROUND - 445}) scale(${k})"><g fill="#fff" stroke="${INK}" stroke-width="5"><circle cx="-95" cy="135" r="10"/><circle cx="-72" cy="108" r="17"/><path d="M-120 40 Q-165 0 -118 -42 Q-108 -110 -40 -98 Q10 -140 60 -98 Q130 -100 122 -36 Q160 10 112 48 Q80 98 20 78 Q-40 104 -72 68 Q-112 72 -120 40Z"/></g>
          <g transform="translate(-8 118) scale(.92)"><clipPath id="wfc"><rect x="-100" y="-232" width="210" height="178"/></clipPath><g clip-path="url(#wfc)">${person(0, 0, POSES.STAND, { gender: 'female', age: 'adult', skin: 'dark', hair: 'long', outfit: 'pink', pants: 'navy' }, { flip: -1, ex: 'happy', eyes: 1, t, noShadow: true })}</g></g>
          <path transform="translate(74 -34) scale(${1 + .12 * Math.sin(t * 6)})" d="M0 22 C-34 -4 -20 -28 0 -12 C20 -28 34 -4 0 22Z" fill="#e63946" stroke="${INK}" stroke-width="4"/></g>`); }
      return s; } },
  murky: { interior: true,   // what the diver's helmet camera sees
    near: t => { const p = window.SC.p; let s = `<defs>${lin('murk', '#3f8f86', '#123b42')}</defs><rect x="-900" y="-900" width="4000" height="4000" fill="url(#murk)"/><circle cx="1080" cy="1180" r="430" fill="#e9ffd0" opacity=".28"/><circle cx="1080" cy="1180" r="270" fill="#f4ffe0" opacity=".28"/>`;
      s += `<path d="M400 500 L760 560 L720 1900 L400 1900Z M1760 500 L1420 590 L1470 1900 L1760 1900Z" fill="#7d2018" opacity=".55" stroke="${INK}" stroke-width="6"/>`;
      for (let i = 0; i < 46; i++) s += `<circle cx="${620 + rnd(i) * 920 + Math.sin(t + i) * 12}" cy="${640 + (rnd(i + 5) * 1000 + t * 14) % 1000}" r="${2 + rnd(i + 2) * 5}" fill="#eaffea" opacity=".45"/>`;
      if (has('hand')) s += K('hand', `<g transform="translate(${1080 + Math.sin(t * 2) * 12} ${lerp(1900, 1440, easeOut(seg(p, .1, .5)))}) rotate(${Math.sin(t * 2.4) * 5})">${bighand('#7a4a2e', '#55301c')}</g>`);
      if (has('grip')) { const q = easeOut(seg(p, .05, .35)), g = `<g transform="translate(${lerp(1420, 1132, q)} ${lerp(1010, 1150, q)}) rotate(218) scale(.95)">${bighand('#2f6fd6', '#8fb7ff', true, .12)}</g>`;
        s += K('grip', g + `<g transform="translate(${lerp(760, 1010, q)} ${lerp(1500, 1300, q)}) rotate(38) scale(.95)">${bighand('#7a4a2e', '#55301c', false, .12)}</g>` + (q >= .98 ? `<g transform="translate(1048 1252) rotate(38)">${[0, 1, 2, 3].map(i => `<rect x="-62" y="${-78 + i * 39}" width="124" height="37" rx="18" fill="#2f6fd6" stroke="${INK}" stroke-width="6"/>`).join('')}</g><g transform="translate(1118 1166) rotate(38)">${[0, 1, 2].map(i => `<rect x="-20" y="${-78 + i * 39}" width="92" height="37" rx="18" fill="#7a4a2e" stroke="${INK}" stroke-width="6"/>`).join('')}</g>` : '')); }
      return s + bubbles(1290, 1500, 9, 700, t, 90); } },
  chamber: { interior: true,
    near: t => cabinShell(`<rect x="300" y="300" width="1560" height="${GROUND - 300}" fill="#dff1ee"/><rect x="300" y="${GROUND - 150}" width="1560" height="150" fill="#a8d5cb"/><rect x="300" y="${GROUND}" width="1560" height="900" fill="#93a9b3"/>
      <g transform="translate(1390 ${GROUND - 470})" ${ST}><rect x="-52" y="-52" width="104" height="104" rx="16" fill="#fff"/><path d="M0 -32 V32 M-32 0 H32" stroke="#e63946" stroke-width="22" stroke-linecap="butt"/></g>
      ${K('chamber', `<g transform="translate(1040 ${GROUND - 200})"><g ${ST}><path d="M-200 150 V200 M200 150 V200" stroke-width="30"/><rect x="-300" y="-170" width="600" height="330" rx="150" fill="#ffb52e"/><path d="M-190 -170 V160 M190 -170 V160" stroke-width="12"/><circle r="138" fill="#33404d"/></g><clipPath id="chc"><circle r="120"/></clipPath><g clip-path="url(#chc)"><rect x="-130" y="-130" width="260" height="260" fill="#fff3cf"/>${mini(0, 128, 1.12, { ...HARRISON, outfit: 'white' }, { ...POSES.STAND, uA: -50 + Math.sin(t * 4) * 10, fA: -30 }, 'happy', t)}<path d="M-90 -60 L-40 -110" stroke="#fff" stroke-width="14" opacity=".6"/></g>
        <g ${ST}><circle cx="-245" cy="-30" r="30" fill="#fff"/><path d="M-245 -30 l${Math.sin(t) * 6 + 10} -16"/></g><rect x="-175" y="-232" width="350" height="54" rx="10" fill="#1b1e27"/><text y="-192" font-size="37" text-anchor="middle" fill="#ffd23f" font-family="Arial Black">DRUCKKAMMER</text></g>`)}`, '#5b7383') },
  beach: { interior: true,
    near: t => `<defs>${lin('bsky', '#4fb4f2', '#e3f6ff')}</defs><rect x="-900" y="-900" width="4000" height="2300" fill="url(#bsky)"/><circle cx="1290" cy="760" r="80" fill="#ffe066"/><circle cx="1290" cy="760" r="130" fill="#ffe066" opacity=".3"/>${K('sea', `<rect x="-900" y="1190" width="4000" height="300" fill="#2b9fc9"/>${wave(1245, 8, 90, 1.6, '#48b9dd', t)}${wave(1330, 10, 120, 1.9, '#7fd6ee', t)}`)}
      <path d="M-900 1420 Q600 1370 1080 1410 T3100 1400 V3200 H-900Z" fill="#fff" opacity=".9"/><path d="M-900 1436 Q600 1386 1080 1426 T3100 1416 V3200 H-900Z" fill="#f3d9a0"/>${palm(830, 1500, 1.5)}` },
});
// objects handled inside the places above (listed so the drawing loop knows them)
for (const k of ['tug', 'coast', 'crew12', 'big_wave', 'sinking', 'candles11', 'wreck', 'cutaway', 'depth', 'dive_ship', 'capsize', 'mattress', 'light', 'light_off', 'crabs', 'arrows', 'cola', 'wife_thought', 'hand', 'grip']) PROPS[k] = () => '';
const FRONT_ = {   // held or placed in front of people
  certificate: x => `<g transform="translate(${x} ${GROUND - 350}) rotate(7)" ${ST}><rect x="-86" y="-60" width="172" height="120" rx="8" fill="#fffbe8"/><rect x="-74" y="-48" width="148" height="96" fill="none" stroke="#c9a227"/><circle cx="46" cy="26" r="17" fill="#e63946"/></g><text transform="translate(${x} ${GROUND - 350}) rotate(7)" y="-8" font-size="27" text-anchor="middle" fill="${INK}" font-family="Arial Black">TAUCHER</text>`,
};
for (const k in FRONT_) { FRONT_PROPS[k] = FRONT_[k]; PROPS[k] = () => ''; }
// clothes on top of a person: diving helmet, tank and fins, or a chef's hat
function gearUnder(g) { return g === 'diver' ? `<rect x="-58" y="-76" width="34" height="76" rx="15" fill="#ffd23f" stroke="${INK}" stroke-width="4"/>` : ''; }
function gearOver(g) {
  if (g === 'chef') return `<g stroke="${INK}" stroke-width="3.5" fill="#fff"><path d="M-20 -128 Q-48 -160 -16 -170 Q6 -194 28 -170 Q58 -160 32 -128Z"/><rect x="-20" y="-134" width="52" height="16" rx="4"/></g>`;
  if (g === 'diver' || g === 'mask') return `<circle cx="6" cy="-103" r="47" fill="#bff0ff" fill-opacity=".1" stroke="#ffd23f" stroke-width="10"/><circle cx="6" cy="-103" r="52" fill="none" stroke="${INK}" stroke-width="3.5"/><path d="M-20 -124 Q-8 -140 10 -140" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/><rect x="-20" y="-66" width="52" height="13" rx="5" fill="#c9a227" stroke="${INK}" stroke-width="3"/>
    ${g === 'diver' ? `<rect x="26" y="-160" width="32" height="20" rx="6" fill="#33404d" stroke="${INK}" stroke-width="3"/><path d="M58 -152 L250 -200 L250 -90Z" fill="#fff7b8" opacity=".32"/>` : ''}`;
  return '';
}
