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
