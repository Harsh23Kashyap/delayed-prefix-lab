(() => {
  const $ = (id) => document.getElementById(id);
  const data = window.REPLAY_DATA;
  const names = {
    immediate: "Immediate",
    complete: "Wait-complete",
    fixed: "Fixed timeout",
    forecast: "Forecast + fixed",
    deadline: "Deadline-aware",
  };
  const methods = Object.keys(names);
  const fmt = (n, digits = 0) =>
    Number(n).toLocaleString("en-US", { maximumFractionDigits: digits });
  const esc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  let policy = "deadline",
    queue = "all",
    selected = 0,
    trace = "toolagent",
    demo = "fixed",
    motion = !reduced.matches;
  let frame = 0,
    progress = 0,
    playing = false,
    started = 0,
    sceneAnimations = [];
  const text = (x, y, s, attrs = "") =>
    `<text x="${x}" y="${y}" ${attrs}>${esc(s)}</text>`;
  const rect = (x, y, w, h, attrs = "") =>
    `<rect x="${x}" y="${y}" width="${Math.max(0, w)}" height="${h}" rx="4" ${attrs}/>`;
  const isEditing = () =>
    $("ui-content").getAttribute("contenteditable") === "true";

  function pause() {
    cancelAnimationFrame(frame);
    if (playing && progress < 1 && $("play-status"))
      $("play-status").textContent = "Playback paused";
    playing = false;
    if ($("play")) $("play").textContent = "Play timeline";
  }
  function cancelScene() {
    sceneAnimations.forEach((a) => a.cancel());
    sceneAnimations = [];
  }
  function scene() {
    cancelScene();
    if (!motion || reduced.matches || document.hidden) return;
    const a = document.querySelector(".packet-a"),
      b = document.querySelector(".packet-b"),
      c = document.querySelector(".cache-blocks");
    if (!a || !b || !c) return;
    sceneAnimations = [
      a.animate(
        [
          { transform: "translateX(0)", opacity: 1 },
          { transform: "translateX(200px)", opacity: 1 },
        ],
        { duration: 1400, fill: "none", easing: "cubic-bezier(.22,1,.36,1)" },
      ),
      b.animate(
        [
          { transform: "translateX(0)", opacity: 0.5 },
          { transform: "translateX(0)", opacity: 0.5, offset: 0.55 },
          { transform: "translateX(340px)", opacity: 1 },
        ],
        { duration: 2400, fill: "none", easing: "cubic-bezier(.22,1,.36,1)" },
      ),
      c.animate(
        [{ opacity: 0.3 }, { opacity: 0.3, offset: 0.45 }, { opacity: 1 }],
        { duration: 2000, fill: "none" },
      ),
    ];
  }
  function record() {
    return data.cases[selected];
  }
  function matching() {
    const q = $("search").value.trim();
    return data.cases
      .map((r, i) => ({ r, i }))
      .filter(({ r }) => {
        const a = r.policies.forecast,
          b = r.policies.deadline;
        return (
          (!q || String(r.index).includes(q)) &&
          (queue === "all" ||
            (queue === "changed" && a.miss !== b.miss) ||
            (queue === "work" && a.work !== b.work) ||
            (queue === "timeout" && methods.some((p) => r.policies[p].timeout)))
        );
      });
  }
  function caseList() {
    const matches = matching();
    $("selected-case").hidden = !matches.length;
    $("case-count").textContent =
      `${matches.length} of ${data.cases.length} display cases`;
    if (matches.length && !matches.some((x) => x.i === selected))
      selected = matches[0].i;
    $("case-list").innerHTML = matches.length
      ? matches
          .map(({ r, i }) => {
            const a = r.policies.forecast,
              b = r.policies.deadline;
            const label =
              a.miss && !b.miss
                ? "One miss avoided"
                : !a.miss && b.miss
                  ? "New deadline miss"
                  : a.work !== b.work
                    ? "Computed work changed"
                    : "Reference case";
            return `<button data-case="${i}" aria-pressed="${i === selected}"><span>Request ${r.index}<small>${label}</small></span><span aria-hidden="true">↗</span></button>`;
          })
          .join("")
      : "<p>No saved requests match. Use Reset to restore the queue.</p>";
    methods.forEach((p) =>
      document
        .querySelectorAll(`[data-policy="${p}"]`)
        .forEach((b) => b.setAttribute("aria-pressed", p === policy)),
    );
    renderCase();
  }
  function timeline() {
    const r = record(),
      max = Math.max(5500, ...methods.map((p) => r.policies[p].latency)) * 1.1;
    const x = (t) => 150 + (t / max) * 650;
    let out = rect(148, 35, 655, 275, 'class="timeline-bg"');
    out += `<line x1="${x(5000)}" x2="${x(5000)}" y1="28" y2="305" class="deadline-line"/>`;
    out += text(
      x(5000),
      20,
      "5s deadline",
      'text-anchor="middle" class="quiet"',
    );
    methods.forEach((p, i) => {
      const row = r.policies[p],
        y = 70 + i * 48,
        dim = p === policy ? "" : ' class="row-muted"';
      out +=
        `<g${dim}>` +
        text(0, y + 5, names[p], 'class="timeline-label"') +
        rect(x(0), y - 12, x(row.wait) - x(0), 22, 'class="wait-segment"') +
        rect(
          x(row.wait),
          y - 12,
          x(row.latency) - x(row.wait),
          22,
          'class="compute-segment"',
        ) +
        text(
          808,
          y + 5,
          row.miss ? "Late" : "On time",
          'class="timeline-value"',
        ) +
        "</g>";
    });
    [0, max / 2, max].forEach((t) => {
      out += text(
        x(t),
        338,
        fmt(t, 0) + "ms",
        'text-anchor="middle" class="quiet"',
      );
    });
    out += `<g id="time-cursor" transform="translate(${x(progress * max)},0)"><line y1="34" y2="310" class="time-cursor"/><circle cy="34" r="4" fill="var(--ink)"/></g>`;
    $("timeline").innerHTML = out;
  }
  function renderCase() {
    pause();
    progress = 0;
    const r = record(),
      v = r.policies[policy];
    $("case-title").textContent = `Request ${r.index}`;
    $("case-meta").textContent =
      `${fmt(v.input_tokens)} input tokens · ${r.blocks} full prefix blocks`;
    $("case-readout").innerHTML =
      `<div><strong>${fmt(v.wait, 1)}ms</strong><span>Added wait</span></div><div><strong>${fmt(v.work)}</strong><span>Tokens computed</span></div><div><strong>${v.miss ? "Late" : "On time"}</strong><span>${fmt(v.latency, 1)}ms logical completion</span></div>`;
    $("case-table").innerHTML = methods
      .map((p) => {
        const row = r.policies[p];
        return `<tr><th scope="row">${names[p]}</th><td>${fmt(row.wait, 2)}ms</td><td>${fmt(row.work)}</td><td>${fmt(row.latency, 2)}ms</td><td>${row.miss ? "Missed" : "Met"}</td></tr>`;
      })
      .join("");
    let why =
      v.wait > 0
        ? `This policy waits ${fmt(v.wait, 1)}ms for request ${v.producer}. ${v.timeout ? "The cap expires before that producer finishes, so the request computes using the prefix ready at timeout." : "The producer finishes in time; the request then reuses the ready full blocks."}`
        : "This policy dispatches immediately using the blocks already ready at arrival.";
    why += ` It computes ${fmt(v.work)} tokens and finishes ${fmt(v.latency, 1)}ms after arrival. This is a saved model outcome, not a GPU measurement.`;
    $("case-explanation").textContent = why;
    $("case-json").textContent = JSON.stringify(
      { request: r.index, policy, record: v, producer: r.owners[policy] },
      null,
      2,
    );
    addCopy();
    timeline();
    $("play-status").textContent = "At arrival";
    $("play-time").textContent = "0ms";
  }
  function duration() {
    return (
      Math.max(5500, ...methods.map((p) => record().policies[p].latency)) * 1.1
    );
  }
  function nextEvent() {
    const stops = [
      ...new Set(
        methods.flatMap((p) => [
          record().policies[p].wait,
          record().policies[p].latency,
        ]),
      ),
    ].sort((a, b) => a - b);
    cursor(
      (stops.find((t) => t > progress * duration() + 0.000001) ?? duration()) /
        duration(),
      true,
    );
  }
  function cursor(value, announce = false) {
    progress = Math.max(0, Math.min(1, value));
    const node = $("time-cursor");
    if (node)
      node.setAttribute("transform", `translate(${150 + 650 * progress},0)`);
    $("play-time").textContent = `+${fmt(progress * duration(), 1)}ms`;
    if (announce || progress >= 1)
      $("play-status").textContent =
        progress >= 1
          ? "Replay complete"
          : `At next event, +${fmt(progress * duration(), 1)}ms`;
  }
  function play() {
    if (playing) {
      pause();
      return;
    }
    if (!motion || reduced.matches) {
      cursor(1, true);
      return;
    }
    if (progress >= 1) progress = 0;
    started = performance.now() - progress * 4200;
    playing = true;
    $("play").textContent = "Pause timeline";
    $("play-status").textContent = "Playing saved timeline";
    const tick = (now) => {
      if (!playing) return;
      cursor((now - started) / 4200);
      if (progress < 1) frame = requestAnimationFrame(tick);
      else pause();
    };
    frame = requestAnimationFrame(tick);
  }
  function demoView() {
    const shared = +$("shared").value,
      arrival = +$("arrival").value,
      cap = +$("cap").value;
    const ready = shared * 0.5,
      available = arrival >= ready,
      remaining = Math.max(0, ready - arrival);
    const wait =
      available || demo === "immediate"
        ? 0
        : demo === "complete"
          ? remaining
          : Math.min(cap, remaining);
    const reuse = available || wait >= remaining ? shared : 0,
      work = shared + 512 - reuse,
      latency = wait + work * 0.5;
    $("cap").disabled = demo !== "fixed";
    $("shared-label").textContent = fmt(shared) + " tokens";
    $("arrival-label").textContent = fmt(arrival) + "ms";
    $("cap-label").textContent = fmt(cap) + "ms";
    $("demo-readout").textContent =
      `${fmt(work)} tokens computed · ${fmt(latency)}ms after arrival`;
    $("demo-caption").textContent =
      `${fmt(wait)}ms waiting. ${reuse ? "The full prefix is ready and reused." : "The prefix is still unavailable when computation starts."} Nominal resolution is 500ms per 1,000 tokens. No worker queue or jitter is modeled here.`;
    const max = Math.max(ready, arrival + latency) * 1.15,
      x = (t) => 130 + (t / Math.max(max, 1)) * 500;
    $("demo-svg").innerHTML =
      text(0, 42, "Producer") +
      text(0, 106, "Second request") +
      rect(x(0), 24, x(ready) - x(0), 28, 'class="compute-segment"') +
      rect(
        x(arrival),
        88,
        x(arrival + wait) - x(arrival),
        28,
        'class="wait-segment"',
      ) +
      rect(
        x(arrival + wait),
        88,
        Math.max(2, x(arrival + latency) - x(arrival + wait)),
        28,
        'class="compute-segment"',
      ) +
      text(130, 170, "0ms", 'class="quiet"') +
      text(x(max), 170, fmt(max) + "ms", 'class="quiet" text-anchor="end"');
    document
      .querySelectorAll("[data-demo]")
      .forEach((b) => b.setAttribute("aria-pressed", b.dataset.demo === demo));
  }
  function scenario() {
    const items = data.secondary.filter(
      (s) => s.trace === trace && s.seed === 42,
    );
    if (trace === "toolagent")
      items.push({
        trace,
        rate: 100,
        resolve: 500,
        seed: 42,
        metrics: data.summary.primary,
      });
    let out = text(180, 26, "Arrival rate (requests/second)", 'class="quiet"');
    [1, 10, 100].forEach((rate, i) => {
      out += text(260 + i * 190, 64, String(rate), 'text-anchor="middle"');
    });
    [100, 500, 1000].forEach((resolve, j) => {
      out += text(6, 112 + j * 70, resolve + "ms /1k", 'class="quiet"');
      [1, 10, 100].forEach((rate, i) => {
        const s = items.find((x) => x.rate === rate && x.resolve === resolve),
          delta =
            s.metrics.deadline.computed_tokens -
            s.metrics.forecast.computed_tokens;
        out +=
          rect(
            170 + i * 190,
            82 + j * 70,
            180,
            58,
            `fill="${delta <= 0 ? "var(--raised)" : "var(--surface)"}" stroke="var(--line)"`,
          ) +
          text(
            260 + i * 190,
            118 + j * 70,
            (delta > 0 ? "+" : "") + fmt(delta),
            'text-anchor="middle"',
          );
      });
    });
    $("scenario-chart").innerHTML = out;
    $("scenario-caption").textContent =
      "Deadline-aware minus forecast/fixed computed tokens. Positive means more work under the extension. " +
      (trace === "toolagent"
        ? "The primary cell (100 requests/s, 500ms/1k) is included for context."
        : "These whole-trace checks are secondary and use frozen Tool-Agent development choices.");
    $("scenario-table").innerHTML =
      '<table><caption>Secondary settings, unchanged caps; logical times only</caption><thead><tr><th scope="col">Rate</th><th scope="col">Resolve</th><th scope="col">Forecast work</th><th scope="col">Deadline work</th><th scope="col">Forecast misses</th><th scope="col">Deadline misses</th></tr></thead><tbody>' +
      items
        .sort((a, b) => a.rate - b.rate || a.resolve - b.resolve)
        .map(
          (s) =>
            `<tr><td>${s.rate}/s</td><td>${s.resolve}ms/1k</td><td>${fmt(s.metrics.forecast.computed_tokens)}</td><td>${fmt(s.metrics.deadline.computed_tokens)}</td><td>${fmt(s.metrics.forecast.deadline_misses)}</td><td>${fmt(s.metrics.deadline.deadline_misses)}</td></tr>`,
        )
        .join("") +
      "</tbody></table>";
    document
      .querySelectorAll("[data-trace]")
      .forEach((b) =>
        b.setAttribute("aria-pressed", b.dataset.trace === trace),
      );
  }
  function addCopy() {
    document.querySelectorAll("#ui-content pre").forEach((pre) => {
      if (pre.querySelector("button")) return;
      const b = document.createElement("button");
      b.textContent = "Copy saved evidence";
      b.dataset.copy = "true";
      pre.prepend(b);
    });
  }
  function download() {
    const blob = new Blob(
      [
        JSON.stringify(
          {
            scope: data.summary.scope,
            request: record(),
            selected_policy: policy,
          },
          null,
          2,
        ),
      ],
      { type: "application/json" },
    );
    const url = URL.createObjectURL(blob),
      a = document.createElement("a");
    a.href = url;
    a.download = `prefix-request-${record().index}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  if (!data?.cases?.length) {
    $("data-status").innerHTML =
      'Saved results could not load. <button id="reload-data">Reload saved results</button>';
    document.addEventListener("click", (e) => {
      if (e.target.id === "reload-data") location.reload();
    });
    return;
  }
  selected = Math.max(
    0,
    data.cases.findIndex(
      (c) => c.policies.forecast.work !== c.policies.deadline.work,
    ),
  );
  $("app").hidden = false;
  $("data-status").hidden = true;
  document.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b || !b.closest("#ui-content") || isEditing()) return;
    if (b.dataset.policy) {
      policy = b.dataset.policy;
      caseList();
    } else if (b.dataset.case) {
      selected = +b.dataset.case;
      caseList();
    } else if (b.dataset.queue) {
      queue = b.dataset.queue;
      document
        .querySelectorAll("[data-queue]")
        .forEach((x) =>
          x.setAttribute("aria-pressed", x.dataset.queue === queue),
        );
      caseList();
    } else if (b.dataset.demo) {
      demo = b.dataset.demo;
      demoView();
    } else if (b.dataset.trace) {
      trace = b.dataset.trace;
      scenario();
    } else if (b.dataset.copy) {
      navigator.clipboard
        .writeText(b.parentElement.textContent.replace(b.textContent, ""))
        .then(() => {
          b.textContent = "Copied";
        })
        .catch(() => {
          b.textContent = "Select and copy the text";
        });
    } else if (b.id === "reset-search") {
      $("search").value = "";
      queue = "all";
      document
        .querySelectorAll("[data-queue]")
        .forEach((x) =>
          x.setAttribute("aria-pressed", x.dataset.queue === "all"),
        );
      caseList();
      $("search").focus();
    } else if (b.id === "play") play();
    else if (b.id === "step") {
      pause();
      nextEvent();
    } else if (b.id === "restart") {
      pause();
      cursor(0, true);
    } else if (b.id === "export") download();
    else if (b.id === "hero-replay") scene();
    else if (b.id === "motion") {
      motion = !motion;
      pause();
      b.textContent = motion ? "Pause motion" : "Motion paused";
      b.setAttribute("aria-pressed", !motion);
      if (!motion) cancelScene();
    } else if (b.id === "theme") {
      const light = document.documentElement.classList.toggle("light");
      b.textContent = light ? "Dark theme" : "Light theme";
      try {
        localStorage.setItem("prefix-theme", light ? "light" : "dark");
      } catch {}
    }
  });
  document.addEventListener("input", (e) => {
    if (isEditing()) return;
    if (e.target.id === "search") caseList();
    if (["shared", "arrival", "cap"].includes(e.target.id)) demoView();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      pause();
      sceneAnimations.forEach((a) => a.pause());
    }
  });
  reduced.addEventListener("change", () => {
    $("motion").disabled = reduced.matches;
    if (reduced.matches) {
      motion = false;
      pause();
      cancelScene();
      $("motion").textContent = "System motion reduced";
      $("motion").setAttribute("aria-pressed", "true");
    } else {
      $("motion").textContent = "Motion paused";
    }
  });
  document.addEventListener("ui-content-restored", () => {
    pause();
    cancelScene();
    addCopy();
  });
  const observer = new IntersectionObserver(
    (entries) =>
      entries.forEach((entry) => {
        if (!entry.isIntersecting) {
          if (entry.target.id === "selected-case") pause();
          else sceneAnimations.forEach((a) => a.pause());
        }
      }),
    { threshold: 0.1 },
  );
  observer.observe($("selected-case"));
  observer.observe(document.querySelector(".hero-instrument"));
  try {
    if (localStorage.getItem("prefix-theme") === "light") {
      document.documentElement.classList.add("light");
      $("theme").textContent = "Dark theme";
    }
  } catch {}
  if (!motion) {
    $("motion").textContent = reduced.matches
      ? "System motion reduced"
      : "Motion paused";
    $("motion").disabled = reduced.matches;
    $("motion").setAttribute("aria-pressed", "true");
  }
  caseList();
  demoView();
  scenario();
  scene();
})();
