'use strict';

const stage = document.querySelector('#stage');
const canvas = document.querySelector('#world');
const pen = canvas.getContext('2d');
const intro = document.querySelector('#intro');
const play = document.querySelector('#play');
const pause = document.querySelector('#pause');
const message = document.querySelector('#message');
const scoreLabel = document.querySelector('#score');
const bestLabel = document.querySelector('#best');
const phaseLabel = document.querySelector('#phase');
const phasePath = document.querySelector('#phase-path');
const announcement = document.querySelector('#announcement');
const clock = [...document.querySelectorAll('.clock li')];
const motion = matchMedia('(prefers-reduced-motion: reduce)');

const palettes = [
  // Upper sky, horizon, cloud, distant hills, near hills, grass, soil, stones.
  ['eea8ce', 'ffedc5', 'fff5dc', 'af84c9', '8869b5', 'a4d78c', '45315f', '785988'],
  ['8ad7ff', 'e5fbf0', 'ffffff', '96b9e4', '718cc7', 'a9e78c', '3c496c', '667aa0'],
  ['ffa2a2', 'ffe29d', 'ffe4c3', 'cf89b4', 'a05f96', 'dcc680', '563057', '98618d'],
  ['191b47', '454077', '8275a7', '545184', '3a3b67', '6ea99b', '24223c', '52496e'],
].map(palette => palette.map(hex => [0, 2, 4].map(index => parseInt(hex.slice(index, index + 2), 16))));

const phases = ['Morning', 'Daytime', 'Afternoon', 'Night'];
const sunIcon = 'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M19 5l-1.5 1.5m-11 11L5 19M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0Z';
const phaseIcons = [
  'M2 18h20M7 15a5 5 0 0 1 10 0M12 3v3M4.5 7.5l2 2m13-2-2 2',
  sunIcon,
  'M2 17h20M5 21h14M6 14a6 6 0 0 1 12 0M12 2v3',
  'M20 16a8.5 8.5 0 0 1-12-12 8.5 8.5 0 1 0 12 12Z',
];
const phaseSeconds = 12;
const ink = '#352547';

let width, height, floor, ratio, unit, phaseShown = -1;
let state = 'ready';
let elapsed = 0, idle = 0, distance = 0, points = 0, best = readBest();
let lift = 0, velocity = 0, jumpBuffer = 0, spawnIn = 0;
let obstacles = [];
let dust = [];
let previousFrame = 0;

function readBest() {
  try { return Number(localStorage.getItem('dino-offline-best')) || 0; }
  catch { return 0; }
}

function saveBest() {
  if (points <= best) return;
  best = points;
  try { localStorage.setItem('dino-offline-best', best); }
  catch { /* The session score still works when storage is unavailable. */ }
}

function resize() {
  const bounds = stage.getBoundingClientRect();
  ratio = Math.min(devicePixelRatio || 1, 2);
  canvas.width = Math.round(bounds.width * ratio);
  canvas.height = Math.round(bounds.height * ratio);
  unit = Math.min(1.2, Math.max(.76, bounds.width / 900));
  width = bounds.width / unit;
  height = bounds.height / unit;
  floor = height - 68;
}

function shape(path, color, outline, weight = 2.5) {
  pen.fillStyle = color;
  pen.fill(path);
  if (outline) {
    pen.strokeStyle = outline;
    pen.lineWidth = weight;
    pen.lineJoin = 'round';
    pen.stroke(path);
  }
}

function oval(x, y, rx, ry, color) {
  pen.beginPath();
  pen.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
  pen.fillStyle = color;
  pen.fill();
}

function line(path, color, weight) {
  pen.strokeStyle = color;
  pen.lineWidth = weight;
  pen.lineCap = 'round';
  pen.stroke(path);
}

function gradient(y, end, color, bottom) {
  const blend = pen.createLinearGradient(0, y, 0, end);
  blend.addColorStop(0, color);
  blend.addColorStop(1, bottom);
  return blend;
}

