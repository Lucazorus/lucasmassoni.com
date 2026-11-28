"use client";

import { useEffect, useRef, useState } from "react";

// Film au défilement : une séquence d'images Blender dans une scène sticky.
// Le défilement fait avancer le film (et le rembobine en remontant). Le film
// ralentit pendant la lecture d'une plaque et accélère entre deux plaques.
// Chaque plaque est reliée par un trait au point de la scène qu'elle décrit ;
// les points sont projetés image par image depuis Blender (reperes_*.json).

const N = 360;
const FORMATS = {
  d: { w: 1440, h: 810 },
  m: { w: 640, h: 1280 },
};
// Images de lecture de chaque moment (le film y ralentit)
const WINDOWS = [[0, 26], [50, 72], [88, 112], [136, 167], [178, 200], [212, 243], [262, 286], [298, 326], [340, 359]];
// Côté de la plaque sur ordinateur (sur téléphone, toujours en bas)
const SIDES = ["left", "left", "right", "left", "right", "left", "right", "left", "left"];
const ZONE_COLORS = ["#6fafac", "#9ccab8", "#f2a516", "#6f9caf"];
const SLOW = 3; // une image de lecture demande 4 fois plus de défilement
const FILM_SCREENS = 9; // longueur du film, en hauteurs d'écran
const FADE = 7; // images de fondu avant et après chaque fenêtre

const pad = (f) => String(f).padStart(3, "0");
const src = (fmt, f) => `/film/${fmt}/${pad(f)}.webp`;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const smooth = (a, b, x) => {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
const pickFormat = () => (window.innerWidth / window.innerHeight <= 17 / 20 ? "m" : "d");

// Abscisse cumulée de chaque image : la courbe défilement → image.
function buildCumul() {
  const w = new Float64Array(N);
  for (let f = 0; f < N; f++) {
    let s = 0;
    for (const [a, b] of WINDOWS) s = Math.max(s, smooth(a - 5, a, f) * (1 - smooth(b, b + 5, f)));
    w[f] = 1 + SLOW * s;
  }
  const c = new Float64Array(N);
  for (let f = 1; f < N; f++) c[f] = c[f - 1] + 0.5 * (w[f - 1] + w[f]);
  return c;
}

function frameAt(cumul, p) {
  const target = p * cumul[N - 1];
  let lo = 0, hi = N - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (cumul[mid] <= target) lo = mid; else hi = mid;
  }
  const span = cumul[hi] - cumul[lo] || 1;
  return lo + clamp((target - cumul[lo]) / span, 0, 1);
}

