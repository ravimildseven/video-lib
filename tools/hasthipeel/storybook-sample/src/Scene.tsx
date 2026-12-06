// HasthiPeel test scene, drawn in SVG and animated frame by frame in Remotion (no AI, no credits).
// A Kerala kitchen window on Christmas night: star lantern swaying, a sparrow hops in, the little elephant
// offers it a crumb of plum cake, then turns to camera and waves with his trunk.
import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from 'remotion';

type P = [number, number];
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const ease = Easing.bezier(0.45, 0, 0.25, 1);
const tween = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: ease });
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const mixP = (a: P, b: P, t: number): P => [mix(a[0], b[0], t), mix(a[1], b[1], t)];
const mixPath = (a: P[], b: P[], t: number) => a.map((p, i) => mixP(p, b[i], t));

// colours
const SKIN = '#9EAAB8', SKIN_D = '#8090A2', SKIN_L = '#B9C3CE', WARM = '#D9B3A6', INNER_EAR = '#E3B2AA';
const INK = '#2A2230';

// seeded stars in the window
let seed = 11; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const STARS = Array.from({ length: 34 }, () => ({ x: 175 + rnd() * 730, y: 160 + rnd() * 700, r: 1.6 + rnd() * 2.8, ph: rnd() * 6.28 }));

const Star5: React.FC<{ r: number; fill: string; stroke?: string }> = ({ r, fill, stroke }) => {
  const pts: string[] = [];
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5, rr = i % 2 ? r * 0.45 : r;
    pts.push(`${(rr * Math.cos(a)).toFixed(1)},${(rr * Math.sin(a)).toFixed(1)}`);
  }
  return <polygon points={pts.join(' ')} fill={fill} stroke={stroke} strokeWidth={stroke ? 5 : 0} strokeLinejoin="round" />;
};

const Sparrow: React.FC<{ flap: number; peck: number }> = ({ flap, peck }) => (
  <g>
    <path d="M28,-36 L62,-50 L60,-34 Z" fill="#6E4A30" />
    <ellipse cx={0} cy={-30} rx={36} ry={27} fill="#9A6A45" />
    <ellipse cx={-6} cy={-21} rx={23} ry={16} fill="#EBD8BC" />
    <g transform={`rotate(${-flap * 55} 6 -36)`}><ellipse cx={14} cy={-34} rx={24} ry={13} fill="#7A5236" /></g>
    <g transform={`rotate(${-peck * 38} -12 -40)`}>
      <circle cx={-28} cy={-52} r={19} fill="#8A5A3A" />
      <ellipse cx={-31} cy={-46} rx={9} ry={6} fill="#D7C6B0" />
      <circle cx={-34} cy={-56} r={3.8} fill={INK} />
      <circle cx={-35.2} cy={-57.2} r={1.2} fill="#fff" />
      <path d="M-46,-55 L-58,-51 L-46,-48 Z" fill="#E3A33B" />
    </g>
    <path d="M-6,-4 l-4,10 M6,-4 l4,10" stroke="#8A5A3A" strokeWidth={3} strokeLinecap="round" />
  </g>
);