const dino = {
  plates: new Path2D('M20 74 12 61q-1-4 4-4l14 3-2-15q0-5 5-4l13 5 2-15q1-5 6-3l14 7-4 38Z'),
  body: new Path2D('M89 43q0-18-12-17-17-2-23 20l-6 18Q38 78 21 78 11 78 5 70 1 66 1 74q3 17 23 20 10 2 18-1 8 13 27 13 20 0 29-12 9-15-1-31Z'),
  belly: new Path2D('M84 60q21 11 16 29-4 15-26 17-14 0-21-8 19 1 25-12 5-9 6-26Z'),
  foot: new Path2D('M-8-5q8-5 15 0l1 12q13-2 13 6 0 5-6 5H-6q-5 0-5-5Z'),
  toes: new Path2D('M10 11v4m5-4v4'),
  scarfTail: new Path2D('M-3-3q-21 2-38-8l4 13-6 7q26 8 44-3Z'),
  scarf: new Path2D('M57 54q17 8 41 4l1 9q-16 9-40 1-6-2-5-7Z'),
  head: new Path2D('M54 45V29Q54 9 75 7q13-2 24 3 7 2 11 11l2 5 12 1q13 2 13 14v5q0 13-16 16l-38 3Q55 64 54 45Z'),
  snout: new Path2D('M78 51q22 1 57-10v6q0 12-15 14l-34 3q-14-1-20-7 5-5 12-6Z'),
  smile: new Path2D('M112 48q8 5 14-1'),
  brow: new Path2D('M78 22q5-5 11-2'),
  arm: new Path2D('M76 78q8 8 14 2l4-2'),
  shine: new Path2D('M65 26q3-9 15-11'),
};

function drawDino(x, y, size, age, running, airborne) {
  const stride = running && !airborne ? Math.sin(age * 20) : 0;
  const bob = airborne ? 0 : running ? Math.abs(stride) * -3 : Math.sin(age * 3) * 2;
  pen.save();
  pen.translate(x, y + bob * size);
  pen.scale(size, size);
  pen.translate(-64, -121);
  function leg(xOffset, swing, color) {
    pen.save();
    pen.translate(xOffset, 99);
    pen.rotate(swing);
    shape(dino.foot, color, ink);
    line(dino.toes, '#378d79', 1.2);
    pen.restore();
  }
  leg(73, stride * -.55 - (airborne ? .35 : 0), '#48b88e');
  shape(dino.plates, '#a47ae3', ink);
  shape(dino.body, gradient(40, 108, '#b7f881', '#51ce9e'), ink);
  shape(dino.belly, '#e5f5a8');
  oval(43, 82, 4, 2.6, '#51ba90');
  oval(34, 87, 2.4, 1.7, '#51ba90');
  leg(56, stride * .52 + (airborne ? .48 : 0), '#77dea3');
  pen.save();
  pen.translate(63, 61);
  pen.rotate(Math.sin(age * (running ? 12 : 3)) * .11 - (airborne ? .16 : 0));
  shape(dino.scarfTail, '#ffb76d', ink);
  pen.restore();
  shape(dino.scarf, '#ffcf72', ink);
  oval(58, 62, 5, 5, '#ffd889');
  shape(dino.head, gradient(8, 63, '#cfff9d', '#75dd9e'), ink);
  shape(dino.snout, '#b5eea2');
  line(dino.shine, '#e8ffc1', 3);
  line(dino.brow, '#31836d', 2.3);
  const blink = age % 4.3 > 4.15;
  oval(86, 34, 5.5, blink ? 1.2 : 8, ink);
  if (!blink) oval(87.6, 31.5, 1.8, 2.4, '#fff9ec');
  oval(124, 36, 2.7, 1.8, '#398a76');
  oval(100, 47, 7, 3.6, '#ffa5a2');
  line(dino.smile, ink, 2);
  line(dino.arm, '#307d6d', 3);
  pen.restore();
}

const cloud = new Path2D('M2 23q0-9 13-10 4-12 17-12 16-1 20 12 11-5 17 4 13-1 13 8 0 8-10 8H12Q2 33 2 23Z');
const farHill = new Path2D('M0 153V112l43-45q17-18 36 2l35 31 44-67q23-36 49 0l70 83 28-16q19-13 36 0l59 37v16Z');
const nearHill = new Path2D('M0 111V94l33-22q40-26 75-8l30 19 62-55q18-16 41 2l45 44 38-11q18-7 41 5l35 26v17Z');
const frond = new Path2D('M0 0q-22-9-19-34 12 4 19 28-7-22 4-40 12 14-1 39 17-30 30-25-2 22-33 32Z');
const leafVeins = new Path2D('M0 0q-8-20-16-28M0 0q6-20 5-35M0 0q13-17 25-25');
const rock = new Path2D('M2 0q-5-3-3-12l5-17q2-4 8-6l23-1q5 0 7 6l8 22q2 8-5 8Z');
const rockFace = new Path2D('M3-27 14-34h20l6 7-6 12-21-2Z');
const rockShine = new Path2D('M8-24l6 3 15 1m5 9 5 4');
const bird = new Path2D('M0 5q4-7 9 0 4-7 9 0');
const star = new Path2D('M0-10Q1-1 10 0 1 1 0 10-1 1-10 0-1-1 0-10Z');
const moon = new Path2D('M10-43A44 44 0 1 0 40 21 39 39 0 0 1 10-43Z');

