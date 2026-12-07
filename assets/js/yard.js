// The yard page: meadow timeline controls, the current chapter in the menu,
// the clickable bed map and the bloom calendar filter. Everything on the page
// still works without this script; it just shows more at once.
(() => {
  const motion = matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
  const mark = (el, on) => (on ? el.setAttribute("aria-current", "true") : el.removeAttribute("aria-current"));

  // Meadow timeline: a scroll-snapping strip of photos, plus arrows and dots.
  document.querySelectorAll("[data-timeline]").forEach((tl) => {
    const strip = tl.querySelector(".tl__frames");
    const count = strip.children.length;
    const controls = tl.querySelector(".tl__controls");
    const stops = [...controls.querySelectorAll("[data-i]")];
    const [prev, next] = controls.querySelectorAll("[data-step]");
    const at = () => Math.round(strip.scrollLeft / strip.clientWidth);
    const go = (i) => strip.scrollTo({ left: Math.max(0, Math.min(count - 1, i)) * strip.clientWidth, behavior: motion });
    const sync = () => {
      const i = at();
      stops.forEach((b, j) => mark(b, j === i));
      prev.disabled = i === 0;
      next.disabled = i === count - 1;
    };
    controls.hidden = false;
    stops.forEach((b) => b.addEventListener("click", () => go(+b.dataset.i)));
    [prev, next].forEach((b) => b.addEventListener("click", () => go(at() + +b.dataset.step)));
    let frame;
    strip.addEventListener("scroll", () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(sync);
    });
    sync();
  });

  // Chapter menu: mark the chapter being read.
  const links = new Map([...document.querySelectorAll(".toc a")].map((a) => [a.hash.slice(1), a]));
  if (links.size && "IntersectionObserver" in window) {
    const seen = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) links.forEach((a, id) => mark(a, id === e.target.id));
        });
      },
      { rootMargin: "-20% 0px -70% 0px" }
    );
    links.forEach((_, id) => {
      const ch = document.getElementById(id);
      if (ch) seen.observe(ch);
    });
  }

  // Bed map: show one bed's plants at a time.
  const map = document.querySelector("[data-bedmap]");
  if (map) {
    const lists = [...map.querySelectorAll(".bedlist")];
    const panel = map.querySelector(".beds");
    const show = (key) => {
      lists.forEach((l) => (l.hidden = l.id !== "bed-" + key));
      map.querySelectorAll("[data-bed]").forEach((b) => mark(b, b.dataset.bed === key));
      panel.scrollTop = 0;
    };
    map.addEventListener("click", (e) => {
      const bed = e.target.closest("[data-bed]");
      if (!bed) return;
      e.preventDefault();
      show(bed.dataset.bed);
      // On narrow screens the list sits under the map, out of sight.
      if (panel.getBoundingClientRect().top > innerHeight * 0.6) panel.scrollIntoView({ behavior: motion, block: "start" });
    });
    // "See them all" links elsewhere on the page.
    document.querySelectorAll("[data-bed-link]").forEach((a) =>
      a.addEventListener("click", (e) => {
        e.preventDefault();
        show(a.dataset.bedLink);
        map.scrollIntoView({ behavior: motion, block: "start" });
      })
    );
    const fromHash = location.hash.startsWith("#bed-") && lists.find((l) => "#" + l.id === location.hash);
    show(fromHash ? location.hash.slice(5) : "MDW");
  }

  // Bloom calendar: filter rows by bed and recount each month.
  document.querySelectorAll("[data-calendar]").forEach((cal) => {
    const select = cal.querySelector("select");
    const rows = [...cal.querySelectorAll("tbody tr")];
    const foot = [...cal.querySelectorAll("tfoot td")];
    const total = cal.querySelector(".cal__count");
    const inBed = (row, key) => row.dataset.beds.split(" ").includes(key);
    const tally = (shown) => foot.map((_, m) => shown.filter((r) => r.cells[m + 1].firstElementChild).length);
    const top = Math.max(1, ...tally(rows));
    [...select.options].forEach((o) => {
      if (o.value && !rows.some((r) => inBed(r, o.value))) o.remove();
    });
    const update = () => {
      const key = select.value;
      const shown = rows.filter((r) => !key || inBed(r, key));
      rows.forEach((r) => (r.hidden = !shown.includes(r)));
      tally(shown).forEach((n, m) => {
        foot[m].querySelector("b").textContent = n;
        foot[m].querySelector("i").style.height = (n * 2.5) / top + "rem";
      });
      total.textContent = shown.length + (shown.length === 1 ? " native plant" : " native plants");
    };
    cal.querySelector(".cal__tools").hidden = false;
    select.addEventListener("change", update);
    update();
  });
})();
