/* Ocean-liner kit (Violet Jessop): Olympic, Titanic, Britannic, collision, iceberg, mine, sinking, lifeboat, propeller, liner deck, under the keel.
   Settings: liner_sea (people in the lifeboat stand on GROUND behind its side), liner_deck, under_keel. Uses the helpers of raft.js (window.SEAKIT). */
(() => {
  const { G, WL, HOR, F, P, isN, at, act, label, cloud, smoke, band, glints, boom, MEN, man, inset, pop, skyCol, fishS } = window.SEAKIT;
  const KIND = { olympic: ['#2b3448', 'ओलंपिक'], titanic: ['#2b3448', 'टाइटैनिक'], britannic: ['#f6f3ea', 'ब्रिटैनिक'] }, cross = (x, y, r) => `<path d="M${x - r} ${y - r / 3} h${r * .667} v${-r * .667} h${r * .667} v${r * .667} h${r * .667} v${r * .667} h${-r * .667} v${r * .667} h${-r * .667} v${-r * .667} h${-r * .667}Z" fill="#e0232e" stroke="${PEN}" stroke-width="4"/>`;
  // big four-funnel liner, bow to the right, 0/0 = middle of the water line, about 1240 wide
  function liner(t, kind, smoking = true) {
    const [hull, name] = KIND[kind], w = kind === 'britannic', win = isN() ? '#ffd56b' : tint('#69b9dc'), H = tint(hull); let s = '';
    const fun = [-300, -130, 40, 210];
    if (smoking) s += fun.slice(1).map((x, i) => smoke(x + 6, -478, t + i * .7, .9)).join('');
    s += [-480, 420].map(x => hl(`M${x} -150 V-520`, PEN, 8)).join('') + hl(`M-480 -510 L-300 -470 M420 -510 L210 -470`, PEN, 3);
    s += fun.map(x => `<g transform="translate(${x} -270) skewX(-5)">${hp('M-42 0 V-200 H42 V0Z', tint('#e9a63c'), 6)}${hp('M-42 -200 V-150 H42 V-200Z', tint('#23262f'), 5)}</g>`).join('');
    s += hp('M-430 -200 V-250 H350 L372 -200Z', tint('#fff8e8'), 6) + hp('M-400 -250 V-286 H320 V-250Z', tint('#fff8e8'), 5) + hp('M-500 -140 V-204 H400 L424 -140Z', tint('#fff8e8'), 6);
    for (let i = 0; i < 21; i++) s += `<rect x="${-476 + i * 42}" y="-186" width="22" height="26" rx="4" fill="${win}" stroke="${PEN}" stroke-width="3"/>`;
    for (let i = 0; i < 17; i++) s += `<rect x="${-410 + i * 44}" y="-238" width="20" height="22" rx="4" fill="${win}" stroke="${PEN}" stroke-width="3"/>`;
    s += [-220, -60, 100, 250].map(x => hp(`M${x - 40} -262 q40 30 80 0Z`, '#fff', 4)).join('');
    s += hp('M-620 -146 H540 L640 -190 Q610 -40 540 100 H-520 Q-610 20 -620 -146Z', H, 8) + hp('M-560 58 H557 L540 100 H-520 Q-545 82 -560 58Z', tint('#b03a2c'), 5);
    s += w ? hl('M-608 -84 H588', '#2f9a58', 14) + [-420, 20, 440].map(x => cross(x, -28, 42)).join('') : hl('M-612 -112 H606', '#e9c15a', 7);
    for (let i = 0; i < 25; i++) { const x = -560 + i * 45; if (!w || ![-420, 20, 440].some(q => Math.abs(q - x) < 62)) s += `<circle cx="${x}" cy="${w ? -52 : -78}" r="8" fill="${win}" stroke="${PEN}" stroke-width="3"/>`; }
    const nx = w ? 230 : 0; return s + `<text x="${nx}" y="${w ? 14 : 22}" font-size="${w ? 62 : 84}" text-anchor="middle" fill="${w ? '#24406e' : '#fff'}" stroke="${w ? '#fff' : PEN}" stroke-width="8" paint-order="stroke" ${F}>${name}</text>`;
  }
  const flame = (x, y, t, s = 1) => `<g transform="translate(${x} ${y}) scale(${s * (1 + .12 * Math.sin(t * 9 + x))})">${hp('M0 20 C-70 0 -50 -70 -20 -90 C-20 -60 0 -60 4 -120 C50 -80 60 -10 0 20Z', '#ff7a1a', 5)}${hp('M0 14 C-34 0 -24 -36 -6 -50 C0 -36 10 -30 12 -54 C34 -26 28 4 0 14Z', '#ffd23f', 3)}</g>`;
  const warship = t => smoke(-20, -330, t, 1.1) + hl('M-40 -120 V-420 M-40 -380 h90 M-40 -330 h70', PEN, 9) + hp('M-120 -110 V-210 H70 V-110Z', tint('#a9b4c0'), 6) + hp('M-60 -210 V-300 H-6 V-210Z M14 -210 V-290 H60 V-210Z', tint('#8b97a5'), 6) + hp('M110 -110 V-160 H220 V-110Z', tint('#8b97a5'), 6) + hl('M200 -140 H330', PEN, 20) + hl('M200 -140 H326', tint('#8b97a5'), 11) + hp('M-420 -110 H380 L470 -130 L520 80 H-370Z', tint('#76828f'), 7) + hp('M-385 44 H512 L520 80 H-370Z', tint('#b03a2c'), 5) + `<text x="20" y="10" font-size="66" text-anchor="middle" fill="#fff" stroke="${PEN}" stroke-width="8" paint-order="stroke" ${F}>जंगी जहाज़</text>`;
  const berg = () => { const a = tint('#eaf8ff'), b = tint('#b9e0f2'), c = tint('#8cc4e2'); return hp('M-330 60 L-290 -120 L-220 -170 L-170 -380 L-90 -470 L-30 -640 L60 -540 L110 -340 L190 -290 L250 -110 L320 60Z', a, 8) + hp('M-30 -640 L60 -540 L110 -340 L190 -290 L250 -110 L320 60 H90 L30 -200 L-10 -380Z', b, 4) + hp('M110 -340 L190 -290 L250 -110 L320 60 H210 L150 -120Z', c, 3) + hl('M-170 -380 L-120 -240 L-200 -90 M-60 -300 L-100 -120', c, 7); };
  const BOAT = `${hp('M-430 -96 H430 L470 -140 Q450 10 360 84 H-360 Q-450 10 -470 -140Z', '#fff3dc', 7)}${hl('M-440 -70 H440', '#c98a4b', 16)}${hl('M-420 -22 H422 M-394 28 H396', '#d3bd94', 6)}`;
  const LADY = [{ gender: 'female', age: 'adult', skin: 'light', hair: 'bun', outfit: 'maroon', pants: 'black', clothes: 'dress', hair_color: '#5b3a24' }, { gender: 'female', age: 'young', skin: 'light', hair: 'long', outfit: 'teal', pants: 'black', clothes: 'dress', hair_color: '#c98f3e' }];
  const people = t => (has('liner_sink') ? '' : man(-330, -4, 1, LADY[0], t) + man(-225, -8, 1, LADY[1], t)) + man(300, -4, 1, { ...MEN[0], skin: 'light', outfit: 'navy', beard: false }, t, 0, -1);
  const stars = t => [...Array(80)].map((_, i) => `<circle cx="${-300 + rnd(i) * 2800}" cy="${-300 + rnd(i + 40) * (HOR + 240)}" r="${2 + rnd(i + 7) * 3}" fill="#fff" opacity="${.4 + .6 * Math.abs(Math.sin(t * 1.5 + i))}"/>`).join('');
  const sky = (t, id) => { const [a, b] = skyCol(); let s = `<defs>${lin(id, a, b)}</defs><rect x="-900" y="-1400" width="4000" height="${HOR + 1500}" fill="url(#${id})"/>`; s += isN() ? stars(t) : `<circle cx="1330" cy="${G - 900}" r="170" fill="#fff0a0" opacity=".35"/><circle cx="1330" cy="${G - 900}" r="96" fill="#ffe14d"/>`; for (let i = 0; i < 6; i++) s += cloud(-300 + i * 430 + t * 9, G - 720 - rnd(i + 2) * 300, 1.2 + rnd(i) * .9, isN() ? '#33468a' : '#fff', isN() ? .55 : .92); return s; };
  const propeller = (x, y, r, t) => `<g transform="translate(${x} ${y})"><circle r="${r * 1.12}" fill="#fff" opacity=".22"/><g transform="rotate(${t * 210})">${[0, 120, 240].map(a => `<g transform="rotate(${a})">${hp(`M-18 0 C${-r * .62} ${-r * .3} ${-r * .5} ${-r} 0 ${-r} C${r * .34} ${-r * .9} ${r * .2} ${-r * .3} 18 0Z`, '#e2a13a', 7)}${hl(`M-6 ${-r * .2} C${-r * .2} ${-r * .5} ${-r * .12} ${-r * .8} 0 ${-r * .88}`, '#ffd98a', 8)}</g>`).join('')}<circle r="${r * .2}" fill="#b87a24" stroke="${PEN}" stroke-width="7"/></g>${[0, 1, 2].map(i => `<path transform="rotate(${t * 210 + i * 120})" d="M0 ${-r * 1.16} A${r * 1.16} ${r * 1.16} 0 0 1 ${r * .82} ${-r * .82}" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".8"/>`).join('')}</g>`;
  Object.assign(HSETS, {
    liner_sea: {
      interior: true,
      near: t => {
        const p = P(), n = isN(), c1 = tint('#2fb3dc'), c2 = tint('#1f9ccd'), A = 8; let s = sky(t, 'lsky');
        s += band(HOR, 4, 150, .9, c1, t);
        if (has('rescue_ship')) s += HK('rescue_ship', `<g transform="translate(${at('rescue_ship') + lerp(-60, 60, p)} ${HOR + 30}) scale(.4)">${liner(t, 'olympic')}</g>`);
        s += band(HOR + 60, A * .7, 130, 1.2, c1, t + 4) + glints(HOR + 40, HOR + 110, 14, t, lite(c1, .7));
        if (has('iceberg')) s += HK('iceberg', `<g transform="translate(${at('iceberg')} ${HOR + 120})">${berg()}</g>`);
        s += band(HOR + 100, A * .8, 140, 1.3, c1, t + 2);
        const k = ['olympic', 'titanic', 'britannic'].find(has);
        if (k) {
          const sink = has('liner_sink'), q = sink ? ease(seg(p, .02, .95)) : 0, hit = has('warship') || has('iceberg'), mine = has('mine_blast'), x0 = at(k), x = x0 + (sink || mine ? 0 : hit ? lerp(-150, 0, easeOut(seg(p, 0, .42))) : lerp(-80, 80, p)), sc = has('lifeboat') ? .6 : .8;
          s += HK(k, `<g transform="translate(${x} ${HOR + 140 + 4 * Math.sin(t * 1.2) + (has('lifeboat') ? 190 : 270) * q}) scale(${sc}) rotate(${27 * q + Math.sin(t) * .6})">${liner(t, k, !sink)}${mine && p > .3 ? flame(330, -120, t, 1.2) + flame(420, -100, t, .9) : ''}</g>`);
          if (mine) s += HK('mine_blast', boom(x + 330, HOR + 90, seg(p, .1, .62), 1.7) + (p > .12 && p < .8 ? [...Array(12)].map((_, i) => { const u = seg(p, .12, .8), a = -2.6 + i * .19; return `<circle cx="${x + 330 + Math.cos(a) * 420 * u}" cy="${HOR + 100 + Math.sin(a) * 560 * u + 520 * u * u}" r="${18 - 8 * u}" fill="#dff5ff" stroke="${PEN}" stroke-width="3"/>`; }).join('') : ''));
          if (has('iceberg')) s += boom(at('iceberg') - 190, HOR + 60, seg(p, .36, .8), .8) + (p > .4 ? [...Array(9)].map((_, i) => { const u = seg(p, .4, .95); return hp(`M${at('iceberg') - 200 - i * 34 * u} ${HOR - 60 - 220 * Math.sin(u * 3) * rnd(i) + 170 * u} l22 -20 l24 16 l-8 26 l-30 2Z`, '#eaf8ff', 4); }).join('') : '');
        }
        s += band(HOR + 178, A, 170, 1.6, c2, t) + glints(HOR + 180, G + 40, 18, t, lite(c2, .6));
        if (has('liner_sink')) s += bubbles(at(k), HOR + 290, 26, 130, t, 620);
        if (has('warship')) { const q = easeOut(seg(p, 0, .42)), x = lerp(at('warship') - 330, at('warship'), q); s += HK('warship', `<g transform="translate(${x} ${WL - 52 + 5 * Math.sin(t * 1.3)}) scale(.62) rotate(-7)">${warship(t)}</g>`) + boom(x + 318, HOR + 96, seg(p, .36, .85), .85); }
        if (has('stern_prop')) { const x = at('stern_prop'); s += HK('stern_prop', `${hp(`M${x - 250} ${G - 760} H${x + 1300} V${WL + 160} H${x + 160} Q${x + 90} ${G - 260} ${x - 120} ${G - 420} Q${x - 230} ${G - 560} ${x - 250} ${G - 760}Z`, tint('#f6f3ea'), 9)}${hp(`M${x - 120} ${G - 420} H${x + 1300} V${WL + 160} H${x + 160} Q${x + 90} ${G - 260} ${x - 120} ${G - 420}Z`, tint('#b03a2c'), 6)}${hl(`M${x - 236} ${G - 640} H${x + 1300}`, '#2f9a58', 22)}${cross(x + 130, G - 540, 62)}${hp(`M${x + 20} ${G - 190} H${x + 260} V${G - 130} H${x + 20}Z`, '#8d5a2a', 6)}${propeller(x + 10, G - 160, 205, t)}`) + [...Array(12)].map((_, i) => { const u = (t * 1.1 + i / 12) % 1; return `<circle cx="${x - 30 - Math.cos(i) * 230 * u - 90 * u}" cy="${WL - 40 - 330 * u + 420 * u * u - 80 * rnd(i)}" r="${15 - 7 * u}" fill="#e6f8ff" stroke="${PEN}" stroke-width="3" opacity="${1 - u * .5}"/>`; }).join(''); }
        if (has('lifeboat')) s += `<g transform="translate(${boatX()} ${G})">${people(t)}</g>`;
        return s; },
      front: t => { const c3 = tint('#1887ba'), c4 = tint('#1273a3'); let s = '';
        if (has('lifeboat')) s += HK('lifeboat', `<g transform="translate(${boatX()} ${G + 40})">${BOAT}${[-230, 40, 250].map((x, i) => `<g transform="translate(${x} -88) rotate(${24 + 10 * Math.sin(t * 2 + i * .3)})">${hl('M0 -60 V230', PEN, 20)}${hl('M0 -60 V230', '#c98a4b', 11)}${hp('M-20 190 h40 v90 h-40Z', '#c98a4b', 5)}</g>`).join('')}</g>`);
        s += band(WL + (has('lifeboat') ? 24 : 0), 9, 120, 1.9, c3, t) + band(WL + 84, 11, 160, 2.2, c4, t) + glints(WL + 100, WL + 320, 16, t, lite(c4, .5));
        return s; },
    },
    liner_deck: {      // promenade deck: white cabins on the left, rail and sea on the right
      interior: true,
      near: t => { const n = isN(), W = tint('#fff8e8'); let s = sky(t, 'dsky') + band(G - 230, 4, 150, .9, tint('#2fb3dc'), t) + band(G - 170, 5, 130, 1.1, tint('#1f9ccd'), t);
        s += `<g transform="translate(760 ${G - 640}) skewX(-4)">${hp('M-110 0 V-420 H110 V0Z', tint('#e9a63c'), 8)}${hp('M-110 -420 V-310 H110 V-420Z', tint('#23262f'), 7)}</g>` + smoke(740, G - 1070, t, 1.8);
        s += hp(`M-900 ${G - 40} V${G - 640} H1010 V${G - 40}Z`, W, 8) + hp(`M-900 ${G - 640} V${G - 690} H1050 V${G - 640}Z`, tint('#c98a4b'), 6);
        for (const x of [330, 700]) s += hp(`M${x} ${G - 40} V${G - 400} H${x + 170} V${G - 40}Z`, tint('#b5743f'), 6) + hp(`M${x + 30} ${G - 370} H${x + 140} V${G - 240} H${x + 30}Z`, n ? '#ffd56b' : tint('#8fdcff'), 5) + `<circle cx="${x + 146}" cy="${G - 190}" r="9" fill="#ffd23f" stroke="${PEN}" stroke-width="3"/>`;
        for (const x of [600, 945]) s += `<circle cx="${x}" cy="${G - 330}" r="44" fill="#c9a24a" stroke="${PEN}" stroke-width="6"/><circle cx="${x}" cy="${G - 330}" r="30" fill="${n ? '#ffd56b' : tint('#8fdcff')}" stroke="${PEN}" stroke-width="4"/>`;
        s += `<g transform="translate(600 ${G - 190})"><circle r="46" fill="none" stroke="${PEN}" stroke-width="32"/><circle r="46" fill="none" stroke="#fff" stroke-width="22"/><circle r="46" fill="none" stroke="#e63946" stroke-width="22" stroke-dasharray="36 36.3"/></g>`;
        s += [...Array(15)].map((_, i) => hl(`M${1040 + i * 130} ${G - 40} V${G - 178}`, PEN, 14) + hl(`M${1040 + i * 130} ${G - 40} V${G - 178}`, W, 7)).join('') + [178, 130, 86].map(y => hl(`M1010 ${G - y} H3000`, PEN, 15) + hl(`M1010 ${G - y} H3000`, y === 178 ? tint('#c98a4b') : W, 8)).join('');
        s += HK('deck', `<rect x="-900" y="${G - 40}" width="4000" height="1500" fill="${tint('#d59a58')}"/>` + [...Array(12)].map((_, i) => hl(`M-900 ${G - 10 + i * 44 + i * i * 3} H3100`, shade(tint('#d59a58'), .3), 5)).join('') + hl(`M-900 ${G - 40} H3100`, PEN, 7));
        if (has('deck_boat')) { const x = at('deck_boat'), y = G - 300 + 5 * Math.sin(t * 1.2); s += HK('deck_boat', [-240, 240].map(a => hl(`M${x + a * 1.15} ${G - 40} V${G - 520} Q${x + a * 1.15} ${G - 620} ${x + a * .8} ${G - 610}`, PEN, 26) + hl(`M${x + a * 1.15} ${G - 40} V${G - 520} Q${x + a * 1.15} ${G - 620} ${x + a * .8} ${G - 610}`, W, 15) + hl(`M${x + a * .8} ${G - 610} V${y - 60}`, PEN, 8)).join('') + `<g transform="translate(${x} ${y}) scale(.56)">${people(t)}${BOAT}</g>`); }
        if (has('three_ships')) s += '';
        return s; },
    },
    under_keel: {
      interior: true,
      near: t => { const p = P(); let s = `<defs>${lin('uk', '#4fd0ea', '#0f3f78')}</defs><rect x="-900" y="-1200" width="4000" height="4600" fill="url(#uk)"/>`; for (let i = 0; i < 8; i++) s += `<path d="M${100 + i * 300} -900 h130 l-260 2700 h-260Z" fill="#e6fbff" opacity="${.07 + .04 * Math.sin(t + i)}"/>`;
        for (let i = 0; i < 6; i++) s += fishS(((i * 420 + t * 60) % 2100) + 60, 1180 + rnd(i) * 460, 0, .5 + rnd(i + 2) * .3, ['#ffd23f', '#ff9d3c', '#ff7f6b'][i % 3]);
        s += HK('keel', hp(`M-900 200 H3100 V${G - 620} C2200 ${G - 520} 500 ${G - 500} -900 ${G - 600}Z`, '#b03a2c', 9) + hp(`M-900 200 H3100 V${G - 790} H-900Z`, '#f6f3ea', 8) + hl(`M-900 ${G - 830} H3100`, '#2f9a58', 18) + hp(`M-900 ${G - 590} C500 ${G - 490} 2200 ${G - 510} 3100 ${G - 610} V${G - 570} C2200 ${G - 470} 500 ${G - 450} -900 ${G - 550}Z`, '#7f2820', 6) + [...Array(26)].map((_, i) => `<circle cx="${-600 + i * 120}" cy="${G - 680}" r="7" fill="#7f2820"/>`).join(''));
        return s + bubbles(1080, 1700, 34, 1100, t, 760); },
      front: t => { const c = act(), p = P(); return bubbles(c ? c.x + 20 : 1080, G - 160 - (c ? c.lift : 0), 9, 420, t, 50, 3) + (p > .4 && p < .95 ? HK('bump', `<g transform="translate(${(c ? c.x : 1080) + 40} ${G - 505}) scale(${back(seg(p, .4, .5))})">${hp('M0 -96 L22 -42 L70 -72 L48 -20 L104 -8 L52 18 L74 66 L22 42 L0 96 L-22 42 L-74 66 L-52 18 L-104 -8 L-48 -20 L-70 -72 L-22 -42Z', '#ffd23f', 6)}<text y="16" font-size="46" text-anchor="middle" fill="#e0232e" stroke="#fff" stroke-width="6" paint-order="stroke" ${F}>ठक!</text></g>`) : ''); },
    },
  });
  const boatX = () => { const p = P(), x = at('lifeboat'); return has('stern_prop') ? lerp(x - 60, x + 40, ease(p)) : x; };
  const skull = `<g>${hp('M0 -150 C92 -150 136 -84 128 -10 C124 36 96 46 92 84 H-70 C-74 44 -122 30 -126 -20 C-132 -90 -88 -150 0 -150Z', '#dff3ff', 6)}${hp('M-62 84 H84 L70 142 H-46Z', '#dff3ff', 5)}<ellipse cx="-44" cy="4" rx="32" ry="30" fill="#123"/><ellipse cx="58" cy="4" rx="32" ry="30" fill="#123"/><path d="M6 34 L-10 66 H22Z" fill="#123"/>${hl('M-34 84 V138 M-8 84 V140 M18 84 V140 M44 84 V140', '#123', 5)}</g>`;
  Object.assign(PROPS, {
    three_ships: (x, t) => `<g>${['olympic', 'titanic', 'britannic'].map((k, i) => { const X = x + [-215, 0, 215][i], Y = G - [430, 560, 430][i], q = back(seg(P(), .04 + i * .13, .2 + i * .13)); return HK('three_ships', inset(X, Y, 100, Math.max(.01, q), 'ts' + i, `<rect x="-120" y="30" width="240" height="90" fill="#1f9ccd"/><g transform="translate(0 40) scale(.15)">${liner(t, k)}</g><path d="M-120 44 q20 -12 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 V120 H-120Z" fill="#1887ba"/>`, '#c4ecff')); }).join('')}</g>`,
    xray: (x, t) => `<g transform="translate(${x} ${G - 440}) scale(${pop(.08, .24)})">${hp('M-190 -220 H190 V220 H-190Z', '#33404d', 8)}${hp('M-166 -196 H166 V196 H-166Z', '#17324a', 5)}<g transform="translate(0 6)">${skull}</g>${hl('M44 -146 L26 -112 L56 -92 L34 -58 L62 -40', '#e0232e', 13)}<circle cx="42" cy="-94" r="${74 + 6 * Math.sin(t * 5)}" fill="none" stroke="#ffd23f" stroke-width="10"/></g>`,
  });
  for (const k of ['olympic', 'titanic', 'britannic', 'liner_sink', 'warship', 'iceberg', 'lifeboat', 'mine_blast', 'stern_prop', 'rescue_ship', 'deck_boat']) PROPS[k] = () => '';
  CARRY.push('baby'); const over = gearOver;
  gearOver = g => g === 'baby' ? `<g transform="translate(24 -46) rotate(-24) scale(${1.12 / HR})">${hp('M-50 -6 C-50 -36 -20 -34 10 -28 C46 -22 60 -8 58 6 C54 28 10 34 -18 30 C-44 26 -52 14 -50 -6Z', '#ffe3ec', 4)}${hl('M-14 -26 C-2 -8 -2 12 -12 28', '#f09db5', 4)}<circle cx="-32" cy="-4" r="19" fill="#ffd7b8" stroke="${PEN}" stroke-width="3.5"/>${hl('M-41 -5 q4 4 8 0 M-29 -5 q4 4 8 0 M-36 5 q5 4 10 0', PEN, 2.4)}</g>` : over(g);
})();
