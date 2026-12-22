"use strict";
const $ = (s) => document.querySelector(s),
  NS = "http://www.w3.org/2000/svg";
const labels = {
  ordinary: "Ordinary",
  huber: "Huber control",
  trimmed: "Trimmed candidate",
};
let study,
  payload,
  method = "trimmed",
  condition = "2",
  stage = 2,
  timer = null,
  requestId = 0,
  notes = {},
  cache = new Map();
try {
  notes = JSON.parse(localStorage.getItem("pose-pair-notes") || "{}");
} catch {}
let dark = false;
try {
  dark = localStorage.getItem("pose-pair-theme") === "dark";
} catch {}
function theme() {
  document.body.classList.toggle("dark", dark);
  $("#theme").textContent = dark ? "Light" : "Dark";
  $("#theme").setAttribute(
    "aria-label",
    `Switch to ${dark ? "light" : "dark"} theme`,
  );
}
theme();
$("#theme").onclick = () => {
  dark = !dark;
  theme();
  try {
    localStorage.setItem("pose-pair-theme", dark ? "dark" : "light");
  } catch {}
  if (payload) draw();
};
$("#font").onclick = () => {
  const on = document.body.classList.toggle("large");
  $("#font").setAttribute("aria-pressed", String(on));
  $("#font").textContent = on ? "Standard text" : "Larger text";
};
const key = () => `${payload.input.id}:${condition}:${method}`,
  row = () => payload.result.conditions[condition].arms[method],
  format = (n) => Number(n).toFixed(6);
