/* Detailed 2D people: real face structure, beards, wrinkles, fingers, layered clothes with folds and shadow side.
   Replaces person() of engine.js (same poses, same call). Old look: EP.style = "classic".
   Rig units: hip = 0,0; standing hip height 128; shoulders -92; neck -106; head about 66 tall. World scale .8. */
const HUMAN = () => !(window.EP && window.EP.style === 'classic');
const HR = 1.6, HW = .8;                                    // old pose units -> rig units, rig units -> world
const HSC = age => age === 'child' ? .74 : age === 'young' ? .98 : 1;
const faceY = a => a.lift + (a.P.hipH * HR + (Math.abs(a.P.body) > 45 ? 10 : 138)) * HW * HSC(a.look.age) * (a.s || 1);   // height of the face above the ground
const SK = { light: ['#f0c39b', '#d79c72', '#b9744d'], medium: ['#cf935f', '#ab6f42', '#83502c'], dark: ['#96603a', '#744525', '#532f18'] };
const shade = (c, k = .25) => mix(c, '#1c1030', k), lite = (c, k = .2) => mix(c, '#fff3d6', k);
const PEN = '#23160f';                                       // warm dark outline
let HUID = 0;
const hp = (d, f, w = 3, x = '') => `<path d="${d}" fill="${f}" stroke="${PEN}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
const hl = (d, c = PEN, w = 3, x = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;

// ------------------------------------------------------------ head (own units: about 150 tall, centre of the face 0,0)
const FACE = {
  male:   'M-51 -22 C-53 -70 -30 -90 0 -90 C30 -90 53 -70 51 -22 C51 8 49 34 39 52 C29 70 14 79 0 79 C-14 79 -29 70 -39 52 C-49 34 -51 8 -51 -22Z',
  female: 'M-48 -22 C-50 -70 -30 -88 0 -88 C30 -88 50 -70 48 -22 C49 6 45 30 33 50 C23 66 10 77 0 77 C-10 77 -23 66 -33 50 C-45 30 -49 6 -48 -22Z',
  child:  'M-53 -16 C-55 -66 -32 -86 0 -86 C32 -86 55 -66 53 -16 C57 14 52 38 36 54 C22 67 10 71 0 71 C-10 71 -22 67 -36 54 C-52 38 -57 14 -53 -16Z',
};
const MOOD = {   // brow: inner dy, outer dy; lid = eye openness; mouth corner dy
  neutral: [0, 0, 1, 0], happy: [-4, -3, .92, 9], sad: [-10, 5, .8, -7], crying: [-12, 6, .7, -9], scared: [-14, -1, 1.22, -5], shocked: [-13, -13, 1.3, 0],
  angry: [9, -7, .82, -5], determined: [6, -3, .86, -1], sleeping: [2, 3, 0, 1] };

function hHair(look, H, F) {        // [behind the head, over the forehead]
  const D = shade(H, .35), S = lite(H, .28), k = look.hair, fem = look.gender === 'female', C = COLORS[look.outfit] || COLORS.blue;
  const longBack = hp('M-56 -44 C-64 -112 64 -112 57 -44 C66 0 62 62 74 122 C40 138 -40 138 -74 122 C-62 62 -66 0 -56 -44Z', H, 4) + hl('M-60 20 C-60 60 -62 92 -60 118 M60 20 C60 60 62 92 58 118', D, 3);
  const parted = hp('M-1 -78 C-22 -72 -42 -52 -47 -12 C-50 2 -56 8 -58 14 C-68 -50 -56 -108 0 -108 C56 -108 68 -50 58 14 C56 8 50 2 47 -12 C42 -52 24 -72 -1 -78Z', H, 4)
    + hl('M-10 -84 C-32 -76 -48 -54 -52 -26 M12 -84 C34 -76 48 -54 52 -26', D, 2.5) + hl('M-22 -96 C-40 -86 -50 -70 -54 -52', S, 4, 'opacity=".7"');
  const crop = hp('M-53 -10 C-66 -78 -38 -112 6 -110 C46 -109 63 -74 53 -10 C50 -26 48 -38 43 -48 C24 -44 -8 -48 -26 -64 C-34 -52 -46 -40 -48 -26Z', H, 4)
    + hl('M-20 -68 C-12 -84 6 -96 26 -98 M2 -54 C14 -66 30 -76 46 -78', D, 2.5) + hl('M-42 -76 C-34 -92 -18 -101 -2 -103', S, 5, 'opacity=".65"');
  switch (k) {
    case 'long': return [longBack, parted];
    case 'bun': return [`<g transform="translate(0 -112)">${hp('M-24 4 C-30 -26 30 -26 24 4 C22 22 -22 22 -24 4Z', H, 4)}${hl('M-14 -6 C-4 -14 8 -12 14 -4', D, 2.5)}</g>`, parted];
    case 'curly': { let c = ''; for (let i = 0; i < 13; i++) { const a = Math.PI * (1.06 + i * .073 * 1.02) - .12, r = 60; c += `<circle cx="${Math.cos(a) * r * .95}" cy="${-34 + Math.sin(a) * r * 1.12}" r="21" fill="${H}" stroke="${PEN}" stroke-width="4"/>`; }
      let c2 = ''; for (let i = 0; i < 6; i++) c2 += `<circle cx="${-38 + i * 15}" cy="${-72 - (i % 2) * 7}" r="16" fill="${H}"/>` + hl(`M${-46 + i * 15} ${-76} q8 -9 15 0`, D, 2.5); return [c, c2 + `<ellipse cx="0" cy="-90" rx="46" ry="20" fill="${H}"/>`]; }
    case 'messy': return ['', hp('M-53 -8 C-64 -40 -62 -70 -50 -88 L-56 -102 L-36 -100 L-28 -118 L-8 -108 L8 -122 L20 -106 L42 -108 L42 -92 C62 -72 60 -40 53 -8 L46 -40 L32 -46 L26 -62 L10 -46 L-4 -64 L-20 -48 L-32 -62 L-42 -40Z', H, 4) + hl('M-36 -86 C-26 -94 -10 -98 4 -98', S, 5, 'opacity=".6"')];
    case 'bald': return ['', hp('M-52 -34 C-60 -22 -58 0 -51 14 C-48 2 -47 -14 -47 -30Z M52 -34 C60 -22 58 0 51 14 C48 2 47 -14 47 -30Z', H, 3.5) + hl('M-22 -78 C-12 -84 2 -85 12 -83', '#fff', 6, 'opacity=".35"')];
    case 'cap': return ['', hp('M-53 -12 C-54 -24 -52 -36 -48 -46 L-42 -46 L-46 -14Z M53 -12 C54 -24 52 -36 48 -46 L42 -46 L46 -14Z', H, 3) + hp('M-55 -46 C-58 -122 58 -122 55 -46 C20 -58 -20 -58 -55 -46Z', C, 4) + hl('M0 -103 C2 -86 2 -70 0 -56 M-28 -96 C-32 -80 -32 -66 -31 -53 M28 -96 C32 -80 32 -66 31 -53', shade(C), 2.5) + hp('M-50 -50 C-20 -66 34 -66 60 -46 C70 -38 72 -30 62 -30 C30 -44 -14 -44 -50 -50Z', shade(C, .2), 4)];
    case 'beanie': return ['', hp('M-55 -44 C-60 -124 60 -124 55 -44Z', C, 4) + hl('M-30 -92 V-58 M-10 -102 V-58 M10 -102 V-58 M30 -92 V-58', shade(C), 3) + hp('M-58 -62 C-20 -72 20 -72 58 -62 L57 -38 C20 -50 -20 -50 -57 -38Z', shade(C, .15), 4) + `<circle cx="0" cy="-112" r="14" fill="${lite(C, .5)}" stroke="${PEN}" stroke-width="4"/>`];
    case 'helmet': return ['', hp('M-58 -44 C-62 -120 62 -120 58 -44Z', '#f2b51d', 4) + hp('M-12 -103 C-14 -84 -14 -64 -13 -46 L13 -46 C14 -64 14 -84 12 -103 C4 -106 -4 -106 -12 -103Z', '#ffd04a', 3.5) + hp('M-68 -44 C-30 -60 30 -60 68 -44 C66 -32 58 -32 50 -35 C20 -46 -20 -46 -50 -35 C-58 -32 -66 -32 -68 -44Z', '#e0a012', 4) + hl('M-44 -74 C-38 -88 -30 -94 -22 -98', '#fff', 5, 'opacity=".6"')];
    case 'skullcap': return ['', hp('M-53 -44 C-58 -112 58 -112 53 -44 C20 -56 -20 -56 -53 -44Z', '#f3efe4', 4) + [...Array(21)].map((_, i) => `<circle cx="${-36 + (i % 7) * 12}" cy="${-66 - Math.floor(i / 7) * 12 + Math.abs(i % 7 - 3) * 2.5}" r="1.8" fill="#b9ad92"/>`).join('') + hl('M-53 -52 C-20 -64 20 -64 53 -52', '#b9ad92', 2.5)];
    case 'turban': return ['', hp('M-60 -40 C-72 -98 -34 -128 2 -126 C44 -126 72 -96 60 -40 C38 -58 18 -66 0 -66 C-18 -66 -38 -58 -60 -40Z', C === COLORS.white ? '#e7a33a' : C, 4)
      + hl('M-58 -58 C-34 -90 10 -108 48 -104 M-46 -92 C-20 -108 20 -118 40 -112 M58 -58 C36 -86 4 -98 -26 -96 M50 -88 C34 -76 18 -70 0 -66', shade(C === COLORS.white ? '#e7a33a' : C, .3), 3) + hl('M-50 -80 C-40 -100 -20 -112 0 -114', '#fff', 4, 'opacity=".35"')];
    case 'veil': return [hp('M-62 -40 C-74 -124 74 -124 62 -40 C74 10 78 70 92 132 C40 150 -40 150 -92 132 C-78 70 -74 10 -62 -40Z', C, 4) + hl('M-66 20 C-68 60 -74 96 -80 126 M66 20 C68 60 74 96 80 126', shade(C), 3),
      hp('M-1 -76 C-20 -70 -36 -56 -42 -36 L-48 -30 C-46 -66 -24 -86 0 -86 C24 -86 46 -66 48 -30 L42 -36 C36 -56 20 -70 -1 -76Z', H, 2) + hp('M0 -90 C-32 -90 -50 -66 -52 -24 C-53 10 -56 40 -66 78 L-80 82 C-68 20 -74 -40 -62 -76 C-46 -124 46 -124 62 -76 C74 -40 68 20 80 82 L66 78 C56 40 53 10 52 -24 C50 -66 32 -90 0 -90Z', C, 4) + hl('M-58 -40 C-54 -80 -30 -102 0 -102 C30 -102 54 -80 58 -40', lite(C, .35), 3)];
    case 'crown': return [fem ? longBack : '', (fem ? parted : crop) + hp('M-48 -78 L-54 -128 L-28 -102 L0 -138 L28 -102 L54 -128 L48 -78 C20 -88 -20 -88 -48 -78Z', '#f5c33b', 4) + '<circle cx="0" cy="-102" r="7" fill="#d62839"/><circle cx="-28" cy="-94" r="4.5" fill="#3a86ff"/><circle cx="28" cy="-94" r="4.5" fill="#3a86ff"/>'];
    case 'wizhat': return ['', `<g transform="scale(2.05) translate(-6 98)">${wizardHat(look)}</g>`];
    default: return fem ? [longBack, parted] : ['', crop];
  }
}

function hBeard(look, H, F) {
  const st = look.beard_style || (look.age === 'old' ? 'full' : look.age === 'young' ? 'stubble' : 'short'), D = shade(H, look.age === 'old' ? .22 : .4);
  if (st === 'stubble') return `<path d="M-50 2 C-49 34 -36 78 0 79 C36 78 49 34 50 2 C46 16 38 24 28 26 Q${F} 20 -24 26 C-38 24 -46 16 -50 2Z" fill="${H}" opacity=".3"/>`;
  if (st === 'goatee') return hp(`M${F - 17} 32 C${F - 24} 58 -14 84 ${F / 2} 90 C16 84 ${F + 24} 58 ${F + 17} 32 C${F + 12} 28 ${F - 12} 28 ${F - 17} 32Z`, H, 3);
  const L_ = st === 'long' ? 62 : st === 'full' ? 22 : 7;
  let s = hp(`M-53 -14 C-58 26 -52 ${64 + L_ * .5} -26 ${80 + L_ * .8} Q0 ${92 + L_ * 1.1} 26 ${80 + L_ * .8} C52 ${64 + L_ * .5} 58 26 53 -14 C50 6 42 20 30 25 Q${F} 34 -26 25 C-41 20 -49 6 -53 -14Z`, H, 3.5);
  s += hl(`M-40 34 C-38 56 -32 ${70 + L_ * .4} -22 ${78 + L_ * .6} M40 34 C38 56 32 ${70 + L_ * .4} 22 ${78 + L_ * .6} M-18 62 C-16 72 -12 ${80 + L_ * .4} -8 ${84 + L_ * .8} M20 62 C18 72 14 ${80 + L_ * .4} 10 ${84 + L_ * .8} M-48 14 C-48 26 -46 38 -43 48 M48 14 C48 26 46 38 43 48 M1 66 L1 ${80 + L_ * .8}`, D, 2.5, 'opacity=".75"');
  return s;
}

const hHairColor = look => look.hair_color || (look.age === 'old' ? '#dcd8cf' : look.gender === 'female' ? '#2a1a14' : '#1f1917');
function hHead(look, ex, eyesOpen, talking, t, u, o) {
  const old = look.age === 'old', kid = look.age === 'child', fem = look.gender === 'female', T = o.turn ?? 1, F = 12 * T;    // the whole face looks to the same side as the chest
  const H = hHairColor(look), [skin, sd, sl] = SK[look.skin] || SK.medium;
  const m = MOOD[ex] || MOOD.neutral, shp = FACE[kid ? 'child' : fem ? 'female' : 'male'], fr = hHair(look, H, F)[1];
  const sd_ = o.seed || 0, gaze = T * (2 + 1.6 * Math.tanh(3 * Math.sin(t * .7 + sd_))), open = Math.max(0, m[2] * (ex === 'sleeping' ? 0 : eyesOpen));
  const eyeY = kid ? 2 : -5, ew = fem || kid ? 14.5 : 13.5, eh = (fem || kid ? 14 : 12.2) * open, gap = kid ? 23 : 21.5, gN = gap * (1 + .06 * T), gF = gap * (1 - .16 * T);
  // ears
  const ear = s => `<g transform="translate(${s * (kid ? 54 : 51)} ${eyeY + 6}) scale(${s} 1)">${hp('M-3 -16 C8 -24 17 -14 14 0 C12 12 6 20 -3 18Z', s > 0 ? skin : sd, 3.5)}${hl('M1 -9 C8 -12 10 -3 6 2 C4 6 4 8 2 10', sl, 2.5)}</g>`;
  const covered = ['long', 'veil'].includes(look.hair) || (fem && !['bun', 'cap', 'turban', 'bald', 'short', 'helmet'].includes(look.hair));
  const nearEar = covered ? '' : `<g transform="translate(${11 * T} 0)">${ear(-1)}</g>`;
  let s = (covered || T > .75 ? '' : `<g transform="translate(${-9 * T} 0)">${ear(1)}</g>`) + (T > .5 ? '' : nearEar) + hp(shp, skin, 4);
  // light and shadow on the face, clipped to its shape
  s += `<clipPath id="fc${u}"><path d="${shp}"/></clipPath><g clip-path="url(#fc${u})">
    <path d="M-70 -100 L-22 -100 C-40 -40 -40 30 -8 90 L-70 90Z" fill="${sd}" opacity=".5"/>
    <path d="M-60 -60 C-30 -38 30 -40 60 -58 L60 -100 L-60 -100Z" fill="${sl}" opacity=".32"/>
    <path d="M-40 60 C-20 74 20 74 44 56 L44 90 L-40 90Z" fill="${sd}" opacity=".55"/>
    <ellipse cx="${F + 34}" cy="20" rx="13" ry="9" fill="#e0513f" opacity="${fem || kid ? .26 : .15}"/><ellipse cx="${F - 32}" cy="20" rx="13" ry="9" fill="#e0513f" opacity="${fem || kid ? .22 : .12}"/>
    <ellipse cx="26" cy="-46" rx="15" ry="9" fill="#fff" opacity=".12"/></g>`;
  if (look.beard && look.hair !== 'wizhat') s += hBeard(look, H, F);
  if (T > .5) s += nearEar;
  // age lines
  if (old) s += hl(`M-26 -50 C-12 -55 14 -55 30 -50 M-20 -41 C-8 -45 14 -45 26 -41`, sl, 2.5, 'opacity=".75"') + hl(`M${F - gap - 14} 8 C${F - gap - 6} 14 ${F - gap + 6} 14 ${F - gap + 11} 10 M${F + gap + 14} 8 C${F + gap + 6} 14 ${F + gap - 6} 14 ${F + gap - 11} 10`, sl, 2.3)
    + hl('M-45 -10 L-38 -6 M-45 -2 L-38 -2 M47 -10 L41 -6 M47 -2 L41 -2', sl, 2.2) + (look.beard ? '' : hl(`M${F - 18} 22 C${F - 26} 30 ${F - 27} 38 ${F - 24} 46 M${F + 18} 22 C${F + 26} 30 ${F + 27} 38 ${F + 24} 46`, sl, 2.6));
  else if (!kid) s += hl(`M${F - gap - 8} 9 C${F - gap} 13 ${F - gap + 6} 12 ${F - gap + 10} 9 M${F + gap + 8} 9 C${F + gap} 13 ${F + gap - 6} 12 ${F + gap - 10} 9`, sd, 2, 'opacity=".9"');
  // eyes: white, iris, pupil, catch-light, lids, lashes
  const eye = (cx, i) => { const ew = (fem || kid ? 14.5 : 13.5) * (i > 0 ? 1 - .14 * T : 1);
    if (open < .18) return hl(`M${cx - ew} ${eyeY} Q${cx} ${eyeY + 9} ${cx + ew} ${eyeY}`, PEN, 4) + (fem ? hl(`M${cx + i * ew} ${eyeY} l${i * 5} 3`, PEN, 3) : '');
    const top = `M${cx - ew} ${eyeY + 2} C${cx - ew * .6} ${eyeY - eh * 1.25} ${cx + ew * .6} ${eyeY - eh * 1.25} ${cx + ew} ${eyeY + 1}`, r = Math.min(ex === 'shocked' || ex === 'scared' ? 6.6 : 8.4, eh + 1), low = ex === 'happy' ? .55 : 1;
    return `<clipPath id="e${i > 0 ? 'r' : 'l'}${u}"><path d="${top} C${cx + ew * .6} ${eyeY + eh * low} ${cx - ew * .6} ${eyeY + eh * low} ${cx - ew} ${eyeY + 2}Z"/></clipPath>
      <g clip-path="url(#e${i > 0 ? 'r' : 'l'}${u})"><rect x="${cx - 20}" y="${eyeY - 22}" width="40" height="44" fill="#fbf6ec"/><rect x="${cx - 20}" y="${eyeY - 24}" width="40" height="${22 - eh * .45}" fill="#8d7a78" opacity=".45"/>
      <circle cx="${cx + 1.5 + gaze}" cy="${eyeY}" r="${r}" fill="${look.eyes || '#4a2a16'}"/><circle cx="${cx + 1.5 + gaze}" cy="${eyeY}" r="${r * .55}" fill="#0f0a08"/><circle cx="${cx + 4 + gaze}" cy="${eyeY - 3}" r="2.4" fill="#fff"/></g>`
      + hl(`M${cx - ew * .8} ${eyeY + eh * .55 * low} C${cx - 4} ${eyeY + eh * .9 * low} ${cx + 4} ${eyeY + eh * .9 * low} ${cx + ew * .8} ${eyeY + eh * .5 * low}`, sl, 2) + hl(top, PEN, fem ? 5 : 4)
      + hl(`M${cx - ew * .75} ${eyeY - eh - 3} C${cx - 4} ${eyeY - eh - 8} ${cx + 5} ${eyeY - eh - 8} ${cx + ew * .8} ${eyeY - eh - 2}`, sl, 2, 'opacity=".8"') + (fem ? hl(`M${cx + i * ew} ${eyeY + 1} l${i * 6} -5 M${cx + i * (ew - 4)} ${eyeY - 5} l${i * 5} -6`, PEN, 3) : '');
  };
  s += eye(F - gN, -1) + eye(F + gF, 1);
  // brows: tapered shapes
  const by = eyeY - (kid ? 26 : 23), bw = fem ? 5 : kid ? 5 : old ? 9 : 8;
  const brow = i => { const x1 = F + i * 7, x2 = F + i * (i > 0 ? 38 - 6 * T : 38 + T), y1 = by + m[0], y2 = by + 2 + m[1], ym = Math.min(y1, y2) - 4 + (ex === 'angry' ? 5 : 0);
    return `<path d="M${x1} ${y1 - bw / 2} Q${(x1 + x2) / 2} ${ym - bw / 2} ${x2} ${y2} Q${(x1 + x2) / 2} ${ym + bw * .7} ${x1} ${y1 + bw / 2}Z" fill="${old ? shade(H, .12) : H}" stroke="${old ? sl : H}" stroke-width="1.5" stroke-linejoin="round"/>`; };
  s += brow(-1) + brow(1);
  if (['angry', 'determined'].includes(ex)) s += hl(`M${F - 3} ${by + 2} l-2 11 M${F + 4} ${by + 2} l2 11`, sl, 2.4);
  // nose: bridge, tip, nostrils, small shadow
  s += kid ? hl(`M${F + 1} 16 C${F + 6} 22 ${F + 10} 21 ${F + 10} 17`, sl, 3) : `<path d="M${F - 2} -4 C${F - 8} 10 ${F - 13} 18 ${F - 9} 23 C${F - 3} 27 ${F + 2} 26 ${F + 4} 25 L${F + 3} -4Z" fill="${sd}" opacity=".6"/>`
    + hl(`M${F - 4} -6 C${F - 6} 6 ${F - 13} 14 ${F - 11} 21 C${F - 9} 25 ${F - 5} 23 ${F - 3} 24 C${F} 28 ${F + 6} 28 ${F + 8} 24 C${F + 13} 25 ${F + 15} 19 ${F + 11} 16`, sl, fem ? 2.4 : 3);
  // mouth
  const my = kid ? 40 : 45, hw = fem || kid ? 14 : 17, c = m[3], lip = fem ? '#b8433f' : shade(sl, .05);
  if (look.beard && look.hair !== 'wizhat') s += `<path d="M${F - hw - 1} ${my - c * .4} Q${F} ${my - 6} ${F + hw + 1} ${my - c * .4} Q${F} ${my + 14} ${F - hw - 1} ${my - c * .4}Z" fill="${mix(skin, '#a8433a', .45)}"/>`;
  let mo = talking ? Math.abs(Math.sin(t * 9.1) * .65 + Math.sin(t * 14.7 + 1) * .35) : 0;
  if (talking || ex === 'shocked' || (ex === 'scared' && !talking) || (ex === 'happy' && !talking && !look.beard)) {
    const wide = talking ? hw * (1 - .25 * Math.sin(t * 6.3) ** 2) : ex === 'shocked' ? 11 : hw, d = talking ? 2.5 + mo * 15 : ex === 'shocked' ? 19 : ex === 'happy' ? 11 : 8, cy = my - (ex === 'happy' ? 5 : 0);
    const mp = `M${F - wide} ${cy - c * .3} Q${F} ${cy - 3 - (ex === 'happy' ? -4 : 3)} ${F + wide} ${cy - c * .3} C${F + wide * .8} ${cy + d} ${F - wide * .8} ${cy + d} ${F - wide} ${cy - c * .3}Z`;
    s += `<clipPath id="mc${u}"><path d="${mp}"/></clipPath><path d="${mp}" fill="#5a1717"/><g clip-path="url(#mc${u})"><rect x="${F - 20}" y="${cy - 12}" width="40" height="${ex === 'shocked' && !talking ? 12 : 14.5}" fill="#fffaf0"/><ellipse cx="${F}" cy="${cy + d + 2}" rx="${wide * .7}" ry="${d * .42}" fill="#d4645c"/></g><path d="${mp}" fill="none" stroke="${fem ? lip : PEN}" stroke-width="${fem ? 4 : 3.2}" stroke-linejoin="round"/>`;
  } else s += (fem ? `<path d="M${F - hw} ${my - c * .5} Q${F - 5} ${my - 7} ${F} ${my - 4} Q${F + 5} ${my - 7} ${F + hw} ${my - c * .5} Q${F} ${my + 10 + c * .4} ${F - hw} ${my - c * .5}Z" fill="${lip}" opacity=".85"/>` : '')
    + hl(`M${F - hw} ${my - c * .55} Q${F} ${my + c * .8} ${F + hw} ${my - c * .55}`, PEN, 3.4) + (fem ? '' : hl(`M${F - 8} ${my + 10 + Math.max(0, c * .4)} Q${F} ${my + 13 + Math.max(0, c * .4)} ${F + 8} ${my + 10 + Math.max(0, c * .4)}`, sl, 2.4))
    + (c > 4 ? hl(`M${F - hw - 5} ${my - c - 4} q-4 5 0 10 M${F + hw + 5} ${my - c - 4} q4 5 0 10`, sl, 2.2) : '');
  const stS = look.beard && ['stubble'].includes(look.beard_style || (look.age === 'young' ? 'stubble' : ''));
  if (look.mustache || (look.beard && !stS && look.hair !== 'wizhat')) { const D = shade(H, .3), yy = my - 13;
    s += hp(`M${F} ${yy - 3} C${F - 10} ${yy - 8} ${F - 22} ${yy - 1} ${F - 29} ${yy + 12} C${F - 18} ${yy + 9} ${F - 7} ${yy + 9} ${F} ${yy + 5} C${F + 7} ${yy + 9} ${F + 18} ${yy + 9} ${F + 29} ${yy + 12} C${F + 22} ${yy - 1} ${F + 10} ${yy - 8} ${F} ${yy - 3}Z`, H, 2.8) + hl(`M${F - 6} ${yy + 1} C${F - 12} ${yy} ${F - 18} ${yy + 4} ${F - 22} ${yy + 8} M${F + 6} ${yy + 1} C${F + 12} ${yy} ${F + 18} ${yy + 4} ${F + 22} ${yy + 8}`, D, 1.8, 'opacity=".7"'); }
  if (look.beard && look.hair === 'wizhat') s += `<g transform="scale(2.05) translate(-6 98)">${wizardBeard(look)}</g>`;
  s += `<g transform="translate(${3 * T} 0)">${fr}</g>`;
  if (look.glasses) s += `<g fill="#cfe6f2" fill-opacity=".22" stroke="${PEN}" stroke-width="4"><rect x="${F - gap - 18}" y="${eyeY - 16}" width="36" height="31" rx="12"/><rect x="${F + gap - 18}" y="${eyeY - 16}" width="36" height="31" rx="12"/></g>` + hl(`M${F - 3} ${eyeY - 3} q3 -4 7 0 M${F - gap - 18} ${eyeY - 4} L-50 ${eyeY - 6} M${F + gap + 18} ${eyeY - 4} L50 ${eyeY - 6}`, PEN, 4) + hl(`M${F - gap - 9} ${eyeY + 4} l9 -12 M${F + gap - 9} ${eyeY + 4} l9 -12`, '#fff', 3, 'opacity=".6"');
  if (fem && !covered) s += `<circle cx="${-53 + 11 * T}" cy="${eyeY + 28}" r="4.5" fill="#f5c33b" stroke="${PEN}" stroke-width="2"/><circle cx="${53 - 9 * T}" cy="${eyeY + 28}" opacity="${T > .75 ? 0 : 1}" r="4.5" fill="#f5c33b" stroke="${PEN}" stroke-width="2"/>`;
  // tears run down the cheeks, sweat on the brow
  if (['sad', 'crying'].includes(ex) || o.cry) for (const [i, cx] of [[0, F - gap - 3], [1, F + gap + 3]]) { if (!o.cry && i) continue; const q = (t * .55 + i * .45) % 1, y0 = eyeY + eh + 2;
    s += (o.cry ? hl(`M${cx} ${y0} C${cx + (i ? 3 : -3)} ${y0 + 16} ${cx} ${y0 + 26} ${cx + (i ? 2 : -2)} ${y0 + 38}`, '#a9dcf7', 5, 'opacity=".75"') : '') + `<path d="M${cx} ${y0 + q * 44} q-6 10 0 14 q6 -4 0 -14Z" fill="#8fd0f5" stroke="#4b93bd" stroke-width="1.5" opacity="${1 - q * .5}"/>`; }
  if (ex === 'scared') for (const [x, y, d] of [[-36, -44, 0], [40, -40, .5]]) { const q = (t * .7 + d) % 1; s += `<path d="M${x} ${y + q * 26} q-6 10 0 14 q6 -4 0 -14Z" fill="#a9dcf7" stroke="#4b93bd" stroke-width="1.5" opacity="${1 - q}"/>`; }
  if (ex === 'sleeping') s += `<text x="66" y="${-70 - (t * 26) % 44}" font-size="40" fill="#fff" opacity=".8">z</text>`;
  return s;
}

// ------------------------------------------------------------ limbs: tapered, one clean outline, shadow side
function hLimb(x, y, a1, l1, a2, l2, w, c1, c2, end) {
  const tp = (a, b, l) => `M${-a} 0 L${-b} ${l} A${b} ${b} 0 0 0 ${b} ${l} L${a} 0 A${a} ${a} 0 0 0 ${-a} 0Z`, [wa, wb, wc] = w;
  const A = tp(wa, wb, l1), B = tp(wb, wc, l2), ink = `fill="${PEN}" stroke="${PEN}" stroke-width="5" stroke-linejoin="round"`;
  const side = (a, b, l) => `<path d="M${-a} 0 L${-b} ${l} L${-b * .3} ${l} L${-a * .3} 0Z" fill="#1c1030" opacity=".2"/>`;
  return `<g transform="translate(${x} ${y}) rotate(${a1})"><path d="${A}" ${ink}/><g transform="translate(0 ${l1}) rotate(${a2})"><path d="${B}" ${ink}/>${end(l2)}<path d="${B}" fill="${c2}"/>${side(wb, wc, l2)}</g>
    <path d="${A}" fill="${c1}"/>${side(wa, wb, l1)}${Math.abs(a2) > 14 && c1 === c2 ? hl(`M${-wb * .7} ${l1 - 3} Q0 ${l1 + 2} ${wb * .5} ${l1 - 5}`, shade(c1, .4), 2) : ''}</g>`;
}
function hHand(skin, sl, kind) {          // palm, thumb, four fingers
  const fing = kind === 'point' ? `M-5 6 C-8 14 -6 20 0 20 C6 20 7 14 6 8 M3 14 L4 32 C5 37 11 36 11 31 L8 8` : kind === 'fist' ? '' : null;
  return l => `<g transform="translate(0 ${l + 3})">` + (kind === 'point'
    ? hp('M-8 -4 C-11 8 -9 17 -1 18 L3 18 L4 33 C5 38 11 37 11 32 L9 8 L8 -4Z', skin, 2.6) + hl('M-5 8 h6 M-5 13 h6', sl, 1.8)
    : kind === 'fist' ? hp('M-9 -4 C-13 6 -11 17 0 18 C11 18 13 7 9 -4Z', skin, 2.6) + hl('M-6 9 v7 M-1 10 v7 M4 9 v7 M-9 5 C-3 2 4 3 8 6', sl, 1.8)
    : hp('M-7 -4 C-10 4 -9 12 -7 20 C-6 25 -2 25 -1 22 C0 26 4 26 5 21 C8 22 9 18 9 14 L12 12 C16 7 14 2 10 1 L7 -4Z', skin, 2.6) + hl('M-3 12 L-2 21 M2 12 L3 21 M9 6 L8 13', sl, 1.8)) + '</g>';
}

// ------------------------------------------------------------ clothes
const TORSO = {
  m: 'M-9 -109 C-20 -104 -35 -102 -40 -89 C-42 -62 -36 -36 -32 -16 C-31 -8 -32 0 -32 8 Q0 15 30 8 C31 0 31 -10 33 -20 C37 -38 39 -60 35 -84 C31 -99 21 -104 14 -109Z',
  f: 'M-8 -108 C-19 -104 -31 -101 -35 -87 C-37 -66 -29 -46 -27 -34 C-29 -18 -36 -6 -36 8 Q0 16 34 8 C33 -6 28 -18 26 -32 C29 -42 40 -56 37 -72 C34 -92 24 -103 13 -108Z' };
function hClothes(kind, c, fem, skin, sd, u, V = 1) {
  const d = shade(c), l = lite(c, .25), T = TORSO[fem ? 'f' : 'm'];
  const neck = (y = -88) => `<path d="M-13 -109 Q0 ${y - 8} 13 -109 L8 -112 L-8 -112Z" fill="${sd}"/>` + hl(`M-14 -109 Q0 ${y - 8} 14 -109`, PEN, 3);
  let s = hp(T, c, 3.6) + `<clipPath id="tc${u}"><path d="${T}"/></clipPath><g clip-path="url(#tc${u})"><path d="M-50 -110 L-22 -110 C-30 -60 -21 -20 -16 20 L-50 20Z" fill="#1c1030" opacity=".16"/><path d="M-20 -112 Q3 -84 26 -112Z" fill="#1c1030" opacity=".18"/></g>`;
  const s0 = s; s = `<g transform="translate(${7 * V} 0) scale(${1 - .13 * V} 1)"><g clip-path="url(#tc${u})">`;   // details of the front, turned with the chest
  const folds = hl('M-31 -72 C-24 -66 -20 -62 -14 -60 M31 -72 C25 -66 22 -62 17 -60 M-24 -14 C-16 -10 -10 -10 -4 -12 M26 -26 C18 -20 12 -18 6 -18', d, 2.2, 'opacity=".8"');
  if (kind === 'suit') s += `<path d="M-14 -112 L0 -40 L14 -112Z" fill="#f4f0e6"/><path d="M-4 -98 L4 -98 L6 -60 L0 -48 L-6 -60Z" fill="#a4252f" stroke="${PEN}" stroke-width="2"/></g>` + hp('M-14 -109 L-24 -92 L-17 -86 L-20 -80 L0 -38 L-8 -84Z', l, 2.6) + hp('M14 -109 L24 -92 L17 -86 L20 -80 L0 -38 L8 -84Z', l, 2.6) + hl('M0 -38 L0 11', PEN, 2.6) + `<circle cx="6" cy="-26" r="2.4" fill="${PEN}"/><circle cx="6" cy="-10" r="2.4" fill="${PEN}"/>` + hl('M18 -66 h13', PEN, 2.4) + folds;
  else if (kind === 'vest') s += `<path d="M-60 -36 H60 V-24 H-60Z" fill="#f3f0dc"/><path d="M-28 -112 h11 V20 h-11Z M17 -112 h11 V20 h-11Z" fill="#f3f0dc"/></g>` + neck(-90) + hl('M0 -88 V12', PEN, 2.6) + folds;
  else if (kind === 'hoodie') s += `</g>` + hp('M-24 -103 C-22 -84 22 -84 24 -103 C18 -96 10 -92 0 -92 C-10 -92 -18 -96 -24 -103Z', d, 3) + hl('M-7 -89 l-2 20 M7 -89 l2 18', '#f4f0e6', 2.6) + hl('M-22 4 L-15 -22 H15 L22 4', d, 2.8) + folds;
  else if (kind === 'kurta') s += `</g>` + neck(-86) + hl('M-4 -92 V-46 H5 V-92', d, 2.4) + `<circle cx=".5" cy="-82" r="2" fill="${l}"/><circle cx=".5" cy="-70" r="2" fill="${l}"/><circle cx=".5" cy="-58" r="2" fill="${l}"/>` + folds;
  else if (kind === 'waistcoat') s += `<path d="M-16 -112 L0 -52 L16 -112Z" fill="#f1e9d6"/><path d="M-60 -112 h22 V20 h-22Z M38 -112 h22 V20 h-22Z" fill="#f1e9d6"/></g>` + hl('M-16 -108 L0 -52 L16 -108 M0 -52 V11', PEN, 2.8) + [-42, -28, -14].map(y => `<circle cx="5" cy="${y}" r="2.4" fill="#f5c33b" stroke="${PEN}" stroke-width="1"/>`).join('') + folds;
  else if (kind === 'saree') s += `<path d="M-50 -20 L22 -116 L50 -116 L50 -80 L-10 20 L-50 20Z" fill="${shade(c, .14)}"/><path d="M-50 -20 L22 -116 L27 -116 L-50 -10Z" fill="#f5c33b"/></g>` + neck(-82) + hl('M-22 -30 L24 -88 M-20 -14 L30 -76', d, 2) + folds;
  else if (kind === 'tshirt') s += '</g>' + neck(-88) + hl('M-17 -108 Q0 -90 17 -108', d, 2.4) + folds;
  else if (kind === 'sweater') s += `<path d="M-60 -2 H60 V20 H-60Z" fill="${d}"/><path d="M-60 -64 H60 M-60 -52 H60" stroke="${l}" stroke-width="4" stroke-dasharray="7 6"/></g>` + hp('M-15 -112 C-14 -100 14 -100 15 -112 L13 -118 L-13 -118Z', d, 2.8) + folds;
  else if (kind === 'dress') s += `</g>` + neck(-84) + hl('M-26 -34 Q0 -27 26 -34', PEN, 2.6) + hl('M-20 -104 C-16 -84 16 -84 20 -104', l, 2.6) + folds;
  else s += `</g><path d="M-9 -110 L0 -94 L9 -110Z" fill="${sd}"/>` + hp('M-12 -112 L-22 -100 L-9 -90 L0 -98Z', l, 2.6) + hp('M12 -112 L22 -100 L9 -90 L0 -98Z', l, 2.6) + hl('M0 -97 V12', d, 2.4) + [-78, -58, -38, -18].map(y => `<circle cx="4" cy="${y}" r="2" fill="${l}" stroke="${PEN}" stroke-width=".8"/>`).join('') + hl('M14 -76 h14 v13 q-7 5 -14 0Z', d, 2.2) + folds;   // shirt
  return s0 + s + '</g>';
}

// ------------------------------------------------------------ camera for detailed people: faces fill the frame, bodies stay readable
const smin = (a, b, r = 16) => Math.min(a, b) - r * Math.log(1 + Math.exp(-Math.abs(a - b) / r));      // a limit without a sudden stop
const glide = p => .45 * p + .55 * (.5 - .5 * Math.cos(Math.PI * p));       // never stands still at the start or the end of a shot
function humanCam(cam, f, avgX, k, p, sgn) {
  const fy = GROUND - faceY(f), tn = f.flip * (f.turn ?? 1), x = f.x + 8 * tn, chest = fy + 70, body = GROUND - 150, q = easeOut(seg(p, .02, .24)), arc = Math.sin(Math.PI * p);
  switch (cam) {
    case 'close': return [x + lerp(-34, 10, k) * sgn, fy + lerp(62, 26, k) - 8 * arc, lerp(3.9, 6.3, k)];
    case 'medium': return [x + lerp(-75, 20, k) * sgn, lerp(chest + 45, chest - 10, k), lerp(2.1, 3.7, k)];
    case 'wide': return [avgX + lerp(-90, 40, k) * sgn, lerp(body - 130, body - 25, k), lerp(1.45, 2.4, k)];
    case 'zoom_in': return [lerp(avgX - 70 * sgn, x, k), lerp(body - 60, fy + 26, k), 1.6 * Math.pow(5.4 / 1.6, k)];
    case 'zoom_out': return [lerp(x, avgX + 50 * sgn, k), lerp(fy + 20, body - 80, k), 5.4 * Math.pow(1.55 / 5.4, k)];
    case 'crash_zoom': return [lerp(avgX - 60, x, q) + lerp(-12, 12, p) * sgn, lerp(body, fy + 26, q), 1.5 * Math.pow(4.6 / 1.5, q) + 1.1 * p];
    case 'follow': return [x + lerp(80, 10, k) * tn, lerp(chest + 60, chest, k), lerp(1.8, 3.1, k)];
    case 'pan': return [lerp(f.x - 300, f.x + 70, k), chest + 20, lerp(2, 2.7, k)];
    case 'dolly': return [lerp(f.x - 210 * sgn, f.x + 60 * sgn, k), chest, lerp(2.1, 3.5, k)];
    case 'orbit': return [x + lerp(-150, 110, k) * sgn, chest - 30 * arc, 2.3 + 1.5 * k];
    case 'crane_up': return [avgX, lerp(chest, GROUND - 480, k), lerp(3.1, 1.3, k)];
    case 'crane_down': return [x + lerp(60, 0, k) * sgn, lerp(GROUND - 420, chest - 10, k), 1.35 * Math.pow(3.6 / 1.35, k)];
    default: return [x + lerp(-60, 15, k) * sgn, chest, lerp(2.2, 3.4, k)];
  }
}
// paper texture + soft moving film grain: one small tile made once, laid over the picture
function paperLayer(t) {
  let d = document.getElementById('paper');
  if (!d) {
    const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'), im = x.createImageData(512, 512);
    for (let i = 0; i < 512 * 512; i++) { const v = 128 + (rnd(i * 1.7) - .5) * 105 + (rnd(Math.floor(i / 512 / 3) * 977 + Math.floor(i % 512 / 3)) - .5) * 44; im.data.set([v, v, v, 255], i * 4); }
    x.putImageData(im, 0, 0); d = document.createElement('div'); d.id = 'paper';
    d.style.cssText = `position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none;mix-blend-mode:overlay;opacity:.15;background:url(${c.toDataURL()})`;
    document.body.appendChild(d);
  }
}
const classicPerson = person;
person = function (x, ground, P, look, o) {
  if (!HUMAN() || o.robot) return classicPerson(x, ground, P, look, o);
  const u = ++HUID % 100000, seed = o.seed || 0, T = o.turn ?? 1, fem = look.gender === 'female', old = look.age === 'old', kid = look.age === 'child', sc = HSC(look.age) * HW;
  const col = COLORS[look.outfit] || COLORS.blue, pants = COLORS[look.pants] || COLORS.navy, [skin, sd, sl] = SK[look.skin] || SK.medium;
  const wear = o.gear && !CARRY.includes(o.gear), cl = wear ? 'tshirt' : o.cold ? 'sweater' : look.clothes || (fem ? (look.hair === 'veil' ? 'dress' : 'tshirt') : old ? 'kurta' : kid ? 'tshirt' : 'shirt');
  const long = ['kurta', 'dress', 'saree'].includes(cl), hemL = cl === 'kurta' ? 48 : 96, sleeve = cl === 'waistcoat' ? '#f1e9d6' : cl === 'vest' ? '#5c6370' : col, short = cl === 'tshirt' && !wear;
  const lying = Math.abs(P.body) > 45, hands = o.action === 'point' ? 'point' : ['shock', 'talk', 'hug'].includes(o.action) ? 'open' : ['run', 'phone_call', 'angry'].includes(o.action) || o.ex === 'angry' ? 'fist' : 'open';
  const w = fem ? [11, 9.5, 7] : [13, 11.5, 8.5], lw = fem ? [15, 12, 8.5] : [17, 14, 10.5];
  const wrist = c => l => `<path d="M-6 ${l - 8} L6 ${l - 8} L6 ${l + 3} L-6 ${l + 3}Z" fill="${c}"/>`;
  const phone = l => `<g transform="translate(-2 ${l + 12}) rotate(6)">${hp('M-13 -22 h22 q4 0 4 4 v40 q0 4 -4 4 h-22 q-4 0 -4 -4 v-40 q0 -4 4 -4Z', '#262b36', 3)}<rect x="-13" y="-17" width="22" height="36" rx="2" fill="#6fa6c9" opacity=".55"/></g>`;
  const tool = l => o.action === 'hammer' || o.gear === 'hammer' ? `<g transform="translate(0 ${l + 8}) rotate(${o.action === 'hammer' ? 84 : 186}) scale(${o.action === 'hammer' ? 1.1 : .85})">${hammerShape}</g>` : '';      // hammer in the fist
  const chisel = l => o.action === 'hammer' ? hp(`M-5 ${l - 24} H5 V${l + 44} L0 ${l + 56} L-5 ${l + 44}Z`, '#aeb7c2', 3) : '';
  const handA = l => (o.action === 'phone_call' ? phone(l) : '') + tool(l) + hHand(skin, sl, tool(l) ? 'fist' : hands)(l), oldEnd = f => l => `<g transform="scale(${HR})">${f(l / HR)}</g>`;
  // three-quarter view: the NEAR arm hangs in front of the chest edge on the back side, the FAR arm comes out from behind the chest on the side the person looks to
  const farActs = ['talk', 'point', 'shock', 'cast_spell', 'scared', 'angry'].includes(o.action) || o.wand || lying, dk = .2 * T;
  const [uN, fN, uF, fF] = farActs ? [P.uB, P.fB, P.uA, P.fA] : [P.uA, P.fA, P.uB, P.fB], sxN = -31 + 2 * T, sxF = 30 - 5 * T;
  const reach = (x, y, l1, l2, bend) => { const dx = x - sxN, dy = y + 91, d = clamp(Math.hypot(dx, dy), Math.abs(l1 - l2) + 1, l1 + l2 - .5), th = Math.atan2(-dx, dy), a1 = th + bend * Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)),
    ex_ = -Math.sin(a1) * l1, ey = Math.cos(a1) * l1, a2 = Math.atan2(-(Math.sin(-th) * d - ex_), Math.cos(th) * d - ey) - a1; return [a1 * 180 / Math.PI, l1, a2 * 180 / Math.PI, l2]; };
  const near_ = P.hand ? reach(P.hand[0], P.hand[1], P.hand[2] || 48, P.hand[3] || 44, P.hand[4] || 1) : [uN + (farActs ? 9 : 7), 48, fN, 44];
  const nearHand = farActs ? l => hHand(skin, sl, 'open')(l) : handA, farHand = l => chisel(l) + hHand(sd, sl, o.action === 'hammer' ? 'fist' : farActs ? hands : 'open')(l);
  const armB = hLimb(sxF, -91, uF - 9, 48, fF, 44, w, shade(sleeve, dk), short ? mix(skin, sd, T) : shade(sleeve, dk), o.wand ? oldEnd(wandEnd(l => hHand(skin, sl, 'fist')(l))) : farHand);
  const armA = hLimb(sxN, -91, near_[0], near_[1], near_[2], near_[3], w, sleeve, short ? skin : sleeve, nearHand);
  const joint = cl === 'waistcoat' || cl === 'vest' ? '' : `<g transform="scale(-1 1)"><path d="M14 -99 L31 -101 L33 -82 L22 -76Z" fill="${col}"/>${hl('M22 -76 C26 -70 27 -64 27 -58', shade(col, .45), 2.2)}</g>`;   // sleeve grows out of the shoulder
  const shoe = l => `<g transform="translate(0 ${l + 1}) scale(${.62 + .38 * T} 1)">${hp('M-11 -8 L10 -8 C14 -2 28 0 31 8 C32 13 30 14 27 14 L-11 14 C-14 8 -13 -2 -11 -8Z', '#3a2a22', 3)}${hl('M-11 9 L30 9', '#8a7565', 2.6)}${hl('M10 -2 l5 -3 M14 1 l5 -3', '#d8c9b4', 2)}</g>`;
  const bare = fem && (cl === 'dress' || cl === 'saree'), pc = bare ? shade(col, .3) : pants;
  const leg = (sx_, th, sh, c) => hLimb(sx_, 0, th, 61, sh, 54, lw, c, c, shoe);
  const legB = leg(13 - 2 * T, P.tB, P.sB, shade(pc, .22 * T)), legA = leg(-13 + T, P.tA, P.sA, pc);
  let skirt = '';                                       // long shirt or dress falls over the legs and swings with them
  if (long && !lying && Math.abs(P.tA) < 60) { const r = a => Math.sin(-a * Math.PI / 180) * hemL * .8, xs = [-13 + r(P.tA), 13 + r(P.tB)], lo = Math.min(...xs) - (cl === 'kurta' ? 22 : 30), hi = Math.max(...xs) + (cl === 'kurta' ? 22 : 30), sw = Math.sin(o.t * 1.5 + seed) * 1.6;
    skirt = hp(`M${fem ? -34 : -33} -4 C-37 20 ${lo - 2} ${hemL * .6} ${lo + sw} ${hemL} Q${(lo + hi) / 2} ${hemL + 9} ${hi + sw} ${hemL} C${hi + 2} ${hemL * .6} 35 20 ${fem ? 31 : 29} 3Z`, col, 3.6)
      + `<path d="M-31 -2 C-35 20 ${lo} ${hemL * .6} ${lo + 2 + sw} ${hemL - 1} L${lo + (hi - lo) * .28} ${hemL + 3} C${lo + 16} 40 -14 20 -12 0Z" fill="#1c1030" opacity=".18"/>` + hl(`M-12 14 C-14 ${hemL * .5} ${lo + 18} ${hemL * .8} ${lo + 20} ${hemL - 6} M12 14 C15 ${hemL * .5} ${hi - 20} ${hemL * .8} ${hi - 20} ${hemL - 6} M1 20 L${(lo + hi) / 2} ${hemL - 4}`, shade(col), 2.2)
      + (cl === 'saree' ? hl(`M${lo + 3 + sw} ${hemL - 7} Q${(lo + hi) / 2} ${hemL + 1} ${hi - 3 + sw} ${hemL - 7}`, '#f5c33b', 6) : ''); }
  // head: gentle life: tilt, nod while talking, droop when sad
  const nod = Math.sin(o.t * 1.05 + seed) * 1.3 + (['talk', 'phone_call'].includes(o.action) || o.talkK ? Math.sin(o.t * 2.3 + seed) * 1.7 : 0), droop = ['sad', 'crying'].includes(o.ex) ? 5 : o.ex === 'scared' ? -3 : 0;
  const hk = .44 * (kid ? 1.26 : 1.04);
  const neck = `<path transform="translate(${3 * T} 0)" d="M-12 -122 L-14 -100 Q0 -90 14 -100 L12 -122Z" fill="${sd}" stroke="${PEN}" stroke-width="3.2" stroke-linejoin="round"/>`;
  const headT = `<g transform="translate(${1 + 4 * T} -106) rotate(${nod + droop + (lying ? 0 : -P.body * .4)}) translate(0 ${kid ? -34 : -33}) scale(${hk})">`, backHair = `${headT}${hHair(look, hHairColor(look), 4)[0]}</g>`;
  const headG = `${headT}${hHead(look, o.ex, o.eyes, o.talking, o.t, u, { cry: o.action === 'cry' || o.ex === 'crying', turn: T, seed })}</g>`;
  const breathe = 1 + Math.sin(o.t * 1.9 + seed) * .008, g16 = s => s ? `<g transform="scale(${HR})">${s}</g>` : '';
  const scarf = o.cold ? hp('M-19 -112 C-20 -100 20 -100 19 -112 L21 -98 C10 -88 -10 -88 -21 -98Z', COLORS.red, 3) + hp(`M-14 -96 C-20 -80 -22 -66 ${-26 + Math.sin(o.t * 5) * 4} -50 L-12 -48 C-8 -66 -6 -80 -4 -94Z`, COLORS.red, 3) : '';
  const back_ = (o.gear ? g16(gearUnder(o.gear)) : '') + (o.wings ? g16(fairyWings(o.t)) : ''), covers = ['long', 'veil'].includes(look.hair) || (fem && !['bun', 'cap', 'turban', 'bald', 'short', 'helmet', 'beanie', 'curly', 'messy'].includes(look.hair));
  const body = `${backHair}${back_}${armB}${neck}<g transform="scale(1 ${breathe})">${hClothes(cl, col, fem, skin, sd, u, T)}</g>${scarf}${long && !lying ? hl('M-23 10 Q0 15 26 9', col, 5) : ''}${headG}${o.gear ? g16(gearOver(o.gear)) : ''}${armA}${joint}`;
  const shadow = o.noShadow ? '' : `<ellipse cx="${x}" cy="${ground + 5}" rx="${(58 + Math.abs(P.body) * .7) * sc}" ry="9" fill="#120a1c" opacity=".32"/>`;
  return `${shadow}<g transform="translate(${x} ${ground - P.hipH * HR * sc}) scale(${o.flip * sc} ${sc})" opacity="${o.opacity ?? 1}">${legB}${legA}${o.robe ? g16(robe(look, P.hipH)) : skirt}<g transform="rotate(${P.body})">${body}</g></g>`;
};

// ------------------------------------------------------------ calm, smooth movement for detailed people (runs after actorState)
const seedOf = id => [...(id || 'x')].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 628, 7) / 100;
const classicState = actorState;
actorState = function (c, sc, t) {
  const a = classicState(c, sc, t); if (!HUMAN()) return a;
  const { p, dt } = sc, sd = seedOf(c.id), S0 = POSES.STAND, w = (f, k = 0) => Math.sin(t * f + sd + k); a.seed = sd; a.turn = 1;
  const idle = P => ({ ...S0, uA: 5 + 1.6 * w(1.1), fA: -13 + 1.5 * w(1.1, 1), uB: -4 - 1.4 * w(1.1, .6), fB: -14, body: .7 * w(.8), hipH: 80, ...P });
  const tx = c.to_x == null ? null : sx(c.to_x);
  switch (c.action) {
    case 'walk': case 'run': { if (tx == null) { a.P = idle({}); break; }
      const run = c.action === 'run', x0 = sx(c.x), D = Math.abs(tx - x0), p0 = .02, p1 = .9, q = seg(p, p0, p1), e = .1, v = 1 / (1 - e);      // short start and stop, steady speed between
      const m = q < e ? v * q * q / (2 * e) : q > 1 - e ? 1 - v * (1 - q) * (1 - q) / (2 * e) : v * (q - e / 2); a.x = lerp(x0, tx, m);
      const amt = Math.min(1, q / e, (1 - q) / e), st = run ? 36 : 25, ph = D * m / (run ? 230 : 156) * 2 * Math.PI * Math.max(.7, 1), s = Math.sin(ph) * amt;
      const kn = f => (run ? 62 : 44) * Math.max(0, Math.sin(ph + 1.1 + f)) ** 1.4 * amt;
      const P = idle({ tA: -st * s, tB: st * s, sA: kn(0), sB: kn(Math.PI), body: (run ? 8 : 2) * amt });
      P.uA = lerp(P.uA, 12 + (run ? 42 : 21) * s, amt); P.uB = lerp(P.uB, -9 - (run ? 42 : 21) * s, amt); P.fA = lerp(P.fA, (run ? -80 : -20) - 8 * Math.max(0, -s), amt); P.fB = lerp(P.fB, (run ? -80 : -20) - 8 * Math.max(0, s), amt);
      const foot = (th, sh) => 61 * Math.cos(th * Math.PI / 180) + 54 * Math.cos((th + sh) * Math.PI / 180); P.hipH = (Math.max(foot(P.tA, P.sA), foot(P.tB, P.sB)) + 13) / HR; a.P = P; break; }   // the standing foot really touches the ground
    case 'talk': a.P = idle({ uA: -14 + 7 * w(1.7), fA: -84 + 15 * w(2.3, 1), uB: -2 + 2 * w(1.2) }); break;
    case 'phone_call': a.P = idle({ hand: [-25 + .4 * w(1.3), -117 + .4 * w(1.1), 28, 50, 1] }); a.talking = c.expression !== 'shocked' && Math.sin(dt * 1.7) > -.3; break;
    case 'cry': a.P = idle({ hand: [12, -72 + 1.2 * w(1.9), 44, 42, 1], body: 3 + 1.1 * w(1.9) }); break;
    case 'hammer': { const k = swing(t), an = lerp(38, -97, k) * Math.PI / 180, r_ = 88 - 10 * Math.sin(Math.PI * k); a.P = idle({ hand: [-29 + r_ * Math.cos(an), -91 + r_ * Math.sin(an), 48, 44, 1], uB: -42, fB: -58, body: 1 + 4 * Math.cos((hitP(t) - .64) * 2 * Math.PI), tA: 12, sA: 4, tB: -16, sB: 6, hipH: 78 }); break; }
    case 'point': a.P = idle({ uA: -78 + 1.5 * w(1.2), fA: -6 }); break;
    case 'scared': a.x = sx(c.x); a.P = idle({ body: -3 + w(1.6), uA: -30, fA: -112 + 3 * w(2.2), uB: -14, fB: -96, tA: -4, sA: 8, tB: 5, sB: 6, hipH: 79 }); break;
    case 'hug': a.P = idle({ hand: [58, -72 + w(1.3), 50, 48, 1], uB: -40, fB: -52, body: 2 + .8 * w(1.2) }); break;
    case 'look_back': { a.P = idle({}); const f0 = -Math.cos(Math.PI * ease(seg(p, .28, .28 + .6 / sc.dur))), base = p > .3 ? -a.flip : a.flip; a.flip = f0 < 0 ? base : -base; a.turn = Math.abs(f0); break; }     // head and chest turn together
    case 'sit': a.P.hipH = 22; a.P.body = -1 + .6 * w(.9); break;
    case 'shock': a.P.hipH += 22 * Math.sin(seg(p, .05, .27) * Math.PI) ** 2 - 30 * Math.sin(seg(p, .05, .25) * Math.PI); a.P.body += (c.expression === 'happy' ? 4 : .6) * w(c.expression === 'happy' ? 3 : 1.3); break;
    case 'appear': case 'vanish': case 'stand': a.P = idle({}); break;
    default: if (!['fall', 'lie', 'sleep', 'get_up', 'kneel', 'cast_spell', 'falling', 'swim', 'tumble', 'float'].includes(c.action) && Math.abs(a.P.hipH - 80) < 2 && !a.P.tA) a.P = idle({ uA: a.P.uA, fA: a.P.fA, uB: a.P.uB, fB: a.P.fB });
  }
  if (c.gear === 'basket' || c.gear === 'baby') { a.P.hand = [40, -26 + .6 * w(1.3), 48, 44, 1]; a.P.uB = -20; a.P.fB = -74; }
  // a soft blink every few seconds (it no longer depends on where the person stands)
  if (a.eyes > .05 && a.ex !== 'sleeping' && !(c.action === 'get_up' && p < .05)) { const b = (t + sd * 1.7) % (2.9 + sd % 1.3); a.eyes = b < .2 ? Math.abs(b - .1) / .1 : 1; }
  return a;
};
