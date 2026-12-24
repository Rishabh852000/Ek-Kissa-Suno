// ---------------------------------------------------------------- party kit: cake, balloons, gift, banner, confetti, phone, laptop, clock
function cake(x, t, mode) {   // mode: lit | blown | cut
  const y = GROUND;
  let s = `<g transform="translate(${x} ${y})">
    <rect x="-70" y="-150" width="140" height="150" fill="#8d6e63" stroke="${INK}" stroke-width="4"/>
    <rect x="-150" y="-110" width="300" height="20" fill="#f8bbd0"/>
    <path d="M-150 0 L-150 -120 Q0 -150 150 -120 L150 0Z" fill="#ff8fb1" stroke="${INK}" stroke-width="5"/>
    <path d="M-150 -120 Q-120 -90 -100 -118 Q-75 -88 -50 -118 Q-25 -88 0 -118 Q25 -88 50 -118 Q75 -88 100 -118 Q120 -90 150 -120 Q0 -150 -150 -120Z" fill="#ffffff" stroke="${INK}" stroke-width="4"/>
    <path d="M-110 -235 L-110 -150 Q0 -175 110 -150 L110 -235Z" fill="#ffd1e0" stroke="${INK}" stroke-width="5"/>
    <ellipse cx="0" cy="-237" rx="110" ry="22" fill="#fff3f7" stroke="${INK}" stroke-width="4"/>
    ${[-55, -20, 20, 55].map((c, i) => `<circle cx="${c * 1.6}" cy="${-60 - (i % 2) * 18}" r="9" fill="${['#ffd23f', '#4dabf7', '#69db7c', '#e63946'][i]}"/>`).join('')}`;
  if (mode === 'cut') s += `<path d="M10 -237 L110 -237 L110 -150 L10 -160Z" fill="#8d6e63" stroke="${INK}" stroke-width="3"/>
    <g transform="translate(170 -40)"><path d="M0 0 L90 0 L90 -70 L0 -60Z" fill="#ffd1e0" stroke="${INK}" stroke-width="4"/><rect x="-10" y="0" width="110" height="12" rx="6" fill="#ffffff" stroke="${INK}" stroke-width="3"/></g>
    <g transform="translate(60 -260) rotate(25)"><rect x="-6" y="-120" width="12" height="120" fill="#d0d6dc" stroke="${INK}" stroke-width="3"/><rect x="-10" y="0" width="20" height="60" rx="6" fill="#e63946" stroke="${INK}" stroke-width="3"/></g>`;
  for (const [i, c] of [-70, -25, 25, 70].entries()) {
    if (mode === 'cut' && c > 10) continue;
    s += `<rect x="${c - 7}" y="-300" width="14" height="62" fill="${['#4dabf7', '#ffd23f', '#e63946', '#69db7c'][i]}" stroke="${INK}" stroke-width="3"/>`;
    if (mode === 'blown') s += `<path d="M${c} -305 q-14 -26 4 -48 q16 -22 -2 -48" stroke="#cfd8dc" stroke-width="7" fill="none" opacity=".75" stroke-linecap="round"/>`;
    else { const f = 1 + 0.15 * Math.sin(t * 18 + i * 2);
      s += `<circle cx="${c}" cy="-318" r="30" fill="#ffd23f" opacity=".3"/><path d="M${c} -${300 + 40 * f} Q${c + 14} -312 ${c} -300 Q${c - 14} -312 ${c} -${300 + 40 * f}Z" fill="#ffb020" stroke="#e8590c" stroke-width="3"/>`; }
  }
  return s + `</g>`;
}
function balloons(x, t) {
  const cols = ['#e63946', '#ffd23f', '#4dabf7', '#ff8fb1', '#69db7c'];
  let s = '';
  cols.forEach((c, i) => { const bx = x + (i - 2) * 75 + Math.sin(t * 1.6 + i) * 10, by = GROUND - 520 - (i % 2) * 80 + Math.sin(t * 2 + i) * 14;
    s += `<path d="M${bx} ${by + 95} Q${bx + 20} ${by + 260} ${x + (i - 2) * 12} ${GROUND - 160}" stroke="#555" stroke-width="3" fill="none"/>
      <ellipse cx="${bx}" cy="${by}" rx="62" ry="78" fill="${c}" stroke="${INK}" stroke-width="4"/><path d="M${bx - 10} ${by + 76} L${bx + 10} ${by + 76} L${bx} ${by + 92}Z" fill="${c}" stroke="${INK}" stroke-width="3"/>
      <ellipse cx="${bx - 20}" cy="${by - 28}" rx="14" ry="22" fill="#fff" opacity=".55"/>`; });
  return s + `<rect x="${x - 40}" y="${GROUND - 170}" width="80" height="40" rx="10" fill="#9e9e9e" stroke="${INK}" stroke-width="3"/>`;
}
function giftBox(x, t) {
  const b = Math.abs(Math.sin(t * 3)) * 8;
  return `<g transform="translate(${x} ${GROUND - b})"><rect x="-110" y="-190" width="220" height="190" rx="8" fill="#7b2ff7" stroke="${INK}" stroke-width="5"/>
    <rect x="-125" y="-230" width="250" height="55" rx="8" fill="#9b5cff" stroke="${INK}" stroke-width="5"/>
    <rect x="-18" y="-230" width="36" height="230" fill="#ffd23f" stroke="${INK}" stroke-width="3"/>
    <path d="M0 -230 C-90 -320 -120 -230 0 -232 C120 -230 90 -320 0 -230Z" fill="#ffd23f" stroke="${INK}" stroke-width="4"/>
    ${sparkle(-130, -250, 16, '#fff6b0', t * 90)}${sparkle(120, -120, 12, '#fff6b0', -t * 90)}</g>`;
}
function banner(x, t) {
  const txt = (window.EP && EP.banner_text) || 'Happy Birthday!', n = [...txt].length, w = Math.max(560, n * 37);
  let flags = '';
  for (let i = 0; i < 16; i++) { const fx = x - w / 2 - 120 + i * (w + 240) / 15;
    flags += `<path d="M${fx - 30} ${GROUND - 700 + Math.abs(i - 7.5) * 6} L${fx + 30} ${GROUND - 700 + Math.abs(i - 7.5) * 6} L${fx} ${GROUND - 640 + Math.abs(i - 7.5) * 6}Z" fill="${['#e63946', '#ffd23f', '#4dabf7', '#69db7c', '#ff8fb1'][i % 5]}" stroke="${INK}" stroke-width="2"/>`; }
  return `${flags}<g transform="translate(${x} ${GROUND - 560}) rotate(${Math.sin(t * 1.5) * 1.5})"><rect x="${-w / 2}" y="-70" width="${w}" height="120" rx="18" fill="#ffffff" stroke="${INK}" stroke-width="6"/>
    <text y="18" font-size="52" font-weight="900" text-anchor="middle" fill="#e63946" stroke="#fff" stroke-width="3" paint-order="stroke">${txt}</text></g>`;
}
function phone(x, t) {   // a smartphone on a little table, buzzing (video call)
  const sh = Math.sin(t * 40) * 3;
  return `<g transform="translate(${x + sh} ${GROUND - 330})"><rect x="-70" y="-130" width="140" height="250" rx="22" fill="#222" stroke="${INK}" stroke-width="5"/>
    <rect x="-58" y="-112" width="116" height="200" rx="10" fill="#69db7c"/><circle cx="0" cy="-40" r="30" fill="#fff"/>
    <path d="M-14 -50 l12 10 l-12 10z" fill="#69db7c"/><text y="40" font-size="26" text-anchor="middle" fill="#fff" font-weight="900">Video Call</text>
    ${[1, 2].map(k => `<path d="M${-95 - k * 20} -60 q-20 40 0 80 M${95 + k * 20} -60 q20 40 0 80" stroke="#fff" stroke-width="6" fill="none" opacity="${.5 + .5 * Math.sin(t * 10 + k)}"/>`).join('')}</g>
    <rect x="${x - 120}" y="${GROUND - 200}" width="240" height="24" fill="#8d6e63" stroke="${INK}" stroke-width="4"/><rect x="${x - 100}" y="${GROUND - 176}" width="20" height="176" fill="#6d4c41"/><rect x="${x + 80}" y="${GROUND - 176}" width="20" height="176" fill="#6d4c41"/>`;
}
function laptop(x, t) {
  return `<g transform="translate(${x} ${GROUND - 200})"><rect x="-140" y="-170" width="280" height="170" rx="12" fill="#37474f" stroke="${INK}" stroke-width="5"/>
    <rect x="-125" y="-155" width="250" height="140" fill="#4dabf7"/>${[0, 1, 2, 3].map(k => `<rect x="-105" y="${-140 + k * 30}" width="${120 + 80 * Math.abs(Math.sin(t * 2 + k))}" height="12" fill="#e3f2fd"/>`).join('')}
    <path d="M-170 0 L170 0 L150 20 L-150 20Z" fill="#90a4ae" stroke="${INK}" stroke-width="4"/></g>
    <rect x="${x - 200}" y="${GROUND - 180}" width="400" height="24" fill="#8d6e63" stroke="${INK}" stroke-width="4"/><rect x="${x - 180}" y="${GROUND - 156}" width="20" height="156" fill="#6d4c41"/><rect x="${x + 160}" y="${GROUND - 156}" width="20" height="156" fill="#6d4c41"/>`;
}
function wallClock(x, t) {   // midnight: both hands on 12, a little shake
  return `<g transform="translate(${x} ${GROUND - 400}) scale(.75) rotate(${Math.sin(t * 20) * 2})"><circle r="110" fill="#fff" stroke="${INK}" stroke-width="10"/>
    ${[...Array(12)].map((_, i) => `<line x1="0" y1="-92" x2="0" y2="-78" stroke="${INK}" stroke-width="6" transform="rotate(${i * 30})"/>`).join('')}
    <line x1="0" y1="0" x2="0" y2="-55" stroke="${INK}" stroke-width="10" stroke-linecap="round"/><line x1="0" y1="0" x2="4" y2="-85" stroke="#e63946" stroke-width="6" stroke-linecap="round"/><circle r="10" fill="${INK}"/>
    <text y="58" font-size="34" text-anchor="middle" fill="${INK}" font-weight="900">12:00</text></g>`;
}
function confetti(t) {   // screen-space falling paper bits
  let s = '';
  for (let i = 0; i < 90; i++) { const x = rnd(i + 3) * 1080, y = ((rnd(i + 7) * 2100 + t * (220 + rnd(i) * 260)) % 2100) - 100, r = t * (100 + rnd(i + 1) * 200) + i * 40;
    s += `<rect x="${x}" y="${y}" width="${14 + rnd(i + 2) * 10}" height="8" fill="${['#e63946', '#ffd23f', '#4dabf7', '#69db7c', '#ff8fb1', '#9b5cff'][i % 6]}" transform="rotate(${r} ${x} ${y})"/>`; }
  return s;
}
Object.assign(PROPS, {
  cake: (x, t) => cake(x, t, 'lit'), cake_blown: (x, t) => cake(x, t, 'blown'), cake_cut: (x, t) => cake(x, t, 'cut'),
  balloons: (x, t) => balloons(x, t), gift_box: (x, t) => giftBox(x, t), banner: (x, t) => banner(x, t),
  phone: (x, t) => phone(x, t), laptop: (x, t) => laptop(x, t), wall_clock: (x, t) => wallClock(x, t),
});

