/* global document, window, Path2D */
// The approved ring uses a repeatable field of grains and a separate layer of twinkles.
export function drawStardust(layer, dark) {
  const base = document.createElement('canvas'),
    shine = document.createElement('canvas');
  const dpi = Math.min(3, Math.max(2, Math.ceil(window.devicePixelRatio || 1)));
  for (const el of [base, shine]) {
    el.width = 600 * dpi;
    el.height = 414 * dpi;
    el.getContext('2d').scale(dpi, dpi);
  }
  layer.replaceChildren(base, shine);
  let p = base.getContext('2d');
  const ink = dark ? '#fafafa' : '#151515';
  const pi = Math.PI,
    tau = pi * 2,
    cos = Math.cos,
    sin = Math.sin;
  let seed = 1276;
  const rand = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const normal = () => rand() + rand() + rand() + rand() - 2;
  const dot = (x, y, r, a = 1, col = ink) => {
    p.globalAlpha = a;
    p.fillStyle = col;
    p.beginPath();
    p.arc(x, y, r, 0, tau);
    p.fill();
    p.globalAlpha = 1;
  };
  const fill = (d, col = ink, a = 1) => {
    p.globalAlpha = a;
    p.fillStyle = col;
    p.fill(new Path2D(d));
    p.globalAlpha = 1;
  };
  function place(x, y, r, s, fn) {
    p.save();
    p.translate(x, y);
    p.rotate(r);
    p.scale(s, s);
    fn();
    p.restore();
  }
  function flare(x, y, size, tilt = 0, ratio = 1, c = ink) {
    place(x, y, tilt, size, () => {
      p.scale(ratio, 1);
      fill(
        'M0 -1 C.085 -.23 .18 -.11 .89 -.03 Q.99 0 .88 .036 C.23 .11 .12 .19 .027 .97 Q0 1.04 -.025 .94 C-.11 .22 -.17 .12 -.9 .029 Q-.98 0 -.91 -.03 C-.17 -.11 -.085 -.24 0 -1',
        c,
      );
    });
  }
  function lights(list) {
    const prev = p;
    list.forEach(([x, y, r, tilt = 0.02, ratio = 1], i) => {
      p = i % 3 === 0 ? prev : shine.getContext('2d');
      flare(x, y, r, tilt, ratio);
      if (r >= 15) {
        dot(x + r * 0.86, y - r * 0.71, 1.4);
        dot(x - r * 0.88, y + r * 0.48, 1);
      }
    });
    p = prev;
  }
  function group(x, y, n = 9, w = 20) {
    for (let j = 0; j < n; j++) {
      const a = rand() * tau,
        d = w * (0.5 + rand() * 0.65);
      dot(x + cos(a) * d, y + sin(a) * d, 0.42 + rand() ** 3 * 1.52, 0.46 + rand() * 0.53);
    }
  }

  // A narrow dense core and two clouds of stray grains, after the landing page DustRing.
  for (const [count, spread, weight] of [
    [1450, 10, 1.06],
    [1100, 30, 0.93],
    [600, 60, 0.66],
  ]) {
    for (let i = 0; i < count; i++) {
      const a = i * 2.39996323 + spread,
        d = normal() * spread,
        angle = -0.285;
      const x = (270 + 0.68 * d) * cos(a),
        y = (76 + d) * sin(a);
      const bright = 0.4 + 0.53 * rand(),
        r = (0.46 + rand() ** 2 * 1.02) * weight;
      dot(301 + x * cos(angle) - y * sin(angle), 211 + x * sin(angle) + y * cos(angle), r, bright);
    }
  }
  lights([
    [89, 151, 15, 0.07],
    [71, 129, 6],
    [212, 68, 7],
    [472, 76, 10, -0.1],
    [514, 253, 19, 0.05, 0.83],
    [537, 237, 6],
    [388, 344, 9],
    [125, 349, 7],
    [168, 234, 10],
    [277, 109, 4],
    [425, 273, 6],
    [32, 203, 5],
    [559, 190, 6],
  ]);
  group(88, 146, 7, 31);
  group(511, 248, 10, 35);
  group(380, 346, 5, 21);
}
