// ---------------------------------------------------------------- travel kit: airplane cabin, airplane, river
Object.assign(SETTINGS, {
  plane: {      // inside an airliner: oval windows with clouds (lightning outside at night), seat rows, gentle shaking
    interior: true,
    near: t => {
      const bob = Math.sin(t * 7) * 3, night = L.tint > .3;
      let s = `<g transform="translate(0 ${bob})"><rect x="-900" y="0" width="4000" height="${GROUND}" fill="${tint('#e9e4da')}"/>
        <path d="M-900 0 L3100 0 L3100 ${GROUND - 1080} Q1100 ${GROUND - 900} -900 ${GROUND - 1080}Z" fill="${tint('#d4cec2')}"/>
        <rect x="-900" y="${GROUND - 1010}" width="4000" height="70" fill="${tint('#c9c2b4')}" stroke="${INK}" stroke-width="4"/>`;
      for (let i = 0; i < 10; i++) {
        const x = -700 + i * 380, wy = GROUND - 560;
        let out = `<rect x="${x - 90}" y="${wy - 120}" width="180" height="240" fill="${night ? '#141a33' : '#8fcbff'}"/>`;
        for (let k = 0; k < 2; k++) { const cx = x - 90 + ((k * 110 - t * 260) % 260 + 260) % 260;
          out += `<ellipse cx="${cx}" cy="${wy + 40 - k * 50}" rx="60" ry="22" fill="${night ? '#3b4366' : '#ffffff'}"/>`; }
        s += `<clipPath id="pw${i}"><ellipse cx="${x}" cy="${wy}" rx="62" ry="92"/></clipPath><g clip-path="url(#pw${i})">${out}</g>
          <ellipse cx="${x}" cy="${wy}" rx="62" ry="92" fill="none" stroke="${INK}" stroke-width="9"/>`;
      }
      for (let i = 0; i < 10; i++) { const x = -760 + i * 380;   // seat backs
        s += `<rect x="${x}" y="${GROUND - 330}" width="150" height="200" rx="40" fill="${tint('#2f5fa8')}" stroke="${INK}" stroke-width="5"/>
          <rect x="${x + 20}" y="${GROUND - 330}" width="110" height="60" rx="18" fill="${tint('#e6e6e6')}"/>`; }
      s += `</g><rect x="-900" y="${GROUND - 130}" width="4000" height="1700" fill="${tint('#5a5f6e')}"/>
        <rect x="-900" y="${GROUND - 130}" width="4000" height="30" fill="${tint('#7a3b3b')}"/>`;
      return s;
    },
  },
});
function airplane(x, y, t, broken) {   // side view, flying right
  const by = Math.sin(t * 2) * 10;
  const body = `<path d="M-330 0 Q-330 -60 -250 -60 L260 -60 Q350 -55 380 0 Q350 40 260 45 L-250 45 Q-330 45 -330 0Z" fill="#f4f4f4" stroke="${INK}" stroke-width="6"/>
    <path d="M-300 -50 L-360 -190 L-280 -190 L-200 -55Z" fill="#c0392b" stroke="${INK}" stroke-width="5"/>
    <rect x="-250" y="-6" width="560" height="14" fill="#c0392b"/>
    ${[...Array(9)].map((_, i) => `<circle cx="${-190 + i * 52}" cy="-24" r="11" fill="#2b4b7a" stroke="${INK}" stroke-width="2.5"/>`).join('')}`;
  const wing = `<path d="M-40 10 L-150 170 L-70 170 L80 10Z" fill="#d9d9d9" stroke="${INK}" stroke-width="5"/>`;
  if (!broken) return `<g transform="translate(${x} ${y + by})">${wing}${body}</g>`;
  const k = Math.min(1, (t % 100) * 0), s = Math.sin(t * 3) * 6;
  return `<g transform="translate(${x} ${y + by})"><g transform="rotate(${18 + s})">${wing}<g clip-path="inset(0 0 0 0)">${body}</g></g>
    <path d="M40 -70 L10 -10 L50 -20 L20 60" stroke="#ffd23f" stroke-width="12" fill="none" stroke-linejoin="round"/>
    <circle cx="60" cy="0" r="${70 + 15 * Math.sin(t * 9)}" fill="#ff8a3d" opacity=".55"/><circle cx="60" cy="0" r="40" fill="#ffd23f" opacity=".7"/></g>`;
}
function river(x, t) {   // a jungle stream across the front of the ground
  let s = `<path d="M-900 ${GROUND + 40} Q1080 ${GROUND - 10} 3100 ${GROUND + 40} L3100 ${GROUND + 170} Q1080 ${GROUND + 120} -900 ${GROUND + 170}Z" fill="#3f8fd1" opacity=".9"/>`;
  for (let i = 0; i < 14; i++) { const wx = ((i * 230 + t * 120) % 3200) - 700;
    s += `<path d="M${wx} ${GROUND + 90} q30 -12 60 0" stroke="#bfe6ff" stroke-width="5" fill="none" stroke-linecap="round"/>`; }
  return s;
}
Object.assign(PROPS, {
  airplane: (x, t) => airplane(x, GROUND - 480, t, false),
  airplane_crash: (x, t) => airplane(x, GROUND - 480, t, true),
  river: (x, t) => river(x, t),
});