export const Scene: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;

  // camera: a slow push-in
  const cam = interpolate(f, [0, 360], [1, 1.065], clamp);

  // lantern sway and flicker
  const sway = Math.sin(t * 2.1) * 6 + Math.sin(t * 0.7) * 2;
  const glow = 0.78 + 0.08 * Math.sin(t * 9) + 0.05 * Math.sin(t * 23);

  // sparrow: flies in, two hops, a hop closer, then pecks the crumb
  const birdX = f < 20 ? interpolate(f, [0, 20], [1160, 1000], { easing: Easing.out(Easing.quad) })
    : f < 34 ? mix(1000, 950, tween(f, 20, 34)) : f < 54 ? mix(950, 905, tween(f, 40, 54)) : mix(905, 885, tween(f, 122, 136));
  const hop = (a: number, b: number) => (f >= a && f <= b ? Math.sin(Math.PI * (f - a) / (b - a)) : 0);
  const birdY = f < 20 ? interpolate(f, [0, 20], [930, 1052], { easing: Easing.in(Easing.quad) })
    : 1052 - 34 * hop(20, 34) - 34 * hop(40, 54) - 22 * hop(122, 136);
  const flap = f < 22 ? (Math.sin(f * 1.6) + 1) / 2 : 0.08 * hop(20, 34) + 0.08 * hop(40, 54);
  const peck = f >= 166 && f <= 204 ? Math.max(0, Math.sin(((f - 166) / 19) * Math.PI)) : 0;

  // elephant: looks at the bird (3/4 turn), then turns to camera
  const look = 1 - tween(f, 176, 206);
  const tilt = 5 * look + Math.sin(t * 1.3) * 0.8;
  const feat = 30 * look; // face features shift toward the bird
  const eyeDX = 10 * look, eyeDY = -9 * look;
  const blinkAt = (a: number) => (f >= a && f <= a + 7 ? 1 - Math.sin(Math.PI * (f - a) / 7) * 0.92 : 1);
  const blink = Math.min(blinkAt(70), blinkAt(212), blinkAt(318));
  const breathe = 1 + Math.sin(t * 2.4) * 0.008;

  // trunk poses (cubic: base, c1, c2, tip), in head-local coordinates (head centre at 0,0)
  const REST: P[] = [[0, 92], [6, 175], [-38, 222], [8, 250]];
  const OFFER: P[] = [[0, 92], [90, 120], [270, -80], [400, -262]];
  const WAVE0: P[] = [[0, 92], [20, 215], [235, 215], [262, 10]];
  const offer = tween(f, 62, 104) * (1 - tween(f, 156, 194));
  const raise = tween(f, 214, 242);
  const waveT = f > 236 ? Math.sin((f - 236) / 30 * Math.PI * 2 * 1.05) : 0;
  const WAVE: P[] = WAVE0.map((p, i) => i === 3 ? [p[0] + 30 * waveT, p[1] - 40 * waveT] as P
    : i === 2 ? [p[0] + 14 * waveT, p[1] - 12 * waveT] as P : p);
  let trunk = mixPath(REST, OFFER, offer);
  trunk = mixPath(trunk, WAVE, raise);
  const sh = (p: P): P => [p[0] + feat * (1 - p[1] / 600 * 0) , p[1]];
  const tr = trunk.map(sh);
  const trunkD = `M${tr[0][0]},${tr[0][1]} C${tr[1][0]},${tr[1][1]} ${tr[2][0]},${tr[2][1]} ${tr[3][0]},${tr[3][1]}`;
  const tip = tr[3];

  // crumb: held at the trunk tip, then dropped onto the sill for the sparrow
  const crumbHeld = f >= 92 && f < 152;
  const crumbFall = tween(f, 152, 162);
  const crumbGone = f > 200;

  const earFlap = Math.sin(t * 3.1) * 2.5 + raise * Math.sin(t * 8) * 4;
  const smile = raise;

  const HX = 430, HY = 1320; // head centre in scene coordinates
  const toScene = (p: P): P => {
    const a = (tilt * Math.PI) / 180, x = p[0], y = p[1] - 140;
    return [HX + breathe * (x * Math.cos(a) - y * Math.sin(a)), HY + breathe * (x * Math.sin(a) + y * Math.cos(a) + 140)];
  };
  const tipS = toScene([tip[0], tip[1] - 22]);
  const dropFrom = toScene([OFFER[3][0] + 30, OFFER[3][1] - 22]);
  return (
    <AbsoluteFill style={{ background: '#2A1D18' }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <defs>
          <radialGradient id="wall" cx="50%" cy="42%" r="75%">
            <stop offset="0%" stopColor="#E9BE88" /><stop offset="60%" stopColor="#C48A5A" /><stop offset="100%" stopColor="#6E4430" />
          </radialGradient>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#14213F" /><stop offset="70%" stopColor="#263F6B" /><stop offset="100%" stopColor="#3C5C87" />
          </linearGradient>
          <radialGradient id="lglow"><stop offset="0%" stopColor="#FFC870" stopOpacity="0.95" /><stop offset="45%" stopColor="#FF9A3C" stopOpacity="0.35" /><stop offset="100%" stopColor="#FF8A30" stopOpacity="0" /></radialGradient>
          <radialGradient id="head" cx="42%" cy="36%" r="70%">
            <stop offset="0%" stopColor={SKIN_L} /><stop offset="65%" stopColor={SKIN} /><stop offset="100%" stopColor={SKIN_D} />
          </radialGradient>
          <radialGradient id="body" cx="45%" cy="30%" r="75%">
            <stop offset="0%" stopColor={SKIN_L} /><stop offset="70%" stopColor={SKIN} /><stop offset="100%" stopColor={SKIN_D} />
          </radialGradient>
          <radialGradient id="warmlight" cx="72%" cy="38%" r="60%">
            <stop offset="0%" stopColor="#FFD7A0" stopOpacity="0.32" /><stop offset="100%" stopColor="#FFD7A0" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="vig" cx="50%" cy="48%" r="72%">
            <stop offset="62%" stopColor="#000" stopOpacity="0" /><stop offset="100%" stopColor="#1A0E08" stopOpacity="0.55" />
          </radialGradient>
          <clipPath id="glass"><path d="M175,1050 L175,520 A365,365 0 0 1 905,520 L905,1050 Z" /></clipPath>
          <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={f % 6} /><feColorMatrix type="saturate" values="0" /></filter>
          <filter id="soft"><feGaussianBlur stdDeviation="2.2" /></filter>
        </defs>

        <g transform={`translate(540 1180) scale(${cam}) translate(-540 -1180)`}>
          {/* wall */}
          <rect x={0} y={0} width={1080} height={1920} fill="url(#wall)" />

          {/* window: night sky, stars, moon, palm, lantern */}
          <g clipPath="url(#glass)">
            <rect x={150} y={100} width={780} height={980} fill="url(#sky)" />
            {STARS.map((s, i) => <circle key={i} cx={s.x} cy={s.y} r={s.r} fill="#FFF6DC" opacity={0.45 + 0.45 * Math.sin(t * 1.7 + s.ph) ** 2} />)}
            <circle cx={770} cy={330} r={44} fill="#FFF3D2" opacity={0.95} />
            <circle cx={790} cy={318} r={40} fill="#1F3258" />
            <g fill="#0E1830" transform={`rotate(${Math.sin(t * 0.9) * 1.2} 860 1060)`}>
              <path d="M860,1060 C850,900 830,800 790,700 L800,696 C842,800 864,900 874,1060 Z" />
              <path d="M792,700 C730,650 660,660 610,700 C670,680 730,684 792,706 Z" />
              <path d="M792,700 C760,620 700,590 650,600 C710,612 760,650 795,704 Z" />
              <path d="M794,700 C840,640 910,630 960,660 C900,650 850,670 798,708 Z" />
              <path d="M794,700 C830,600 900,580 940,590 C880,612 840,650 800,706 Z" />
              <path d="M794,702 C770,720 740,780 742,830 C760,780 780,740 800,710 Z" />
            </g>
            {/* lantern (outside, hanging from the eaves) */}
            <g transform={`rotate(${sway} 330 120)`}>
              <line x1={330} y1={100} x2={330} y2={392} stroke="#2A1A12" strokeWidth={3} />
              <circle cx={330} cy={480} r={210} fill="url(#lglow)" opacity={glow} />
              <g transform="translate(330 480)">
                <Star5 r={96} fill="#F59A3B" stroke="#C4611F" />
                <Star5 r={60} fill="#FFC870" />
                <circle r={12} fill="#FFF1C8" opacity={glow} />
              </g>
              <path d="M310,560 l-6,70 M330,566 l0,84 M350,560 l6,70" stroke="#F2B45A" strokeWidth={4} strokeLinecap="round" />
            </g>
          </g>
          {/* window frame and bars */}
          <path d="M175,1050 L175,520 A365,365 0 0 1 905,520 L905,1050" fill="none" stroke="#5E3A22" strokeWidth={34} />
          <line x1={540} y1={160} x2={540} y2={1050} stroke="#5E3A22" strokeWidth={18} />
          <line x1={175} y1={640} x2={905} y2={640} stroke="#5E3A22" strokeWidth={18} />

          {/* sill */}
          <rect x={118} y={1046} width={844} height={22} rx={6} fill="#A8744C" />
          <rect x={130} y={1066} width={820} height={40} fill="#7E5133" />
          <rect x={118} y={1046} width={844} height={6} fill="#C99467" opacity={0.6} />

          {/* plum cake on a plate, steam */}
          <g transform="translate(745 1048)">
            <ellipse cx={0} cy={0} rx={118} ry={18} fill="#F3E7D2" />
            <ellipse cx={0} cy={-2} rx={96} ry={12} fill="#E2D2B8" />
            <path d="M-72,-6 L-72,-70 Q0,-92 72,-70 L72,-6 Q0,10 -72,-6 Z" fill="#4A2A1C" />
            <path d="M28,-74 L72,-70 L72,-6 L28,-4 Z" fill="#6A3A24" />
            <ellipse cx={-10} cy={-74} rx={70} ry={16} fill="#5D3423" />
            <path d="M-66,-76 Q-30,-66 10,-70 Q30,-72 50,-80" stroke="#F6EEDC" strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.85} />
            {[[-50, -40], [-20, -28], [10, -48], [-38, -18], [48, -36], [40, -18], [-58, -56], [4, -20]].map(([x, y], i) =>
              <circle key={i} cx={x} cy={y} r={4.5} fill={i % 3 ? '#2A140C' : '#B0372A'} />)}
            {[0, 1, 2].map(i => {
              const k = ((t * 0.45 + i / 3) % 1);
              return <path key={i} d={`M${-26 + i * 24},-92 c-14,-22 14,-36 0,-58 c-12,-18 10,-30 2,-46`}
                stroke="#FFF6E8" strokeWidth={5} fill="none" strokeLinecap="round" filter="url(#soft)"
                opacity={0.5 * Math.sin(Math.PI * k)} transform={`translate(0 ${-k * 50})`} />;
            })}
          </g>

          {/* sparrow */}
          <g transform={`translate(${birdX} ${birdY})`}><Sparrow flap={flap} peck={peck} /></g>

          {/* warm lamp light over the room */}
          <rect x={0} y={0} width={1080} height={1920} fill="url(#warmlight)" />

          {/* the little elephant */}
          <g transform={`translate(${HX} ${HY}) scale(${breathe})`}>
            {/* body + apron */}
            <ellipse cx={0} cy={420} rx={318} ry={280} fill="url(#body)" />
            <path d="M-150,250 Q0,215 150,250 L176,640 L-176,640 Z" fill="#FBF7EE" />
            <path d="M-150,250 Q0,215 150,250" stroke="#E9E0CF" strokeWidth={6} fill="none" />
            <path d="M-100,300 Q0,330 100,300" stroke="#E7DCC8" strokeWidth={4} fill="none" />
            <rect x={-70} y={370} width={140} height={80} rx={14} fill="#F1EADB" stroke="#E2D6C0" strokeWidth={3} />
            <g transform="translate(0 404)"><Star5 r={20} fill="#E8913A" /></g>
            <ellipse cx={-190} cy={560} rx={92} ry={60} fill={SKIN} />
            <ellipse cx={190} cy={560} rx={92} ry={60} fill={SKIN} />
            {[-1, 1].map(s => [-28, 0, 28].map(o => <ellipse key={`${s}${o}`} cx={s * 190 + o} cy={598} rx={13} ry={9} fill="#E6DDD0" />))}

            <g transform={`rotate(${tilt} 0 140)`}>
              {/* ears (behind head) */}
              <g transform={`rotate(${-earFlap} -190 -40) translate(${feat * 0.35} 0)`}>
                <ellipse cx={-215} cy={-10} rx={118} ry={142} fill={SKIN} />
                <ellipse cx={-205} cy={-5} rx={80} ry={102} fill={INNER_EAR} />
              </g>
              <g transform={`rotate(${earFlap} 190 -40) translate(${-feat * 0.6} 0)`}>
                <ellipse cx={215} cy={-10} rx={118} ry={142} fill={SKIN} />
                <ellipse cx={205} cy={-5} rx={80} ry={102} fill={INNER_EAR} />
              </g>
              {/* head */}
              <ellipse cx={feat * 0.15} cy={0} rx={222} ry={212} fill="url(#head)" />
              <ellipse cx={60 + feat} cy={-110} rx={110} ry={46} fill="#FFE6CC" opacity={0.16} />
              {/* cheeks */}
              <ellipse cx={-118 + feat} cy={58} rx={38} ry={24} fill={WARM} opacity={0.7} />
              <ellipse cx={122 + feat} cy={58} rx={38} ry={24} fill={WARM} opacity={0.7} />
              {/* eyes */}
              {[-78, 78].map(x => (
                <g key={x} transform={`translate(${x + feat + eyeDX} ${-30 + eyeDY}) scale(1 ${blink})`}>
                  <ellipse cx={0} cy={0} rx={36} ry={42} fill={INK} />
                  <circle cx={-11} cy={-14} r={12} fill="#fff" />
                  <circle cx={12} cy={12} r={5} fill="#fff" opacity={0.8} />
                </g>
              ))}
              {/* brows */}
              <path d={`M${-100 + feat},-104 q22,-14 44,0`} stroke={SKIN_D} strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.6} />
              <path d={`M${56 + feat},-104 q22,-14 44,0`} stroke={SKIN_D} strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.6} />
              {/* smile (shows when the trunk is raised) */}
              <path d={`M${-34 + feat},128 q34,${24 * smile + 4} 68,0`} stroke="#5B4A55" strokeWidth={6} fill="none" strokeLinecap="round" opacity={0 * smile} />
              {/* tusks */}
              <path d={`M${-58 + feat},98 q-20,10 -26,30 q16,-4 32,-16 Z`} fill="#FBF3E2" />
              <path d={`M${58 + feat},98 q20,10 26,30 q-16,-4 -32,-16 Z`} fill="#FBF3E2" />
              {/* trunk */}
              <ellipse cx={feat} cy={78} rx={62} ry={52} fill={SKIN} />
              <path d={trunkD} stroke={SKIN_D} strokeWidth={72} fill="none" strokeLinecap="round" />
              <path d={trunkD} stroke={SKIN} strokeWidth={62} fill="none" strokeLinecap="round" />
              <circle cx={tip[0]} cy={tip[1]} r={26} fill="#93A0AF" />
              <circle cx={tip[0]} cy={tip[1]} r={9} fill="#6E7B8C" opacity={0.5} />
            </g>
          </g>

          {/* crumb */}
          {!crumbGone && (crumbHeld || crumbFall > 0) && (
            <circle cx={crumbHeld ? tipS[0] : mix(dropFrom[0], 852, crumbFall)}
                    cy={crumbHeld ? tipS[1] : mix(dropFrom[1], 1040, crumbFall)} r={10} fill="#4A2A1C" stroke="#2A140C" strokeWidth={2} />
          )}

          {/* vignette */}
          <rect x={0} y={0} width={1080} height={1920} fill="url(#vig)" />
        </g>
        <rect x={0} y={0} width={1080} height={1920} filter="url(#grain)" opacity={0.07} />
      </svg>
    </AbsoluteFill>
  );
};
