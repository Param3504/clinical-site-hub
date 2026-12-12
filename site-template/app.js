(function () {
  var app = document.getElementById("app");
  var out = { galleries: {} };
  var observer = null;
  var FALLBACK = "data:image/svg+xml;utf8," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540"><rect width="960" height="540" fill="#e2e8f0"/><text x="480" y="280" text-anchor="middle" font-family="Arial" font-size="28" fill="#64748b">Image unavailable</text></svg>');

  function applyMeta(cfg) {
    document.title = cfg.meta.title;
    if (cfg.meta.language) document.documentElement.lang = cfg.meta.language;
    if (cfg.meta.description) {
      var desc = document.querySelector('meta[name="description"]');
      if (!desc) {
        desc = document.createElement("meta");
        desc.name = "description";
        document.head.appendChild(desc);
      }
      desc.content = cfg.meta.description;
    }
    if (cfg.meta.favicon && cfg.meta.favicon.src) {
      var icon = document.querySelector('link[rel="icon"]');
      if (!icon) {
        icon = document.createElement("link");
        icon.rel = "icon";
        document.head.appendChild(icon);
      }
      icon.href = cfg.meta.favicon.src;
    }
    if (cfg.theme) {
      document.documentElement.style.setProperty("--accent", cfg.theme.accent);
      document.documentElement.style.setProperty("--accent-soft", cfg.theme.accentSoft);
    }
  }

  function watchNav() {
    if (observer) observer.disconnect();
    var links = Array.prototype.slice.call(document.querySelectorAll("[data-nav]"));
    var targets = links.map(function (a) { return document.getElementById(a.getAttribute("data-nav")); }).filter(Boolean);
    if (!("IntersectionObserver" in window) || !targets.length) return;
    observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) {
          if (a.getAttribute("data-nav") === en.target.id) a.setAttribute("aria-current", "true");
          else a.removeAttribute("aria-current");
        });
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    targets.forEach(function (t) { observer.observe(t); });
  }

  function mount(cfg) {
    var y = window.scrollY;
    out = window.Components.render(cfg);
    applyMeta(cfg);
    app.innerHTML = out.html;
    window.scrollTo(0, y);
    watchNav();
  }

  document.addEventListener("error", function (e) {
    var t = e.target;
    if (t && t.tagName === "IMG" && t.src !== FALLBACK) t.src = FALLBACK;
  }, true);

  var box = document.createElement("dialog");
  box.className = "lightbox";
  box.innerHTML = '<figure><button class="x" aria-label="Close">&times;</button><button class="nv prev" aria-label="Previous">&lsaquo;</button><img alt=""><button class="nv next" aria-label="Next">&rsaquo;</button><figcaption></figcaption></figure>';
  document.body.appendChild(box);
  var list = [];
  var idx = 0;

  function show(i) {
    idx = (i + list.length) % list.length;
    var it = list[idx];
    box.querySelector("img").src = it.src;
    box.querySelector("img").alt = it.alt || "";
    box.querySelector("figcaption").textContent = it.caption || "";
  }

  box.querySelector(".x").onclick = function () { box.close(); };
  box.querySelector(".prev").onclick = function () { show(idx - 1); };
  box.querySelector(".next").onclick = function () { show(idx + 1); };
  box.addEventListener("click", function (e) { if (e.target === box) box.close(); });
  box.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") show(idx - 1);
    if (e.key === "ArrowRight") show(idx + 1);
  });

  document.addEventListener("click", function (e) {
    var g = e.target.closest("[data-gallery]");
    if (g) {
      list = out.galleries[g.getAttribute("data-gallery")] || [];
      if (!list.length) return;
      show(parseInt(g.getAttribute("data-i"), 10));
      if (box.showModal) box.showModal();
      return;
    }
    var b = e.target.closest("[data-book]");
    if (b) {
      var sel = document.querySelector("#book-form select[name=hospital]");
      if (sel) sel.value = b.getAttribute("data-book");
      var c = document.getElementById("contact");
      if (c) c.scrollIntoView({ behavior: "smooth" });
    }
  });

  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (!form || form.id !== "book-form") return;
    e.preventDefault();
    var msg = document.getElementById("book-msg");
    var ok = form.elements.name.value.trim() && form.elements.phone.value.trim();
    msg.className = "notice";
    msg.textContent = ok ? form.getAttribute("data-ok") : form.getAttribute("data-err");
  });

  window.addEventListener("message", function (e) {
    var d = e.data;
    if (!d) return;
    if (d.type === "scroll-to") {
      var el = document.getElementById(d.id);
      if (el) el.scrollIntoView({ behavior: d.instant ? "auto" : "smooth" });
    } else if (d.type === "config" && d.config) {
      mount(d.config);
    }
  });

  mount(window.SITE_CONFIG);
})();