// ---------------------------------------------------------------- hospital: white-green walls, red cross, beds, drip stands
Object.assign(SETTINGS, {
  hospital: {
    interior: true,
    near: t => {
      let s = `<rect x="-900" y="0" width="4000" height="${GROUND}" fill="${tint('#e8f3ef')}"/>
        <rect x="-900" y="${GROUND - 420}" width="4000" height="420" fill="${tint('#bfe0d6')}"/>
        <rect x="-900" y="${GROUND - 430}" width="4000" height="14" fill="${tint('#8fbfb2')}"/>`;
      // red cross sign and a window
      s += `<g transform="translate(1080 ${GROUND - 580})"><rect x="-120" y="-120" width="240" height="240" rx="30" fill="#ffffff" stroke="${INK}" stroke-width="7"/>
          <rect x="-30" y="-90" width="60" height="180" fill="#e63946"/><rect x="-90" y="-30" width="180" height="60" fill="#e63946"/></g>`;
      for (const wx of [620, 1540]) s += `<g transform="translate(${wx} ${GROUND - 680})"><rect x="-170" y="-150" width="340" height="300" fill="${L.tint > .3 ? '#0b1026' : '#9fd3ff'}" stroke="${INK}" stroke-width="9"/>
          <line x1="0" y1="-150" x2="0" y2="150" stroke="${INK}" stroke-width="7"/><rect x="-190" y="-170" width="70" height="340" fill="#7fc8b4" opacity=".85"/><rect x="120" y="-170" width="70" height="340" fill="#7fc8b4" opacity=".85"/></g>`;
      // beds along the wall
      for (const bx of [200, 1960]) s += hospitalBed(bx, 0.85);
      s += `<rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#cfd8dc')}"/>`;
      for (let i = 0; i < 40; i++) s += `<line x1="${-900 + i * 110}" y1="${GROUND}" x2="${-900 + i * 110 - 200}" y2="${GROUND + 600}" stroke="#b0bec5" stroke-width="3"/>`;
      return s;
    },
  },
});
function hospitalBed(x, k = 1) {   // white bed with pillow, green blanket and a drip stand
  return `<g transform="translate(${x} ${GROUND}) scale(${k})">
    <rect x="-230" y="-260" width="20" height="260" fill="#9aa5ad" stroke="${INK}" stroke-width="4"/><rect x="210" y="-200" width="20" height="200" fill="#9aa5ad" stroke="${INK}" stroke-width="4"/>
    <rect x="-230" y="-190" width="460" height="70" rx="16" fill="#ffffff" stroke="${INK}" stroke-width="5"/>
    <rect x="-40" y="-205" width="270" height="70" rx="20" fill="#5fb89a" stroke="${INK}" stroke-width="4"/>
    <ellipse cx="-150" cy="-200" rx="70" ry="28" fill="#ffffff" stroke="${INK}" stroke-width="4"/>
    <line x1="-300" y1="0" x2="-300" y2="-430" stroke="#9aa5ad" stroke-width="8"/><path d="M-340 -430 L-260 -430" stroke="#9aa5ad" stroke-width="8"/>
    <rect x="-325" y="-420" width="50" height="80" rx="12" fill="#cdeffd" stroke="${INK}" stroke-width="4"/><path d="M-300 -340 Q-290 -250 -230 -220" stroke="#9fc6d6" stroke-width="4" fill="none"/></g>`;
}
Object.assign(PROPS, { hospital_bed: (x, t) => hospitalBed(x) });

