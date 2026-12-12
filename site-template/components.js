(function () {
  var ICONS = {
    heart: '<path d="M12 21s-7-4.5-9.3-9A5.3 5.3 0 0 1 12 6a5.3 5.3 0 0 1 9.3 6c-2.3 4.5-9.3 9-9.3 9z"/>',
    bone: '<path d="M7 7a2.5 2.5 0 1 0-3 3.5A2.5 2.5 0 1 0 6.5 13l4.5 4.5a2.5 2.5 0 1 0 3.5 2.5 2.5 2.5 0 1 0 3-3.5A2.5 2.5 0 1 0 17.5 11L13 6.5A2.5 2.5 0 1 0 7 7z"/>',
    baby: '<circle cx="12" cy="10" r="6"/><path d="M9.5 10h.01M14.5 10h.01M10 13c1 .8 3 .8 4 0M12 4c0-1.5 1-2 2-2"/>',
    flask: '<path d="M9 3h6M10 3v6L4.5 19a2 2 0 0 0 1.8 3h11.4a2 2 0 0 0 1.8-3L14 9V3"/><path d="M7.5 15h9"/>',
    brain: '<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 6 1V4a3 3 0 0 0-3 0zM15 4a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-6 1V4a3 3 0 0 1 3 0z"/>',
    pulse: '<path d="M3 12h4l2-6 4 12 2-6h6"/>',
    phone: '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    cal: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'
  };

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function arr(a) { return Array.isArray(a) ? a : []; }

  function initials(name) {
    return String(name || "").replace(/^Dr\.?\s*/i, "").split(/\s+/).slice(0, 2).map(function (p) { return p[0]; }).join("").toUpperCase();
  }

  function Icon(name) {
    return ICONS[name] ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICONS[name] + "</svg>" : "";
  }

  function Img(i, cls, eager) {
    if (!i || !i.src) return "";
    return "<img" + (cls ? ' class="' + esc(cls) + '"' : "") + ' src="' + esc(i.src) + '" alt="' + esc(i.alt || "") + '"' + (i.width > 0 && i.height > 0 ? ' width="' + Math.round(i.width) + '" height="' + Math.round(i.height) + '"' : "") + (eager ? ' fetchpriority="high"' : ' loading="lazy" decoding="async"') + ">";
  }

  function Button(b, cls) {
    if (!b || !b.label) return "";
    return '<a class="btn ' + esc(cls || "") + '" href="#' + esc(b.target || "") + '">' + esc(b.label) + "</a>";
  }

  function SectionHead(p) {
    return '<div class="sec-head">' +
      (p.eyebrow ? '<div class="eyebrow">' + esc(p.eyebrow) + "</div>" : "") +
      (p.title ? "<h2>" + esc(p.title) + "</h2>" : "") +
      (p.text ? '<p class="muted">' + esc(p.text) + "</p>" : "") + "</div>";
  }

  function Section(sec, cls, inner, style) {
    return "<section" + (sec.id ? ' id="' + esc(sec.id) + '"' : "") + ' class="' + cls + '"' + (style || "") + ">" + inner + "</section>";
  }

  function Chips(list) {
    return '<ul class="chips">' + arr(list).map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>";
  }

  function BrandMark(logo) {
    if (logo && logo.src) return Img(logo, "logo", true);
    return '<svg viewBox="0 0 32 32" fill="currentColor" aria-hidden="true"><rect x="12" y="3" width="8" height="26" rx="2"/><rect x="3" y="12" width="26" height="8" rx="2"/></svg>';
  }

  function Topbar(sec) {
    var p = sec.props;
    return '<div class="topbar"><div class="wrap"><span>' + esc(p.left) + "</span><span><b>" + esc(p.emergencyLabel) + "</b> " + esc(p.emergencyNumber) + "</span></div></div>";
  }

  function Navbar(sec, ctx) {
    var p = sec.props;
    var links = ctx.nav.map(function (n) { return '<li><a href="#' + esc(n.id) + '" data-nav="' + esc(n.id) + '">' + esc(n.label) + "</a></li>"; }).join("");
    return '<header class="nav"><div class="wrap"><a class="brand" href="#' + esc(ctx.firstId) + '">' + BrandMark(p.logo) + esc(p.brand) + "</a><nav aria-label=\"Main\"><ul>" + links + "</ul></nav>" + Button(p.cta, "") + "</div></header>";
  }

  function Hero(sec) {
    var p = sec.props;
    return Section(sec, "hero",
      '<div class="wrap"><div><div class="eyebrow">' + esc(p.eyebrow) + "</div><h1>" + esc(p.title) + '</h1><p class="lead">' + esc(p.text) + '</p><div class="actions">' + Button(p.primary, "") + Button(p.secondary, "ghost") + "</div></div><figure>" + Img(p.image, "", true) + "</figure></div>");
  }

  function Stats(sec) {
    return '<div class="wrap"><div class="stats">' + arr(sec.props.items).map(function (s) {
      return '<div class="stat"><b>' + esc(s.value) + "</b><span>" + esc(s.label) + "</span></div>";
    }).join("") + "</div></div>";
  }

  function Services(sec) {
    var p = sec.props;
    return Section(sec, "block", '<div class="wrap">' + SectionHead(p) + '<div class="grid cols-3">' + arr(p.items).map(function (s) {
      return '<div class="card service"><div class="ico">' + Icon(s.icon) + "</div><h3>" + esc(s.title) + "</h3><p>" + esc(s.text) + "</p></div>";
    }).join("") + "</div></div>");
  }

  function HospitalCards(sec, ctx) {
    var p = sec.props;
    var items = arr(p.items).length ? p.items : ctx.hospitals.map(function (h) {
      return { target: h.id, name: h.props.name, kind: h.props.kind, tagline: h.props.tagline, image: h.props.banner, accent: h.props.accent, accentSoft: h.props.accentSoft, meta: arr(h.props.facts).slice(0, 2).map(function (f) { return f.value + " " + f.label.toLowerCase(); }) };
    });
    return Section(sec, "block", '<div class="wrap">' + SectionHead(p) + '<div class="grid cols-2">' + items.map(function (h) {
      return '<a class="card hcard" href="#' + esc(h.target) + '" style="--accent:' + esc(h.accent) + ";--accent-soft:" + esc(h.accentSoft) + '"><div class="img">' + Img(h.image) + '</div><div class="body"><span class="pill">' + esc(h.kind) + "</span><h3>" + esc(h.name) + '</h3><p class="muted">' + esc(h.tagline) + '</p><div class="meta">' + arr(h.meta).map(function (m) { return "<span>" + esc(m) + "</span>"; }).join("") + '<span class="go">View details &rarr;</span></div></div></a>';
    }).join("") + "</div></div>");
  }

  function HospitalBanner(h) {
    var a = h.actions || {};
    return '<div class="banner">' + Img(h.banner, "", true) + '<div class="txt"><span class="pill">' + esc(h.kind) + "</span><h2>" + esc(h.name) + "</h2><p>" + esc(h.tagline) + '</p><div class="actions">' +
      (a.bookLabel ? '<button type="button" class="btn w" data-book="' + esc(h.id) + '">' + esc(a.bookLabel) + "</button>" : "") +
      (a.callLabel ? '<span class="btn o">' + esc(a.callLabel) + " " + esc(a.callNumber) + "</span>" : "") + "</div></div></div>";
  }

  function HospitalFacts(h) {
    return '<div class="facts">' + arr(h.facts).map(function (f) {
      return '<div class="card"><small>' + esc(f.label) + "</small><b>" + esc(f.value) + "</b></div>";
    }).join("") + "</div>";
  }

  function HospitalAbout(h) {
    var a = h.about || {};
    var hr = h.hours || {};
    return '<div class="split"><div><div class="eyebrow">' + esc(a.eyebrow) + "</div><h3 class=\"h3\">" + esc(a.title) + "</h3><p>" + esc(a.text) + "</p></div>" +
      '<div class="card"><h3>' + esc(hr.title) + '</h3><ul class="hours">' + arr(hr.items).map(function (x) {
        return "<li><span>" + esc(x.label) + "</span><b>" + esc(x.value) + "</b></li>";
      }).join("") + "</ul></div></div>";
  }

  function HospitalTags(h) {
    var blocks = [h.departments || {}, h.facilities || {}].filter(function (b) { return arr(b.items).length; }).map(function (b) {
      return "<div><h3>" + esc(b.title) + "</h3>" + Chips(b.items) + "</div>";
    });
    return blocks.length ? '<div class="tags">' + blocks.join("") + "</div>" : "";
  }

  function HospitalGallery(h, secId) {
    var g = h.gallery || {};
    if (!arr(g.items).length) return "";
    return '<div class="sub">' + SectionHead(g) + '<div class="gallery">' + arr(g.items).map(function (i, n) {
      return '<button type="button" data-gallery="' + esc(secId) + '" data-i="' + n + '" aria-label="Open photo: ' + esc(i.caption || i.alt) + '">' + Img(i) + '<span class="cap">' + esc(i.caption) + "</span></button>";
    }).join("") + "</div></div>";
  }

  function HospitalTeam(h) {
    var t = h.team || {};
    if (!arr(t.items).length) return "";
    var n = arr(t.items).length;
    var cols = n === 1 ? 1 : (n === 2 || n === 4) ? 2 : 3;
    return '<div class="sub">' + SectionHead(t) + '<div class="grid cols-' + cols + '">' + arr(t.items).map(function (d) {
      return '<div class="card doctor"><div class="avatar">' + (d.photo ? Img(d.photo) : esc(initials(d.name))) + "</div><div><b>" + esc(d.name) + "</b><small>" + esc(d.role) + "</small><small>" + esc(d.detail) + "</small></div></div>";
    }).join("") + "</div></div>";
  }

  function HospitalContact(h) {
    var c = h.contact || {};
    var rows = [["Address", c.address], ["Phone", c.phone], ["Email", c.email]].filter(function (r) { return r[1]; });
    return '<div class="card contact"><h3>' + esc(c.title) + "</h3><dl>" + rows.map(function (r) {
      return "<div><dt>" + r[0] + "</dt><dd>" + esc(r[1]) + "</dd></div>";
    }).join("") + "</dl>" + (c.mapUrl ? '<a class="btn ghost maplink" href="' + esc(c.mapUrl) + '" target="_blank" rel="noopener">Open in Maps</a>' : "") + '<div class="map">' + esc(c.mapNote) + "</div></div>";
  }

  function Hospital(sec) {
    var h = Object.assign({ id: sec.id }, sec.props);
    return Section(sec, "hospital",
      '<div class="wrap">' + HospitalBanner(h) + HospitalFacts(h) + HospitalAbout(h) + HospitalTags(h) + HospitalGallery(h, sec.id) + HospitalTeam(h) + HospitalContact(h) + "</div>",
      ' style="--accent:' + esc(h.accent) + ";--accent-soft:" + esc(h.accentSoft) + '"');
  }

  function Booking(sec, ctx) {
    var p = sec.props;
    var opts = ctx.hospitals.map(function (h) { return '<option value="' + esc(h.id) + '">' + esc(h.props.name) + "</option>"; }).join("");
    return Section(sec, "block", '<div class="wrap split2"><div class="card contact"><div class="eyebrow">' + esc(p.eyebrow) + "</div><h2>" + esc(p.title) + '</h2><p class="muted">' + esc(p.text) + "</p><dl><div><dt>Email</dt><dd>" + esc(p.email) + "</dd></div><div><dt>Emergency line</dt><dd>" + esc(p.phone) + '</dd></div></dl></div>' +
      '<div class="card"><form class="form" id="book-form" novalidate data-ok="' + esc(p.successMessage) + '" data-err="' + esc(p.errorMessage) + '"><label>Hospital<select name="hospital">' + opts + '</select></label><label>Your name<input name="name" autocomplete="name"></label><label>Phone<input name="phone" inputmode="tel" autocomplete="tel"></label><label>Preferred date<input name="date" type="date"></label><label>Reason for visit<textarea name="reason" rows="3"></textarea></label><button class="btn" type="submit">' + esc(p.submitLabel) + '</button><div id="book-msg" role="status"></div></form></div></div>');
  }

  function Footer(sec, ctx) {
    var p = sec.props;
    var links = ctx.hospitals.map(function (h) { return '<a href="#' + esc(h.id) + '">' + esc(h.props.name) + "</a>"; }).join("");
    var nav = ctx.nav.map(function (n) { return '<a href="#' + esc(n.id) + '">' + esc(n.label) + "</a>"; }).join("");
    return '<footer class="footer"><div class="wrap"><div>' + (p.logo ? Img(p.logo, "logo") : "") + "<h3>" + esc(ctx.config.meta.title) + "</h3><p>" + esc(p.about) + "</p></div><div><h3>Explore</h3>" + nav + "</div><div><h3>Hospitals</h3>" + links + '</div><div class="small">' + esc(p.note) + "</div></div></footer>";
  }

  var types = {
    topbar: Topbar, navbar: Navbar, hero: Hero, stats: Stats, services: Services,
    hospitalCards: HospitalCards, hospital: Hospital, booking: Booking, footer: Footer
  };

  function render(config) {
    var secs = arr(config.sections);
    var ctx = {
      config: config,
      hospitals: secs.filter(function (s) { return s.type === "hospital"; }),
      nav: secs.filter(function (s) { return s.nav && s.id; }).map(function (s) { return { id: s.id, label: s.nav }; }),
      galleries: {}
    };
    ctx.firstId = ctx.nav.length ? ctx.nav[0].id : "";
    ctx.hospitals.forEach(function (h) {
      ctx.galleries[h.id] = arr((h.props.gallery || {}).items);
    });
    var html = secs.map(function (s) {
      var fn = types[s.type];
      return fn ? fn(s, ctx) : "";
    }).join("");
    return { html: html, galleries: ctx.galleries };
  }

  window.Components = {
    types: types, render: render,
    parts: { Icon: Icon, Img: Img, Button: Button, SectionHead: SectionHead, Chips: Chips }
  };
})();