function plant(x, y, scale, color, sway) {
  pen.save();
  pen.translate(x, y);
  pen.scale(scale, scale);
  pen.rotate(sway);
  shape(frond, color);
  line(leafVeins, '#34396165', 1.3);
  pen.restore();
}

function paintObstacle(x, y, type, demo) {
  pen.save();
  pen.translate(x, y);
  if (type === 'rock') {
    shape(rock, '#a887cf', ink);
    shape(rockFace, '#d0b6ec');
    line(rockShine, '#7956a4', 2);
  } else {
    plant(11, 0, .83, '#48b998', -.17);
    plant(29, 0, 1.23, '#67d4a1', .2);
    oval(24, -27, 5, 4.5, '#ffcf79');
    oval(32, -37, 5, 4.5, '#f7a2b9');
    if (demo) oval(4, -18, 3, 3, '#ffdc86');
  }
  pen.restore();
}

function cycle(time) {
  const step = time / phaseSeconds;
  const index = Math.floor(step) % 4;
  const mix = Math.max(0, (step % 1 - .72) / .28);
  const eased = mix * mix * (3 - 2 * mix);
  const next = (index + 1) % 4;
  const colors = palettes[index].map((channels, i) => {
    const rgb = channels.map((channel, j) => Math.round(channel + (palettes[next][i][j] - channel) * eased));
    return `rgb(${rgb.join(',')})`;
  });
  const displayed = mix > .5 ? next : index;
  if (displayed !== phaseShown) {
    phaseShown = displayed;
    phaseLabel.textContent = phases[displayed];
    phasePath.setAttribute('d', phaseIcons[displayed]);
    clock.forEach((dot, i) => {
      dot.classList.toggle('on', i === displayed);
      if (i === displayed) dot.setAttribute('aria-current', 'true');
      else dot.removeAttribute('aria-current');
    });
  }
  const night = index === 3 ? 1 - eased : next === 3 ? eased : 0;
  stage.classList.toggle('night', night > .48);
  return { colors, night, dusk: index === 2 ? 1 - eased : next === 2 ? eased : 0 };
}

function hills(path, y, tile, offset, color) {
  const shift = offset % tile;
  for (let x = -shift - tile; x < width; x += tile) {
    pen.save();
    pen.translate(x, y);
    pen.scale(tile / 400, 1);
    shape(path, color);
    pen.restore();
  }
}

