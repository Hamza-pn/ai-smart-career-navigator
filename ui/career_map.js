// Draws the career map as SVG. Streamlit calls the function at the bottom
// every time Python sends new data.

const CENTRE = 500;       // the drawing is 1000 x 1000 units
const RIM = 392;          // distance of a role with a score of 0%
const RINGS = [25, 50, 75];
const RING_LABELS = 180;  // direction of the numbers on the rings
const SVG = "http://www.w3.org/2000/svg";

// ---------- small helpers ----------

function add(parent, tag, attributes = {}, text = "") {
  const element = document.createElementNS(SVG, tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  if (text) element.textContent = text;
  parent.appendChild(element);
  return element;
}

// Turn a compass bearing (0 = up, clockwise) and a distance into x and y.
function point(bearing, distance) {
  const angle = ((bearing - 90) * Math.PI) / 180;
  return [CENTRE + Math.cos(angle) * distance, CENTRE + Math.sin(angle) * distance];
}

function move(element, [x, y]) {
  element.style.transform = `translate(${x}px, ${y}px)`;
}

// ---------- the parts that never change ----------

function drawChart(svg, data, hasScores) {
  const glow = add(add(svg, "defs"), "radialGradient", { id: "glow" });
  add(glow, "stop", { offset: "0", "stop-color": "#1F6276" });
  add(glow, "stop", { offset: "1", "stop-color": "#0B2A38" });
  add(svg, "circle", { cx: CENTRE, cy: CENTRE, r: RIM + 16, fill: "url(#glow)", class: "disc" });

  // Distance rings. Each ring is a score: 75% is the smallest.
  for (const score of RINGS) {
    const radius = RIM * (1 - score / 100);
    add(svg, "circle", { cx: CENTRE, cy: CENTRE, r: radius, class: "ring" });
    const [x, y] = point(RING_LABELS, radius);
    if (hasScores) add(svg, "text", { x, y: y + 7, class: "ring-label" }, `${score}%`);
  }

  // Degree marks, like the edge of a compass.
  for (let degree = 0; degree < 360; degree += 5) {
    const [x1, y1] = point(degree, RIM + 16);
    const [x2, y2] = point(degree, RIM + (degree % 30 ? 25 : 34));
    add(svg, "line", { x1, y1, x2, y2, class: "tick" });
  }

  // One arc and one curved name for every career field.
  data.fields.forEach((field, index) => {
    const from = field.start - 4, to = field.end + 4, middle = (from + to) / 2;
    const arc = (start, end, radius, sweep) => {
      const [x1, y1] = point(start, radius), [x2, y2] = point(end, radius);
      const large = Math.abs(end - start) > 180 ? 1 : 0;
      return `M${x1} ${y1} A${radius} ${radius} 0 ${large} ${sweep} ${x2} ${y2}`;
    };
    add(svg, "path", { d: arc(from, to, RIM + 42, 1), class: "field-arc" });
    // Names in the lower half run the other way, so they are never upside down.
    const below = middle > 95 && middle < 265;
    const wide = Math.max(to - from, 56) / 2;
    const path = below ? arc(middle + wide, middle - wide, RIM + 76, 0)
                       : arc(middle - wide, middle + wide, RIM + 56, 1);
    add(svg, "path", { d: path, id: `field-${index}`, fill: "none" });
    for (const [size, name] of [["full", field.name], ["short", field.name.split(" ")[0]]]) {
      const label = add(svg, "text", { class: `field-name ${size}` });
      add(label, "textPath", { href: `#field-${index}`, startOffset: "50%" }, name);
    }
  });
}

function drawNeedle(svg) {
  const needle = add(svg, "g", { class: "needle" });
  add(needle, "path", { d: "M0 -84 L13 0 L-13 0 Z", class: "needle-front" });
  add(needle, "path", { d: "M0 84 L13 0 L-13 0 Z", class: "needle-back" });
  add(needle, "circle", { r: 6, class: "needle-pin" });
  return needle;
}

function drawRole(svg, role, choose, showTip) {
  const group = add(svg, "g", { class: "role" });
  add(group, "circle", { r: 24, class: "hit" });      // a larger area to click
  add(group, "circle", { r: 17, class: "halo" });
  add(group, "circle", { r: 8, class: "dot" });
  group.onclick = () => choose(role.name);
  group.onkeydown = (event) => {
    if (event.key !== "Enter" && event.key !== " ") return;
    event.preventDefault();
    choose(role.name);
  };
  group.onmouseenter = group.onfocus = () => showTip(role.name);
  group.onmouseleave = group.onblur = () => showTip(null);
  return group;
}

// ---------- labels ----------

const clamp = (value, low, high) => Math.min(Math.max(value, low), high);
const overlaps = (a, b) =>
  a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
const boxAround = ([x, y], half) => ({ x: x - half, y: y - half, w: half * 2, h: half * 2 });
const ringBoxes = RINGS.map((score) => boxAround(point(RING_LABELS, RIM * (1 - score / 100)), 24));

// The thin line from a dot to the nearest edge of its name.
function leaderLine([x, y], box) {
  const x2 = clamp(x, box.x - 5, box.x + box.w + 5);
  const y2 = x2 === x ? (y < box.y ? box.y + 4 : box.y + box.h - 4) : box.y + box.h / 2;
  const length = Math.hypot(x2 - x, y2 - y) || 1;
  return { x1: x + ((x2 - x) / length) * 10, y1: y + ((y2 - y) / length) * 10, x2, y2 };
}

// Place the names one by one. Every possible place gets a cost, and the cheapest wins:
// far from its dot, over another dot or number, over the needle, or outside the chart.
function placeLabels(items, dots, size) {
  const placed = [];
  const dotBoxes = dots.map((dot) => boxAround(dot, 13));
  const needleBox = boxAround([CENTRE, CENTRE], 60);

  for (const item of items) {
    const [x, y] = item.xy;
    const width = item.text.length * size * 0.56;
    let lowest = Infinity;
    for (let shift = -7; shift <= 7; shift += 1) {
      for (const side of [1, -1]) {
        const wanted = side > 0 ? x + 24 : x - 24 - width;
        const inside = clamp(wanted, 10, 990 - width);      // never past the edge of the screen
        const box = { x: inside, y: y + shift * size * 0.6 - size * 0.62,
                      w: width, h: size * 1.24 };
        const farX = Math.max(Math.abs(box.x - CENTRE), Math.abs(box.x + box.w - CENTRE));
        const farY = Math.max(Math.abs(box.y - CENTRE), Math.abs(box.y + box.h - CENTRE));
        const inward = side > 0 ? x < CENTRE : x >= CENTRE;
        const cost = Math.abs(shift) + (inward ? 3 : 0)
          + 4 * ringBoxes.filter((ring) => overlaps(box, ring)).length
          + 4 * dotBoxes.filter((dot) => overlaps(box, dot)).length
          + (overlaps(box, needleBox) ? 5 : 0)
          + (Math.hypot(farX, farY) > RIM + 14 ? 12 : 0)
          + (inside === wanted ? 0 : 6)
          + 100 * placed.filter((other) => overlaps(box, other)).length;
        if (cost < lowest) {
          lowest = cost;
          item.box = box;
          item.side = side;
        }
      }
    }
    placed.push(item.box);
    item.at = [item.side > 0 ? item.box.x : item.box.x + width, item.box.y + size * 0.95];
  }
}

// ---------- update: runs for every new set of data ----------

function update(map, data, small) {
  const hasScores = data.roles.some((role) => role.score !== null);
  map.svg.classList.toggle("scored", hasScores);

  const named = [];
  data.roles.forEach((role, index) => {
    // Without scores, the roles wait at different distances near the edge.
    const distance = hasScores ? RIM * (1 - role.score / 100) : RIM * (0.62 + 0.17 * (index % 3));
    role.xy = point(role.bearing, Math.max(distance, 34));
    const group = map.roles.get(role.name);
    const isTarget = role.name === data.target;
    const isNamed = hasScores && (isTarget || role.rank <= (small ? 3 : data.named));
    group.style.transitionDelay = map.started ? "0ms" : `${(role.rank || index) * 22}ms`;
    move(group, role.xy);
    group.classList.toggle("target", isTarget);
    group.classList.toggle("named", isNamed);
    group.setAttribute("tabindex", isNamed ? "0" : "-1");
    group.setAttribute("role", "button");
    group.setAttribute("aria-label", hasScores ? `${role.name}, ${role.score.toFixed(0)}% match` : role.name);
    if (isNamed) named.push({ role, isTarget, xy: role.xy, text: role.name });
  });

  // Names and the thin lines that join them to their dots.
  map.labels.replaceChildren();
  named.sort((a, b) => b.isTarget - a.isTarget || a.role.rank - b.role.rank);
  placeLabels(named, data.roles.map((role) => role.xy), small ? 38 : 27);
  for (const { role, isTarget, side, at, text, box } of named) {
    add(map.labels, "line", { ...leaderLine(role.xy, box), class: "leader" });
    add(map.labels, "text", {
      x: at[0], y: at[1], class: isTarget ? "name target" : "name",
      "text-anchor": side > 0 ? "start" : "end",
    }, text);
  }

  // Hide a ring number when a name covers it.
  map.svg.querySelectorAll(".ring-label").forEach((label, index) => {
    const covered = named.some((item) => overlaps(item.box, ringBoxes[index]));
    label.style.visibility = covered ? "hidden" : "visible";
  });

  // Swing the needle to the target by the shorter way round.
  const target = data.roles.find((role) => role.name === data.target);
  if (target) turnNeedle(map, target.bearing);
  map.started = true;
}

function turnNeedle(map, bearing) {
  const turn = ((bearing - map.heading) % 360 + 540) % 360 - 180;
  map.heading += turn;
  map.needle.style.transform = `translate(${CENTRE}px, ${CENTRE}px) rotate(${map.heading}deg)`;
}

function showTip(map, data, name) {
  const role = data.roles.find((item) => item.name === name);
  map.tip.classList.toggle("visible", Boolean(role));
  if (!role) return;
  const lines = role.score === null ? [role.name, role.field]
    : [role.name, `${role.score.toFixed(0)}% match`, role.detail];
  map.tip.replaceChildren(...lines.filter(Boolean).map((line, index) => {
    const row = document.createElement(index ? "span" : "strong");
    row.textContent = line;
    return row;
  }));
  const [x, y] = role.xy;
  map.tip.style.left = `${clamp(x / 10, 18, 82)}%`;
  map.tip.style.top = `${y / 10}%`;
  map.tip.classList.toggle("under", y < 230);
}

// On the first page the needle visits a few roles, then it rests.
function explore(map, data) {
  const stops = [3, 14, 24, 9, 19, 27, 6].map((index) => data.roles[index % data.roles.length]);
  let step = 0;
  const visit = () => {
    if (map.hovered) return;
    if (step === stops.length) { clearInterval(map.timer); showTip(map, data, null); return; }
    turnNeedle(map, stops[step].bearing);
    showTip(map, data, stops[step].name);
    step += 1;
  };
  map.timer = setInterval(visit, 2400);
}

// ---------- start ----------

export default function ({ data, parentElement, setTriggerValue }) {
  const box = parentElement.querySelector(".map");
  const phone = window.matchMedia("(max-width: 640px)");
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const hasScores = data.roles.some((role) => role.score !== null);
  let map = box.map;

  if (!map) {
    const svg = add(box, "svg", { viewBox: "0 0 1000 1000", role: "group", "aria-label":
      hasScores ? "Career map. Roles closer to the centre match your resume better."
                : "Career map with all job roles." });
    map = box.map = { svg, roles: new Map(), heading: 0, started: false, hovered: false };
    drawChart(svg, data, hasScores);
    map.labels = add(svg, "g", { class: "labels" });
    map.needle = drawNeedle(svg);
    map.tip = document.createElement("div");
    map.tip.className = "tip";
    box.appendChild(map.tip);
    for (const role of data.roles) {
      const group = drawRole(svg, role, (name) => map.choose(name), (name) => {
        map.hovered = Boolean(name);
        showTip(map, map.data, name);
      });
      move(group, point(role.bearing, RIM));     // every role starts at the edge
      map.roles.set(role.name, group);
    }
    turnNeedle(map, 0);
    svg.getBoundingClientRect();                 // draw once, so the start is visible
  }

  map.data = data;
  map.choose = (name) => { if (hasScores) setTriggerValue("chosen", name); };
  update(map, data, phone.matches);
  phone.onchange = () => update(map, data, phone.matches);   // for example, a turned phone
  if (!hasScores && !still && !map.timer) explore(map, data);

  return () => { phone.onchange = null; clearInterval(map.timer); map.timer = null; };
}