// ---------------------------------------------------------------- mine: rock tunnel, wooden support frames, hanging lamps, rails
Object.assign(SETTINGS, {
  mine: {
    interior: true,
    near: t => {
      let s = `<rect x="-900" y="-1600" width="4000" height="${GROUND + 1600}" fill="${tint('#6b4a32')}"/>`;
      for (let i = 0; i < 60; i++) {           // rock texture
        const x = -880 + rnd(i + 11) * 3960, y = -300 + rnd(i + 23) * (GROUND + 250), r = 40 + rnd(i + 5) * 110;
        s += `<ellipse cx="${x}" cy="${y}" rx="${r * 1.4}" ry="${r}" fill="${tint(['#7a5638', '#5a3f2a', '#8a6444'][i % 3])}" opacity=".9"/>`;
      }
      // tunnel ceiling arch, darker
      s += `<path d="M-900 -1600 L3100 -1600 L3100 ${GROUND - 1250} Q1080 ${GROUND - 1450} -900 ${GROUND - 1250} Z" fill="${tint('#3a281c')}"/>`;
      for (let i = 0; i < 7; i++) {             // wooden support frames
        const x = -700 + i * 640;
        s += `<g transform="translate(${x} ${GROUND})" stroke="${INK}" stroke-width="5">
          <rect x="-40" y="-680" width="56" height="680" fill="${tint('#b07a45')}"/><rect x="420" y="-680" width="56" height="680" fill="${tint('#b07a45')}"/>
          <rect x="-70" y="-740" width="576" height="70" fill="${tint('#c48a52')}"/></g>`;
        const lx = x + 218, ly = GROUND - 690, sw = Math.sin(t * 1.3 + i) * 4;   // hanging lamp
        const on = 0.75 + 0.25 * Math.abs(Math.sin(t * 7 + i * 3));
        s += `<g transform="translate(${lx} ${ly}) rotate(${sw})"><line x1="0" y1="0" x2="0" y2="70" stroke="${INK}" stroke-width="4"/>
          <circle cx="0" cy="95" r="260" fill="#ffcf6b" opacity="${(.3 * on).toFixed(3)}"/><circle cx="0" cy="92" r="24" fill="#ffe7a3" opacity="${on.toFixed(2)}" stroke="${INK}" stroke-width="3"/></g>`;
      }
      s += `<rect x="-900" y="${GROUND}" width="4000" height="1500" fill="${tint('#7a6450')}"/>`;
      // rails
      s += `<rect x="-900" y="${GROUND + 90}" width="4000" height="14" fill="${tint('#8c8c8c')}"/><rect x="-900" y="${GROUND + 190}" width="4000" height="14" fill="${tint('#8c8c8c')}"/>`;
      for (let i = 0; i < 40; i++) s += `<rect x="${-880 + i * 100}" y="${GROUND + 80}" width="40" height="140" fill="${tint('#5b3a26')}" opacity=".8"/>`;
      return s;
    },
  },
});

// ---------------------------------------------------------------- rockfall: a huge boulder pile blocking a tunnel, dust drifting off it
function rockfall(x, t) {
  let s = `<g transform="translate(${x} ${GROUND})">`;
  const stones = [[-260, 0, 230], [60, 0, 260], [330, 0, 200], [-120, -260, 210], [200, -250, 220], [40, -470, 190], [-330, -200, 140], [390, -210, 150]];
  stones.forEach(([sx, sy, r], i) => {
    s += `<path d="M${sx - r} ${sy} Q${sx - r * .9} ${sy - r * .9} ${sx - r * .1} ${sy - r} Q${sx + r * .8} ${sy - r * .85} ${sx + r} ${sy} Z" fill="${tint(['#7b6f66', '#8d8f9e', '#6a5d52'][i % 3])}" stroke="${INK}" stroke-width="6"/>
      <path d="M${sx - r * .4} ${sy - r * .55} l${r * .3} ${r * .15} M${sx + r * .2} ${sy - r * .7} l${r * .2} ${r * .25}" stroke="${INK}" stroke-width="4" opacity=".5"/>`;
  });
  for (let i = 0; i < 14; i++) {           // dust
    const k = (t * .35 + rnd(i + 80)) % 1, dx = -450 + rnd(i + 90) * 900, dy = -200 - k * 500;
    s += `<circle cx="${dx + Math.sin(t + i) * 30}" cy="${dy}" r="${50 + k * 90}" fill="#cbb79f" opacity="${(.35 * (1 - k)).toFixed(3)}"/>`;
  }
  return s + '</g>';
}
Object.assign(PROPS, { rockfall: (x, t) => rockfall(x, t) });