function drawWorld(time, age) {
  const { colors: [sky, horizon, mist, far, near, turf, soil, stone], night, dusk } = cycle(time);
  const mobile = stage.clientWidth <= 660;
  pen.setTransform(ratio * unit, 0, 0, ratio * unit, 0, 0);
  pen.fillStyle = gradient(0, floor, sky, horizon);
  pen.fillRect(0, 0, width, height);

  const orbX = width * (mobile ? .74 : .73);
  const orbY = floor * (mobile ? .56 : .45) + 15 * dusk;
  pen.globalAlpha = 1 - night;
  for (let ring = 3; ring >= 1; ring--) {
    oval(orbX, orbY, 47 + ring * 13, 47 + ring * 13, '#fff3b624');
  }
  oval(orbX, orbY, 49, 49, gradient(orbY - 49, orbY + 49, '#fff5be', '#ffca87'));
  pen.globalAlpha = night;
  pen.save();
  pen.translate(orbX, orbY);
  shape(moon, '#fff1bc');
  pen.restore();
  for (let i = 0; i < 42; i++) {
    const x = ((i * 139.33 + 31) % 1100) / 1100 * width;
    const y = 23 + ((i * 71.35) % 290) / 290 * (floor * .58);
    pen.globalAlpha = night * (.66 + Math.sin(i + age * 2) * .28);
    if (i % 8 === 0) {
      pen.save();
      pen.translate(x, y);
      pen.scale(.56, .56);
      shape(star, '#fff2bb');
      pen.restore();
    } else oval(x, y, 1.1 + (i % 3) * .55, 1.1 + (i % 3) * .55, '#fff2bb');
  }

  for (let i = 0; i < 6; i++) {
    const drift = distance * .028 + age * 3;
    const x = ((width * (i * .197 + .04) - drift) % (width + 170) + width + 340) % (width + 170) - 95;
    pen.save();
    pen.globalAlpha = (i % 2 ? .78 : .52) - night * .28;
    pen.translate(x, 40 + (i * 81 % 185));
    pen.scale(1 + i % 3 * .36, .8 + i % 3 * .26);
    shape(cloud, mist);
    pen.restore();
  }
  pen.globalAlpha = (1 - night) * .62;
  for (let i = 0; i < 4; i++) {
    const x = width * .77 + i * 23 - Math.sin(age * .55) * 21;
    pen.save();
    pen.translate(x, orbY - 42 + i % 2 * 12);
    line(bird, near, 1.6);
    pen.restore();
  }
  pen.globalAlpha = 1;

  hills(farHill, floor - 153, mobile ? 408 : 485, distance * .10 + 21, far);
  hills(nearHill, floor - 111, mobile ? 290 : 355, distance * .22 + 45, near);

  const backShift = distance * .48 % 143;
  for (let i = -1; i <= width / 143 + 1; i++) {
    const x = i * 143 - backShift;
    plant(x + 27, floor + 1, .94, '#52688f', Math.sin(age * 2 + i) * .065);
    plant(x + 46, floor + 1, .63, '#638f9b', Math.sin(age * 2 + i) * .06);
    oval(x + 71, floor - 3, 13, 4, far);
  }

  pen.fillStyle = gradient(floor, height, soil, '#30243f');
  pen.fillRect(0, floor, width, height - floor);
  pen.fillStyle = turf;
  pen.fillRect(0, floor, width, 5);
  pen.fillStyle = '#ffffff42';
  pen.fillRect(0, floor, width, 1.2);
  const shift = distance % 117;
  for (let i = -1; i <= width / 117 + 1; i++) {
    const x = i * 117 - shift;
    pen.fillStyle = turf;
    pen.fillRect(x + 9, floor + 4, 8, 3);
    pen.fillRect(x + 38, floor + 4, 19, 2);
    pen.fillRect(x + 85, floor + 4, 5, 3);
    oval(x + 14, floor + 26, 9, 2.5, stone);
    oval(x + 46, floor + 48, 3.5, 2, stone);
    oval(x + 89, floor + 31, 5.5, 2.5, stone);
    if (i % 2 === 0) plant(x + 99, floor + 5, .29, '#91c5a2', .2);
  }
  for (let i = 0; i < 12; i++) {
    pen.globalAlpha = (night * .8 + dusk * .4) * (.57 + Math.sin(age * 3 + i) * .4);
    const x = width * ((i * .322 + .16) % 1) + Math.sin(age + i) * 12;
    oval(x, floor - 20 - (i * 13 % 57) + Math.cos(age + i) * 7, 2.3, 2.3, '#fff29e');
  }
  pen.globalAlpha = 1;
}

function playerX() { return width < 580 ? 71 : 118; }
function demoSize() { return stage.clientWidth <= 660 ? 1.03 : width < 750 ? 1.42 : 1.78; }

function render() {
  const preview = state === 'ready';
  const age = preview ? (motion.matches ? 0 : idle) : elapsed;
  drawWorld(age, age);
  if (preview) {
    const desktop = stage.clientWidth > 660;
    const x = width * (desktop ? .73 : .69);
    const size = demoSize();
    oval(x + 3, floor + 3, size * 59, 7, '#29233953');
    drawDino(x, floor, size, age, false, false);
    paintObstacle(width * (desktop ? .89 : .19), floor, 'rock', true);
    if (desktop) paintObstacle(width * .53, floor, 'fern', true);
    return;
  }

  for (const obstacle of obstacles) paintObstacle(obstacle.x, floor, obstacle.type, false);
  for (const particle of dust) {
    pen.globalAlpha = particle.life * 2;
    oval(particle.x, particle.y, particle.radius, particle.radius * .8, '#fff1c3');
  }
  pen.globalAlpha = 1;
  const x = playerX();
  oval(x + 4, floor + 2, Math.max(12, 36 - lift * .15), 4, '#2c24435e');
  drawDino(x, floor - lift, .65, age, state === 'running', lift > 0);
}

function setScore() {
  scoreLabel.textContent = String(points).padStart(4, '0');
  bestLabel.textContent = String(Math.max(best, points)).padStart(4, '0');
}

function setState(next) {
  state = next;
  intro.hidden = next === 'running';
  pause.hidden = next !== 'running';
  if (next === 'running') return;
  const result = next === 'over' ? `Run finished · Score ${points}` : 'Run paused';
  message.textContent = result;
  document.querySelector('#play-text').textContent = next === 'over' ? 'Run again' : 'Resume';
  announcement.textContent = result;
}