function stop() {
  clearInterval(timer);
  timer = null;
  $("#play").textContent = "Play alignment";
}
function fail(message, retry) {
  $("#status").replaceChildren();
  const p = document.createElement("p");
  p.textContent = message;
  const b = document.createElement("button");
  b.textContent = "Retry";
  b.onclick = retry;
  $("#status").append(p, b);
}
async function json(url, gz = false) {
  const r = await fetch(url, { cache: "no-cache" });
  if (!r.ok) throw Error(`Recorded data returned HTTP ${r.status}`);
  if (!gz) return r.json();
  const bytes = new Uint8Array(await r.arrayBuffer());
  if (bytes[0] === 31 && bytes[1] === 139) {
    if (!window.DecompressionStream)
      throw Error(
        "This browser cannot open compressed records; use a current browser or the repository",
      );
    return JSON.parse(
      await new Response(
        new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip")),
      ).text(),
    );
  }
  return JSON.parse(new TextDecoder().decode(bytes));
}
function pairOptions(id) {
  const species = $("#species").value,
    items = study.cases.filter((x) => String(x.species) === species);
  $("#pair").replaceChildren(
    ...items.map((x) => new Option(x.path.split("/")[1] + " · " + x.id, x.id)),
  );
  if (items.some((x) => x.id === id)) $("#pair").value = id;
  return $("#pair").value;
}
async function load(id) {
  const mine = ++requestId;
  stop();
  payload = null;
  $("#case-body").hidden = true;
  $("#conditions").disabled = true;
  $("#status").textContent = "Loading recorded pair…";
  try {
    const entry = study.cases.find((x) => x.id === id);
    let bundle = cache.get(entry.bundle);
    if (!bundle) {
      bundle = await json(`data/${entry.bundle}.json.gz`, true);
      cache.set(entry.bundle, bundle);
    }
    if (mine !== requestId) return;
    payload = bundle[id];
    $("#status").textContent = "";
    $("#conditions").disabled = false;
    $("#case-body").hidden = false;
    render();
  } catch (e) {
    if (mine !== requestId) return;
    fail(e.message + ". No fit is shown.", () => load(id));
  }
}
function norm(r) {
  const [x1, y1, x2, y2] = r.box,
    s = Math.hypot(x2 - x1, y2 - y1);
  return Object.fromEntries(
    Object.entries(r.parts).map(([p, [x, y]]) => [
      p,
      [(x - (x1 + x2) / 2) / s, (y - (y1 + y2) / 2) / s],
    ]),
  );
}
function role(p) {
  const c = payload.input;
  return c.heldout.includes(p)
    ? "Withheld"
    : c.corruption_order.slice(0, +condition).includes(p)
      ? "Authored shift"
      : "Fit point";
}
function render() {
  stop();
  stage = 2;
  $(`input[name=method][value="${method}"]`).checked = true;
  $(`input[name=condition][value="${condition}"]`).checked = true;
  const c = payload.input,
    a = row();
  $("#meta").textContent = `${c.id} / ${labels[method]} / ${condition} shifted`;
  $("#case-title").textContent = c.query.path
    .split("/")[0]
    .replaceAll("_", " ");
  $("#verdict").textContent =
    "Recorded fit · two clean parts withheld from every method";
  $("#error").textContent =
    a.status === "available" ? format(a.heldout_mse) : "Unavailable";
  const old = $("#part").value;
  $("#part").replaceChildren(
    ...c.common.map((p) => new Option(p.replaceAll("_", " "), p)),
  );
  if (c.common.includes(old)) $("#part").value = old;
  $("#parts-table").replaceChildren(
    ...c.common.map((p) => {
      const tr = document.createElement("tr");
      for (const text of [
        p.replaceAll("_", " "),
        role(p),
        a.status === "available"
          ? a.predictions[p].map(format).join(", ")
          : "Unavailable",
        a.status === "available" ? format(a.clean_squared_errors[p]) : "—",
      ]) {
        const td = document.createElement("td");
        td.textContent = text;
        tr.append(td);
      }
      return tr;
    }),
  );
  const arms = payload.result.conditions[condition].arms;
  bars(
    $("#pair-chart"),
    Object.entries(labels).map(([m, name]) => ({
      name,
      value: arms[m].heldout_mse,
      method: m,
    })),
  );
  const delta = arms.trimmed.heldout_mse - arms.huber.heldout_mse;
  $("#contrast").textContent =
    `For this pair, trimmed minus Huber: ${delta >= 0 ? "+" : ""}${format(delta)}. ${delta < 0 ? "Trimmed has lower" : "Huber has lower"} held-out error here; the cohort result remains unchanged.`;
  const u = new URL(location.href);
  u.searchParams.set("pair", c.id);
  u.searchParams.set("method", method);
  u.searchParams.set("condition", condition);
  history.replaceState(null, "", u);
  $("#export-status").textContent = "";
  draw();
}
function bars(parent, rows) {
  const max = Math.max(...rows.map((x) => x.value), 1e-12);
  parent.replaceChildren(
    ...rows.map((r) => {
      const div = document.createElement("div");
      div.className = "bar-row";
      const name = document.createElement("span");
      name.textContent = r.name;
      const track = document.createElement("div");
      track.className = "track";
      track.setAttribute("aria-hidden", "true");
      const b = document.createElement("div");
      b.className = "bar" + (r.method === "trimmed" ? " candidate" : "");
      b.style.width = `${(100 * r.value) / max}%`;
      track.append(b);
      const value = document.createElement("strong");
      value.textContent = format(r.value);
      div.append(name, track, value);
      return div;
    }),
  );
}
function svg(tag, attrs, text) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}
function draw(animate = false) {
  const c = payload.input,
    a = row(),
    source = norm(c.query),
    target = norm(c.exemplar),
    observed = payload.result.conditions[condition].observed_target,
    g = $("#drawing");
  g.replaceChildren();
  const coords = [
    ...c.common.flatMap((p) => [source[p], observed[p], target[p]]),
    ...Object.values(a.predictions || {}),
  ];
  const range = Math.max(0.65, ...coords.flat().map(Math.abs)),
    scale = 145 / range;
  const mobile = matchMedia("(max-width:600px)").matches;
  $("#geometry").setAttribute(
    "viewBox",
    mobile ? "0 0 450 820" : "0 0 900 420",
  );
  const sourceCenter = mobile ? [225, 210] : [210, 210],
    targetCenter = mobile ? [225, 620] : [675, 210];
  const point = (xy, which) => {
    const center = which === 210 ? sourceCenter : targetCenter;
    return [center[0] + xy[0] * scale, center[1] + xy[1] * scale];
  };
  const selected = $("#part").value;
  for (const [title, center] of [
    ["Query annotations", sourceCenter],
    ["Exemplar + projection", targetCenter],
  ]) {
    const [cx, cy] = center;
    g.append(
      svg(
        "text",
        { x: cx, y: cy - 175, "text-anchor": "middle", "font-size": 18 },
        title,
      ),
    );
    g.append(
      svg("line", {
        x1: cx,
        y1: cy - 145,
        x2: cx,
        y2: cy + 145,
        stroke: "var(--line)",
        "stroke-dasharray": "3 6",
      }),
    );
  }
  for (const p of c.common) {
    const held = c.heldout.includes(p),
      shift = c.corruption_order.slice(0, +condition).includes(p),
      [sx, sy] = point(source[p], 210),
      [tx, ty] = point(stage === 0 ? target[p] : observed[p], 675),
      [cleanX, cleanY] = point(target[p], 675);
    const radius = p === selected ? 7 : 4;
    g.append(
      svg(
        held ? "rect" : "circle",
        held
          ? {
              x: sx - radius,
              y: sy - radius,
              width: radius * 2,
              height: radius * 2,
              fill: "var(--paper)",
              stroke: "var(--ink)",
            }
          : { cx: sx, cy: sy, r: radius, fill: "var(--ink)" },
      ),
    );
    g.append(
      svg(
        held ? "rect" : "circle",
        held
          ? {
              x: tx - radius,
              y: ty - radius,
              width: radius * 2,
              height: radius * 2,
              fill: "var(--paper)",
              stroke: "var(--ink)",
            }
          : { cx: tx, cy: ty, r: radius, fill: "var(--ink)" },
      ),
    );
    if (shift && stage >= 1) {
      g.append(
        svg("path", {
          d: `M${tx - 8},${ty - 8}l16,16m0,-16l-16,16`,
          stroke: "var(--copper)",
          "stroke-width": 2,
        }),
      );
      g.append(
        svg("line", {
          x1: cleanX,
          y1: cleanY,
          x2: tx,
          y2: ty,
          stroke: "var(--copper)",
          "stroke-dasharray": "3 4",
        }),
      );
    }
    if (a.status === "available" && stage === 2) {
      const [px, py] = point(a.predictions[p], 675);
      g.append(
        svg("line", {
          x1: px,
          y1: py,
          x2: cleanX,
          y2: cleanY,
          stroke: held ? "var(--copper)" : "var(--line)",
          "stroke-width": held ? 2 : 1,
        }),
      );
      const diamond = svg("path", {
        d: "M0,-5L5,0L0,5L-5,0Z",
        fill: "var(--copper)",
        class: "projection",
      });
      const [fromX, fromY] = point(source[p], 675);
      diamond.style.transform = `translate(${animate ? fromX : px}px,${animate ? fromY : py}px)`;
      g.append(diamond);
      if (animate)
        requestAnimationFrame(() =>
          requestAnimationFrame(() => {
            if (diamond.isConnected)
              diamond.style.transform = `translate(${px}px,${py}px)`;
          }),
        );
    }
    if (p === selected) {
      g.append(
        svg(
          "text",
          { x: sx + 12, y: sy - 12, "font-size": 14 },
          p.replaceAll("_", " "),
        ),
      );
      g.append(
        svg("text", { x: tx + 12, y: ty - 12, "font-size": 14 }, role(p)),
      );
    }
  }
  $("#stage").textContent = [
    `1 / 3 · Available correspondences. ${c.fit.length} fit parts; two withheld.`,
    `2 / 3 · ${condition} authored shifts; target positions are not detector outputs.`,
    `3 / 3 · Saved ${labels[method]} projection; lines show error against clean target annotations.`,
  ][stage];
  $("#part-info").textContent =
    `${selected.replaceAll("_", " ")} · ${role(selected)}. ${a.status === "available" ? "Clean squared error: " + format(a.clean_squared_errors[selected]) : "Fit unavailable"}`;
}
$("#part").onchange = () => {
  stop();
  draw();
};
$("#species").onchange = () => load(pairOptions());
$("#pair").onchange = () => load($("#pair").value);
document.querySelectorAll("input[name=method]").forEach(
  (e) =>
    (e.onchange = () => {
      method = e.value;
      if (payload) render();
    }),
);
document.querySelectorAll("input[name=condition]").forEach(
  (e) =>
    (e.onchange = () => {
      condition = e.value;
      if (payload) render();
    }),
);
$("#next").onclick = () => {
  stop();
  stage = (stage + 1) % 3;
  draw();
};
$("#play").onclick = (e) => {
  if (timer) {
    stop();
    return;
  }
  if (
    e.detail === 0 ||
    matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    stage = (stage + 1) % 3;
    draw();
    return;
  }
  stage = 0;
  draw();
  $("#play").textContent = "Stop alignment";
  timer = setInterval(() => {
    stage++;
    draw(stage === 2);
    if (stage === 2) stop();
  }, 1000);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((es) => {
  if (!es[0].isIntersecting) stop();
}).observe($("#geometry"));
matchMedia("(prefers-reduced-motion: reduce)").addEventListener(
  "change",
  () => {
    stop();
    stage = 2;
    if (payload) draw();
  },
);
$("#notes").onclick = () => {
  if (!payload) return;
  stop();
  draw();
  $("#note-key").textContent = key();
  $("#note-text").value = notes[key()] || "";
  $("#note-dialog").showModal();
};
$("#save").onclick = () => {
  notes[key()] = $("#note-text").value;
  try {
    localStorage.setItem("pose-pair-notes", JSON.stringify(notes));
  } catch {
    $("#export-status").textContent =
      "Storage unavailable; notes kept for this visit only.";
  }
};
$("#export").onclick = () => {
  if (!payload) return;
  stop();
  const data = {
    project: "Pose Pair",
    scope: study.scope,
    source_revision: study.source_revision,
    input: payload.input,
    condition,
    method,
    recorded_condition: payload.result.conditions[condition],
    notes: notes[key()] || "",
  };
  const u = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2) + "\n"], {
      type: "application/json",
    }),
  );
  const a = document.createElement("a");
  a.href = u;
  a.download = `pose-pair-${payload.input.id}-${condition}-${method}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 1000);
  $("#export-status").textContent =
    "Export requested. Check browser downloads.";
};
async function init() {
  try {
    study = await json("study.json");
    const u = new URL(location.href),
      entry =
        study.cases.find((x) => x.id === u.searchParams.get("pair")) ||
        study.cases[0];
    method = Object.hasOwn(labels, u.searchParams.get("method"))
      ? u.searchParams.get("method")
      : "trimmed";
    condition = ["0", "1", "2"].includes(u.searchParams.get("condition"))
      ? u.searchParams.get("condition")
      : "2";
    const species = [
      ...new Map(study.cases.map((x) => [x.species, x])).values(),
    ].sort((a, b) => a.name.localeCompare(b.name));
    $("#species").replaceChildren(
      ...species.map((x) => new Option(x.name, String(x.species))),
    );
    $("#species").value = entry.species;
    pairOptions(entry.id);
    $("#app").hidden = false;
    bars(
      $("#cohort-chart"),
      ["0", "1", "2"].flatMap((c) =>
        Object.entries(labels).map(([m, name]) => ({
          name: `${c} shifts · ${name}`,
          method: m,
          value: study.summary.arms[`('${c}', '${m}')`].mean,
        })),
      ),
    );
    const table = document.createElement("table");
    table.innerHTML =
      '<caption>Whole-cohort held-out mean squared error</caption><thead><tr><th scope="col">Shifted fit points</th><th scope="col">Ordinary</th><th scope="col">Huber</th><th scope="col">Trimmed</th></tr></thead>';
    const body = document.createElement("tbody");
    for (const c of ["0", "1", "2"]) {
      const tr = document.createElement("tr");
      for (const text of [
        c,
        ...Object.keys(labels).map((m) =>
          format(study.summary.arms[`(\'${c}\', \'${m}\')`].mean),
        ),
      ]) {
        const td = document.createElement("td");
        td.textContent = text;
        tr.append(td);
      }
      body.append(tr);
    }
    table.append(body);
    $("#totals").replaceChildren(table);
    await load(entry.id);
  } catch (e) {
    fail(e.message + ". Study index unavailable.", init);
  }
}
init();

new ResizeObserver(() => {
  if (payload) {
    stop();
    draw();
  }
}).observe($("#geometry"));