// ---------------------------------------------------------------- small glowing orange robot friend, sofa, fireworks
function claudeBot(x, ground, o, t) {
  const y = ground - 70 + Math.sin(t * 3) * 10 - (o.hop ? Math.abs(Math.sin(t * 9)) * 30 : 0), c = '#ff8a3d', d = '#d9622b', blink = (t % 3.1) < .12;
  const wave = o.talking || o.hop ? Math.sin(t * 10) * 25 : 0;
  return `<ellipse cx="${x}" cy="${ground + 4}" rx="48" ry="8" fill="#000" opacity=".2"/><circle cx="${x}" cy="${y - 70}" r="${135 + 8 * Math.sin(t * 4)}" fill="#ffb066" opacity=".22"/><circle cx="${x}" cy="${y - 70}" r="95" fill="#ffc48a" opacity=".25"/>
  <g transform="translate(${x} ${y}) scale(${o.flip} 1)" opacity="${o.op}">
    <path d="M-20 2 L20 2 L0 ${34 + 10 * Math.sin(t * 25)}Z" fill="#ffd23f" opacity=".8"/>
    <g transform="translate(-42 -42) rotate(${20 - wave})"><rect x="-26" y="-9" width="30" height="18" rx="9" fill="${d}" stroke="${INK}" stroke-width="3.5"/></g>
    <g transform="translate(42 -42) rotate(${-20 + wave})"><rect x="-4" y="-9" width="30" height="18" rx="9" fill="${d}" stroke="${INK}" stroke-width="3.5"/></g>
    <rect x="-40" y="-62" width="80" height="66" rx="26" fill="${c}" stroke="${INK}" stroke-width="4"/><circle cx="0" cy="-30" r="${10 + 2 * Math.sin(t * 6)}" fill="#fff3c4" stroke="${INK}" stroke-width="2.5"/>
    <line x1="0" y1="-146" x2="0" y2="-170" stroke="${INK}" stroke-width="5"/><circle cx="0" cy="-176" r="10" fill="#ffd23f" stroke="${INK}" stroke-width="3"/>
    <rect x="-58" y="-148" width="116" height="88" rx="34" fill="${c}" stroke="${INK}" stroke-width="4"/><rect x="-44" y="-134" width="88" height="58" rx="22" fill="#2b1d1a"/>
    ${blink ? `<path d="M-28 -108 h18 M10 -108 h18" stroke="#ffe9b8" stroke-width="6" stroke-linecap="round"/>` : `<ellipse cx="-18" cy="-110" rx="9" ry="12" fill="#ffe9b8"/><ellipse cx="20" cy="-110" rx="9" ry="12" fill="#ffe9b8"/>`}
    ${o.talking && Math.sin(t * 20) > 0 ? `<ellipse cx="1" cy="-88" rx="11" ry="7" fill="#ffe9b8"/>` : `<path d="M-12 -91 Q1 -80 14 -91" stroke="#ffe9b8" stroke-width="4.5" fill="none" stroke-linecap="round"/>`}
  </g>`;
}
function sofa(x) {
  return `<g transform="translate(${x} ${GROUND + 20})"><rect x="-330" y="-125" width="660" height="125" rx="30" fill="#2a9d8f" stroke="${INK}" stroke-width="5"/><rect x="-360" y="-105" width="70" height="115" rx="28" fill="#238277" stroke="${INK}" stroke-width="5"/>
    <rect x="290" y="-105" width="70" height="115" rx="28" fill="#238277" stroke="${INK}" stroke-width="5"/><path d="M0 -122 V-4" stroke="${INK}" stroke-width="4" opacity=".5"/></g>`;
}
const FRONT_PROPS = { sofa: x => sofa(x) };        // drawn in front of the people (to hide behind)
PROPS.cake_small = (x, t) => `<g transform="translate(${x} ${GROUND}) scale(.5) translate(${-x} ${-GROUND})">${cake(x, t, 'lit')}</g>`;
PROPS.door = x => `<g transform="translate(${x} ${GROUND})"><rect x="-110" y="-420" width="220" height="420" fill="#a0673a" stroke="${INK}" stroke-width="7"/><rect x="-75" y="-380" width="150" height="140" rx="8" fill="#8a5630"/><rect x="-75" y="-210" width="150" height="160" rx="8" fill="#8a5630"/><circle cx="78" cy="-200" r="11" fill="#ffd23f" stroke="${INK}" stroke-width="3"/><circle cx="150" cy="-230" r="16" fill="#e63946" stroke="${INK}" stroke-width="4"/></g>`;
function fireworks(t) {   // screen space
  let s = '';
  for (let i = 0; i < 7; i++) {
    const per = 1.7, k = t / per + i * .29, n = Math.floor(k), f = k - n, sd = n * 7 + i * 13, x = 120 + rnd(sd) * 840, y = 180 + rnd(sd + 3) * 560, c = ['#ffd23f', '#ff6b9d', '#4dabf7', '#69db7c', '#ff8a3d'][(n + i) % 5];
    const r = 190 * (1 - Math.pow(1 - f, 3));
    for (let a = 0; a < 16; a++) { const an = a * Math.PI / 8, x2 = x + Math.cos(an) * r, y2 = y + Math.sin(an) * r + f * f * 50;
      s += `<line x1="${x + Math.cos(an) * r * .7}" y1="${y + Math.sin(an) * r * .7 + f * f * 40}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="7" stroke-linecap="round" opacity="${1 - f}"/>`; }
  }
  return s;
}