function puff(count) {
  if (motion.matches) return;
  for (let i = 0; i < count; i++) {
    dust.push({
      x: playerX() - 9 + Math.random() * 12,
      y: floor - 4 - Math.random() * 10,
      radius: 1.6 + Math.random() * 3, life: .22 + Math.random() * .26,
    });
  }
}

function start() {
  lift = velocity = elapsed = points = distance = jumpBuffer = 0;
  obstacles = [];
  dust = [];
  spawnIn = .45;
  setScore();
  setState('running');
  announcement.textContent = 'Run started';
}

function jump() {
  if (lift > 0) return;
  velocity = 490;
  lift = .01;
  jumpBuffer = 0;
  puff(5);
}

function action(withJump) {
  if (state === 'paused') {
    setState('running');
    announcement.textContent = 'Run resumed';
    return;
  }
  if (state !== 'running') {
    start();
    if (!withJump) return;
  }
  if (lift === 0) jump();
  else jumpBuffer = .11;
}

function pauseRun(focus) {
  if (state !== 'running') return;
  setState('paused');
  if (focus) play.focus({ preventScroll: true });
}

function update(dt) {
  elapsed += dt;
  const speed = Math.min(470, 252 + elapsed * 4.2);
  distance += speed * dt;
  const earn = Math.floor(distance / 26);
  if (earn !== points) {
    points = earn;
    setScore();
  }
  jumpBuffer = Math.max(0, jumpBuffer - dt);
  if (lift > 0) {
    velocity -= 1300 * dt;
    lift += velocity * dt;
    if (lift <= 0) {
      lift = velocity = 0;
      puff(4);
      if (jumpBuffer > 0) jump();
    }
  }
  spawnIn -= dt;
  if (spawnIn <= 0) {
    obstacles.push({ x: width + 20, type: Math.random() < .55 ? 'rock' : 'fern' });
    spawnIn = 1.17 + Math.random() * .76;
  }
  const x = playerX();
  for (const obstacle of obstacles) {
    obstacle.x -= speed * dt;
    const obstacleHeight = obstacle.type === 'rock' ? 30 : 38;
    const obstacleWidth = obstacle.type === 'rock' ? 43 : 38;
    if (x + 27 > obstacle.x + 5 && x - 12 < obstacle.x + obstacleWidth && lift + 6 < obstacleHeight) {
      saveBest();
      setState('over');
      if (document.activeElement === pause || document.activeElement === document.body) {
        play.focus({ preventScroll: true });
      }
      break;
    }
  }
  obstacles = obstacles.filter(obstacle => obstacle.x > -70);
  for (const particle of dust) {
    particle.life -= dt;
    particle.x -= speed * dt * .65;
    particle.y -= 22 * dt;
  }
  dust = dust.filter(particle => particle.life > 0);
}

function frame(now) {
  const dt = previousFrame ? Math.min((now - previousFrame) / 1000, .035) : 0;
  previousFrame = now;
  if (state === 'ready') idle += dt;
  if (state === 'running') {
    const steps = Math.max(1, Math.ceil(dt / .009));
    for (let i = 0; i < steps && state === 'running'; i++) update(dt / steps);
  }
  render();
  requestAnimationFrame(frame);
}

play.addEventListener('click', () => action(false));
pause.addEventListener('click', () => pauseRun(true));
stage.addEventListener('pointerdown', event => {
  if (event.isPrimary && event.button === 0 && !event.target.closest('button')) action(true);
});
window.addEventListener('keydown', event => {
  if (event.code === 'Escape' || event.code === 'KeyP') {
    if (event.repeat) return;
    if (state === 'paused') action(false);
    else pauseRun(true);
    return;
  }
  if (event.code !== 'Space' && event.code !== 'ArrowUp') return;
  if (event.code === 'Space' && (event.target === play || event.target === pause)) return;
  event.preventDefault();
  if (!event.repeat) action(true);
});
document.addEventListener('visibilitychange', () => {
  if (document.hidden) pauseRun(false);
});
new ResizeObserver(() => { resize(); render(); }).observe(stage);
resize();
setScore();
requestAnimationFrame(frame);

if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) {
  navigator.serviceWorker.register('./dino-offline.js').catch(() => {});
  navigator.serviceWorker.ready.then(() => {
    document.querySelector('#offline-note').textContent = 'Ready offline on this browser.';
    document.querySelector('#offline-status').title = 'Game files saved for offline play';
  });
}
