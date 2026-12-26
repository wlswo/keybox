// 점으로 그리는 워드마크와, 자물쇠 → 열쇠 → 방패 → 점으로 옮겨 다니는 점 격자. 앱의 DotGrid.swift, DotMorph.swift를 줄여 옮겼다.
"use strict";
const GLYPHS = {
  K: ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"], E: ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
  Y: ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."], B: ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
  O: [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."], X: ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
};
// [첫 행, 첫 열, 무늬]
const FIGURES = [
  [3, 4, ["..###..", ".#...#.", ".#...#.", "#######", "#######", "###.###", "###.###", "#######", "#######"]],
  [4, 2, [".###........", "#...#.......", "#...#.......", "#...########", "#...#..#.#..", "#...#..#.#..", ".###........"]],
  [3, 4, ["#######", "#.....#", "#..#..#", "#..#..#", "#.....#", ".#...#.", ".#...#.", "..#.#..", "...#..."]],
  [6, 2, [".#...#...#.", "###.###.###", ".#...#...#."]],
].map(([top, left, rows]) => rows.flatMap((row, y) => [...row].flatMap((cell, x) => cell === "#" ? [[left + x, top + y]] : [])));
const INK = "#171719", still = matchMedia("(prefers-reduced-motion: reduce)");

function prepare(canvas) {
  const scale = Math.min(devicePixelRatio || 1, 3), box = canvas.getBoundingClientRect();
  canvas.width = Math.round(box.width * scale);
  canvas.height = Math.round(box.height * scale);
  return canvas.getContext("2d");
}
function dot(pen, x, y, size) { pen.beginPath(); pen.arc(x, y, size / 2, 0, 7); pen.fill(); }

function wordmark(canvas) {
  const pen = prepare(canvas), letters = [...canvas.dataset.word], columns = letters.length * 6 - 1;
  const pitch = Math.min(canvas.width / columns, canvas.height / 7), size = pitch * 0.62;
  pen.fillStyle = INK;
  letters.forEach((letter, index) => GLYPHS[letter].forEach((row, y) => [...row].forEach((cell, x) => {
    if (cell === "#") dot(pen, (index * 6 + x + 0.5) * pitch, (y + 0.5) * pitch, size);
  })));
}

// 가까운 점끼리 짝짓는다. 모자라면 한 점이 갈라지고, 남으면 한 점으로 모인다.
function pair(from, to) {
  const far = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2, flip = from.length > to.length;
  const [few, many] = flip ? [to, from] : [from, to], free = new Set(many.keys()), pairs = [];
  for (const point of few) {
    const index = [...free].reduce((best, next) => far(many[next], point) < far(many[best], point) ? next : best);
    free.delete(index);
    pairs.push([point, many[index]]);
  }
  for (const index of free) pairs.push([few.reduce((best, next) => far(next, many[index]) < far(best, many[index]) ? next : best), many[index]]);
  return flip ? pairs.map(([a, b]) => [b, a]) : pairs;
}

function field(canvas) {
  const pen = prepare(canvas), pitch = canvas.width / 15, size = pitch / 2, hold = 1700, length = 950;
  const moves = FIGURES.map((figure, index) => pair(figure, FIGURES[(index + 1) % FIGURES.length]));
  const paint = (points) => {
    pen.clearRect(0, 0, canvas.width, canvas.height);
    pen.fillStyle = "rgba(23, 23, 25, .1)";
    for (let y = 0; y < 15; y++) for (let x = 0; x < 15; x++) if (Math.hypot(x - 7, y - 7) <= 7.65) dot(pen, (x + 0.5) * pitch, (y + 0.5) * pitch, size * 0.8);
    pen.fillStyle = INK;
    for (const [x, y] of points) dot(pen, (x + 0.5) * pitch, (y + 0.5) * pitch, size);
  };
  paint(FIGURES[0]);
  let start;
  const step = (now) => {
    if (still.matches) { paint(FIGURES[0]); return; }
    start ??= now;
    const time = now - start, index = Math.floor(time / hold) % FIGURES.length;
    const part = Math.max(0, (time % hold - (hold - length)) / length), eased = part ** 3 * (part * (part * 6 - 15) + 10), side = Math.sin(Math.PI * eased) * 0.16;
    paint(moves[index].map(([a, b]) => { const dx = b[0] - a[0], dy = b[1] - a[1]; return [a[0] + dx * eased - dy * side, a[1] + dy * eased + dx * side]; }));
    requestAnimationFrame(step);
  };
  if (!still.matches) requestAnimationFrame(step);
}

document.querySelectorAll("canvas[data-word]").forEach(wordmark);
document.querySelectorAll("canvas[data-field]").forEach(field);
