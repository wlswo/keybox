// 소개 화면의 움직임. 화면에 보일 때만 돌리고, "동작 줄이기"를 켠 기기에서는 처음 모습 그대로 둔다.
"use strict";
const DIGITS = {
  0: [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."], 1: [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###"], 2: [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
  3: [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."], 4: ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."], 5: ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
  6: [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."], 7: ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."], 8: [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
  9: [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."], " ": ["...", "...", "...", "...", "...", "...", "..."],
};
const all = (query, root = document) => [...root.querySelectorAll(query)];
const random = (count) => crypto.getRandomValues(new Uint32Array(1))[0] % count;

function digits(canvas, text) {
  const pen = prepare(canvas), glyphs = [...text].map((letter) => DIGITS[letter]);
  const columns = glyphs.reduce((sum, glyph) => sum + glyph[0].length + 1, -1), pitch = Math.min(canvas.width / columns, canvas.height / 7);
  let left = 0;
  pen.fillStyle = INK;
  for (const glyph of glyphs) {
    glyph.forEach((row, y) => [...row].forEach((cell, x) => { if (cell === "#") dot(pen, (left + x + 0.5) * pitch, (y + 0.5) * pitch, pitch * 0.72); }));
    left += glyph[0].length + 1;
  }
}

// 남은 시간. 점 열두 개가 30초 동안 하나씩 흐려진다.
function ring(canvas, part) {
  const pen = prepare(canvas), middle = canvas.width / 2, size = canvas.width * 0.12;
  for (let n = 0; n < 12; n++) {
    const angle = (n / 12) * 2 * Math.PI - Math.PI / 2;
    pen.fillStyle = n / 12 >= part ? INK : "#D5D5DB";
    dot(pen, middle + Math.cos(angle) * (middle - size), middle + Math.sin(angle) * (middle - size), size);
  }
}

// 어두운 구간의 위아래. 점이 커지며 이어진다.
function edge(canvas) {
  const pen = prepare(canvas), pitch = canvas.width / Math.round(canvas.getBoundingClientRect().width / 9), rows = Math.ceil(canvas.height / pitch);
  pen.fillStyle = INK;
  for (let x = 0; x <= canvas.width / pitch; x++) {
    const wave = 0.16 * Math.sin(x * 0.085) + 0.1 * Math.sin(x * 0.21 + 1.3);
    for (let y = 0; y < rows; y++) {
      const depth = Math.min(1, Math.max(0, (y + 1) / rows * 1.25 - 0.12 + wave));
      if (depth > 0.04) dot(pen, (x + 0.5) * pitch, canvas.height - (rows - y - 0.5) * pitch, pitch * Math.min(1.5, depth ** 1.35 * 1.55));
    }
  }
  pen.fillRect(0, canvas.height - pitch * 0.6, canvas.width, pitch);
}

const watch = new IntersectionObserver((entries) => entries.forEach(({ target, isIntersecting }) => {
  target.classList.toggle("on", isIntersecting);
  if (isIntersecting) target.dispatchEvent(new Event("seen"));
}), { threshold: 0.2 });

// 보일 때만 이어지는 되풀이. pause()는 정한 시간을 기다린 뒤, 가려져 있으면 다시 보일 때까지 멈춘다.
function repeat(holder, scene) {
  const pause = async (time) => {
    await new Promise((done) => setTimeout(done, time));
    if (!holder.classList.contains("on") || document.hidden) await new Promise((done) => {
      const wake = () => { if (document.hidden || !holder.classList.contains("on")) return; holder.removeEventListener("seen", wake); document.removeEventListener("visibilitychange", wake); done(); };
      holder.addEventListener("seen", wake);
      document.addEventListener("visibilitychange", wake);
    });
  };
  (async () => { for (;;) await scene(pause); })();
}

const ACTS = {
  // 이름을 적으면 사이트를 찾는다.
  find(box) {
    const field = box.querySelector("em"), list = box.querySelector(".list");
    return async (pause) => {
      await pause(2200);
      list.style.opacity = 0;
      for (const text of ["spo", "sp", "s", ""]) { field.textContent = text; await pause(70); }
      await pause(600);
      for (const text of ["s", "sp", "spo", "spot"]) { field.textContent = text; await pause(190); if (text === "spo") list.style.opacity = 1; }
    };
  },
  // 제안을 누르면 두 칸이 채워진다.
  fill(box) {
    const fields = all("em", box), pill = box.querySelector(".pill");
    return async (pause) => {
      await pause(2400);
      fields.forEach((field) => { field.style.opacity = 0; });
      await pause(1300);
      pill.classList.add("hit");
      await pause(260);
      pill.classList.remove("hit");
      for (const field of fields) { field.style.opacity = 1; await pause(160); }
    };
  },
  // 새 비밀번호가 글자마다 풀려 나온다.
  make(box) {
    const code = box.querySelector("code"), sets = ["ABCDEFGHJKLMNPQRSTUVWXYZ", "abcdefghijkmnpqrstuvwxyz", "23456789", "!@#$%*?"];
    const letter = () => { const set = sets[[0, 1, 1, 2, 3][random(5)]]; return set[random(set.length)]; };
    const show = (text) => code.replaceChildren(...[...text].map((c) => { const part = document.createElement("b"); part.textContent = c; part.className = /\d/.test(c) ? "n" : /[a-z]/i.test(c) ? "" : "s"; return part; }));
    return async (pause) => {
      await pause(2600);
      const next = Array.from({ length: 20 }, letter);
      for (let step = 0; step <= 20; step += 2) { show(next.map((c, n) => (n < step ? c : letter())).join("")); await pause(45); }
    };
  },
};

function stage(section) {
  const video = section.querySelector("video"), button = section.querySelector(".hold"), marks = section.dataset.stage.split(",").map(Number);
  let held = still.matches;
  const label = () => { section.classList.toggle("paused", held); button.setAttribute("aria-label", held ? button.dataset.play : button.dataset.pause); };
  const sync = () => { section.dataset.scene = marks.filter((mark) => video.currentTime >= mark - 0.05).length - 1; if (!video.paused) requestAnimationFrame(sync); };
  const run = () => { if (!held && section.classList.contains("on")) video.play().catch(() => { held = true; label(); }); else video.pause(); };
  video.addEventListener("play", sync);
  button.addEventListener("click", () => { held = !held; label(); run(); });
  new IntersectionObserver(([entry]) => { section.classList.toggle("on", entry.isIntersecting); run(); }, { threshold: 0.25 }).observe(section);
  label();
}

all("canvas[data-code]").forEach((canvas) => digits(canvas, canvas.dataset.code));
all("[data-stage]").forEach(stage);
all(".tile").forEach((tile) => watch.observe(tile.parentElement));
all(".side").forEach((side) => watch.observe(side));

const edges = all("[data-edge]");
edges.forEach(edge);
let wide = innerWidth;
addEventListener("resize", () => { if (innerWidth !== wide) { wide = innerWidth; edges.forEach(edge); } });

const clock = document.querySelector("[data-ring]"), codes = clock.parentElement.querySelector("[data-code]");
ring(clock, 0.25);
if (!still.matches) {
  all("[data-act]").forEach((box) => repeat(box.closest("li"), ACTS[box.dataset.act](box)));
  let shown = -1, period = Math.floor(Date.now() / 30000);
  setInterval(() => {
    const now = Date.now() / 30000, step = Math.floor((now % 1) * 12);
    if (step === shown || !clock.closest("li").classList.contains("on")) return;
    shown = step;
    ring(clock, step / 12);
    if (Math.floor(now) !== period) { period = Math.floor(now); const text = String(random(1000000)).padStart(6, "0"); digits(codes, `${text.slice(0, 3)} ${text.slice(3)}`); }
  }, 250);
}