export default function ScrollFilm({ film, hero }) {
  const wrapRef = useRef(null);
  const stickyRef = useRef(null);
  const canvasRef = useRef(null);
  const svgRef = useRef(null);
  const plateRefs = useRef([]);
  const zoneRefs = useRef([]);
  const [fmt, setFmt] = useState("d");
  const filmRef = useRef(film);
  filmRef.current = film;

  useEffect(() => {
    const onResize = () => setFmt(pickFormat());
    onResize();
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  useEffect(() => {
    const wrap = wrapRef.current, sticky = stickyRef.current, canvas = canvasRef.current, svg = svgRef.current;
    if (!wrap || !canvas) return;
    const ctx = canvas.getContext("2d");
    const { w: IW, h: IH } = FORMATS[fmt];
    const cumul = buildCumul();
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    let alive = true;
    let reperes = null;
    const imgs = new Array(N).fill(null);
    const queued = new Uint8Array(N);
    const queue = [];
    let active = 0;
    let started = false;

    // --- Chargement : d'abord une image sur 32, puis de plus en plus fin
    const order = [];
    for (const step of [32, 16, 8, 4, 2, 1]) for (let f = 0; f < N; f += step) if (!order.includes(f)) order.push(f);
    order.push(N - 1);
    const want = (f, urgent) => {
      if (f < 0 || f >= N || queued[f]) return;
      queued[f] = 1;
      if (urgent) queue.unshift(f); else queue.push(f);
    };
    const pump = () => {
      while (alive && active < 6 && queue.length) {
        const f = queue.shift();
        active++;
        const img = new Image();
        img.decoding = "async";
        img.src = src(fmt, f);
        const done = () => { active--; pump(); };
        img.decode().then(() => {
          if (!alive) return;
          imgs[f] = img;
          if (Math.abs(f - u) < 40) { needDraw = true; kick(); }
          done();
        }).catch(done);
      }
    };
    const start = () => {
      if (started) return;
      started = true;
      order.forEach((f) => want(f));
      pump();
      fetch(`/film/reperes_${fmt}.json`).then((r) => r.json()).then((j) => { if (alive) { reperes = j.reperes; needDraw = true; kick(); } }).catch(() => {});
    };
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) start(); }, { rootMargin: "100% 0px" });
    io.observe(wrap);

    // --- Taille du canvas et calcul « cover »
    let cw = 0, ch = 0, scale = 1, ox = 0, oy = 0;
    const resize = () => {
      const r = sticky.getBoundingClientRect();
      cw = r.width; ch = r.height;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(cw * dpr);
      canvas.height = Math.round(ch * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.imageSmoothingQuality = "high";
      scale = Math.max(cw / IW, ch / IH);
      ox = (cw - IW * scale) / 2;
      oy = (ch - IH * scale) / 2;
      svg.setAttribute("viewBox", `0 0 ${cw} ${ch}`);
      needDraw = true;
      kick();
    };
    const toScreen = (p) => [ox + p[0] * IW * scale, oy + p[1] * IH * scale];

    // --- Position de défilement → image visée
    let target = 0, u = 0, heroOut = 0, shown = -1, needDraw = true, raf = 0, veil = -1;
    const measure = () => {
      const r = wrap.getBoundingClientRect();
      const vh = window.innerHeight;
      const run = r.height - vh - vh * 0.6;
      const y = -r.top;
      heroOut = clamp(y / (vh * 0.7), 0, 1);
      const p = clamp((y - vh * 0.6) / run, 0, 1);
      target = frameAt(cumul, p);
      const fi = Math.round(target);
      if (!imgs[fi] && started) { for (let d = 3; d >= 0; d--) { want(fi + d, true); want(fi - d, true); } pump(); }
    };

    const nearest = (f) => {
      for (let d = 0; d < 48; d++) {
        if (imgs[f - d]) return imgs[f - d];
        if (imgs[f + d]) return imgs[f + d];
      }
      return null;
    };

    const setLine = (g, on, x1, y1, x2, y2, o) => {
      g.style.opacity = on ? o : 0;
      if (!on) return;
      for (const l of g.querySelectorAll("line")) {
        l.setAttribute("x1", x1); l.setAttribute("y1", y1); l.setAttribute("x2", x2); l.setAttribute("y2", y2);
      }
      for (const c of g.querySelectorAll("circle")) { c.setAttribute("cx", x2); c.setAttribute("cy", y2); }
    };

    // Trait d'une plaque vers son repère : depuis le bord de la plaque qui fait face à la scène
    const link = (g, rect, pt, side, o, startX) => {
      if (!pt || o < 0.02) return setLine(g, false);
      const [x, y] = toScreen(pt);
      const inView = x > 8 && x < cw - 8 && y > 64 && y < ch - 8;
      if (fmt === "m") {
        const sx = clamp(startX ?? x, rect.left + 18, rect.right - 18);
        const ok = inView && y < rect.top - 28;
        return setLine(g, ok, sx, rect.top, x, y, o);
      }
      const ex = side === "left" ? rect.right : rect.left;
      const ok = inView && (side === "left" ? x > ex + 36 : x < ex - 36);
      const sy = clamp(y, rect.top + 22, rect.bottom - 22);
      return setLine(g, ok, ex, sy, x, y, o);
    };

    const draw = () => {
      const f = clamp(Math.round(u), 0, N - 1);
      if (f !== shown || needDraw) {
        const img = nearest(f);
        if (img) {
          ctx.drawImage(img, ox, oy, IW * scale, IH * scale);
          shown = f;
        }
      }
      needDraw = false;
      // Voile en haut de la scène (CSS --film-veil) : il cache les noms de
      // secteurs collés au bord des premières images, puis s'efface quand ils
      // sont sortis du cadre, pour ne rien masquer au milieu du film.
      const v = Math.round((1 - smooth(30, 40, shown)) * 100) / 100;
      if (v !== veil) { veil = v; sticky.style.setProperty("--film-veil", v); }
      const sr = sticky.getBoundingClientRect();
      const lines = svg.querySelectorAll(":scope > g");
      filmRef.current.moments.forEach((m, i) => {
        const el = plateRefs.current[i];
        if (!el) return;
        const [a, b] = WINDOWS[i];
        let o = i === 0 ? smooth(0.45, 0.95, heroOut) : smooth(a - FADE, a, u);
        if (i < WINDOWS.length - 1) o *= 1 - smooth(b, b + FADE, u);
        el.style.opacity = o;
        el.style.setProperty("--lift", `${(1 - o) * 14}px`);
        el.style.pointerEvents = o > 0.5 ? "auto" : "none";
        if (!reperes) return;
        const pr = el.getBoundingClientRect();
        const rect = { left: pr.left - sr.left, right: pr.right - sr.left, top: pr.top - sr.top, bottom: pr.bottom - sr.top };
        if (m.anchor) {
          link(lines[i], rect, reperes[m.anchor]?.[f], SIDES[i], o);
        } else if (m.zones) {
          m.zones.forEach((z, j) => {
            const lab = zoneRefs.current[j];
            const g = svg.querySelector(`[data-zone="${j}"]`);
            if (!lab || !g) return;
            const lr = lab.getBoundingClientRect();
            const zr = { left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom };
            if (fmt === "d") { zr.top = lr.top - sr.top; zr.bottom = lr.bottom - sr.top; }
            const startX = lr.left - sr.left + 10 + (j > 1 ? 14 : 0);
            link(g, zr, reperes[z.anchor]?.[f], "left", o * smooth(334 + j * 4, 340 + j * 4, u), startX);
          });
        }
      });
    };

    const tick = () => {
      raf = 0;
      measure();
      const d = target - u;
      u = reduced || Math.abs(d) < 0.02 ? target : u + d * 0.2;
      draw();
      if (u !== target) kick();
    };
    function kick() { if (!raf && alive) raf = requestAnimationFrame(tick); }

    const onScroll = () => kick();
    const ro = new ResizeObserver(resize);
    ro.observe(sticky);
    window.addEventListener("scroll", onScroll, { passive: true });
    resize();
    measure();
    u = target;
    kick();

    return () => {
      alive = false;
      io.disconnect();
      ro.disconnect();
      window.removeEventListener("scroll", onScroll);
      if (raf) cancelAnimationFrame(raf);
    };
  }, [fmt]);

  const zonesMoment = film.moments.findIndex((m) => m.zones);

  return (
    <section ref={wrapRef} className="film" style={{ "--film-screens": FILM_SCREENS }} aria-label={film.label} data-format={fmt}>
      <div ref={stickyRef} className="film-sticky">
        <canvas ref={canvasRef} className="film-canvas" aria-hidden="true" />
        <svg ref={svgRef} className="film-traits" aria-hidden="true">
          {film.moments.map((m, i) => (
            <g key={i} className="film-trait" style={{ opacity: 0 }}>
              {m.anchor && (
                <>
                  <line className="film-trait-halo" />
                  <line className="film-trait-line" />
                  <circle className="film-point-halo" r="11" />
                  <circle className="film-point" r="3.5" />
                </>
              )}
            </g>
          ))}
          {film.moments[zonesMoment]?.zones.map((z, j) => (
            <g key={`z${j}`} data-zone={j} className="film-trait" style={{ opacity: 0, "--trait": ZONE_COLORS[j] }}>
              <line className="film-trait-halo" />
              <line className="film-trait-line" />
              <circle className="film-point-halo" r="11" />
              <circle className="film-point" r="3.5" />
            </g>
          ))}
        </svg>
        <ol className="film-plates">
          {film.moments.map((m, i) => (
            <li
              key={i}
              ref={(el) => (plateRefs.current[i] = el)}
              className={`film-plate is-${SIDES[i]}${m.zones ? " is-zones" : ""}${m.text.length < 110 ? " is-narrow" : ""}`}
              style={{ opacity: 0 }}
            >
              <h2 className="film-plate-title">{m.title}</h2>
              <p className="film-plate-text">{m.text}</p>
              {m.zones && (
                <ul className="film-zones">
                  {m.zones.map((z, j) => (
                    <li key={z.anchor} ref={(el) => (zoneRefs.current[j] = el)}>
                      <a href={z.href} className="film-zone" style={{ "--trait": ZONE_COLORS[j] }}>
                        <i aria-hidden="true" />
                        {z.label}
                      </a>
                    </li>
                  ))}
                </ul>
              )}
            </li>
          ))}
        </ol>
      </div>
      <div className="film-hero">{hero}</div>
    </section>
  );
}
