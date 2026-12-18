// Digital CV: small progressive enhancements. Without JavaScript every project's
// details are a normal section further down the page and the links jump there.
(function () {
  "use strict";

  var doc = document.documentElement;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Top bar gets a hairline once the page scrolls.
  var bar = document.querySelector(".topbar");
  function onScroll() {
    if (bar) bar.classList.toggle("scrolled", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Reveal blocks as they come into view.
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) {
            e.target.classList.add("in");
            io.unobserve(e.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
    );
    reveals.forEach(function (el) {
      io.observe(el);
    });
  } else {
    reveals.forEach(function (el) {
      el.classList.add("in");
    });
  }

  // ---------- Project sheet ----------

  var dialog = document.getElementById("sheet");
  if (!dialog || typeof dialog.showModal !== "function") {
    doc.classList.remove("js"); // old browser: fall back to the plain sections
    return;
  }

  var body = dialog.querySelector(".sheet-body");
  var crumb = dialog.querySelector(".crumb");
  var order = []; // project ids in page order
  var seen = {};
  document.querySelectorAll("[data-project]").forEach(function (a) {
    var id = a.getAttribute("data-project");
    if (!seen[id] && document.getElementById("p-" + id)) {
      seen[id] = true;
      order.push(id);
    }
  });

  var current = null; // { id, article, home }
  var lastFocus = null;

  var ICON_PREV =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>';
  var ICON_NEXT =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18l6-6-6-6"/></svg>';

  function titleOf(id) {
    var art = document.getElementById("p-" + id);
    return art ? art.getAttribute("data-title") || id : id;
  }

  // Turn the plain list of screenshots into one big picture with thumbnails.
  function enhanceGallery(article) {
    if (article.getAttribute("data-enhanced")) return;
    article.setAttribute("data-enhanced", "1");
    var shots = article.querySelector(".no-js-shots");
    if (!shots) return;
    var figs = Array.prototype.slice.call(shots.querySelectorAll("figure"));
    if (!figs.length) return;

    var gallery = document.createElement("div");
    gallery.className = "gallery";
    var main = document.createElement("div");
    main.className = "main";
    var mainImg = document.createElement("img");
    main.appendChild(mainImg);
    var cap = document.createElement("figcaption");
    cap.setAttribute("aria-live", "polite");
    gallery.appendChild(main);
    gallery.appendChild(cap);

    var thumbs = document.createElement("div");
    thumbs.className = "thumbs";
    thumbs.setAttribute("role", "group");
    thumbs.setAttribute("aria-label", "Screenshots");

    var items = figs.map(function (fig) {
      var img = fig.querySelector("img");
      var fc = fig.querySelector("figcaption");
      return {
        src: img.getAttribute("data-full") || img.getAttribute("src"),
        thumb: img.getAttribute("src"),
        alt: img.getAttribute("alt") || "",
        caption: fc ? fc.textContent : "",
        w: img.getAttribute("width"),
        h: img.getAttribute("height"),
      };
    });

    function show(i) {
      var it = items[i];
      mainImg.src = it.src;
      mainImg.alt = it.alt;
      if (it.w && it.h) {
        mainImg.width = it.w;
        mainImg.height = it.h;
      }
      cap.textContent = it.caption;
      gallery.setAttribute("data-index", String(i));
      Array.prototype.forEach.call(thumbs.children, function (b, j) {
        b.setAttribute("aria-current", j === i ? "true" : "false");
      });
    }

    items.forEach(function (it, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", "Show screenshot " + (i + 1) + " of " + items.length + ": " + it.alt);
      var t = document.createElement("img");
      t.src = it.thumb;
      t.alt = "";
      t.loading = "lazy";
      b.appendChild(t);
      b.addEventListener("click", function () {
        show(i);
      });
      thumbs.appendChild(b);
    });
    if (items.length > 1) gallery.appendChild(thumbs);

    gallery._show = show;
    gallery._count = items.length;
    shots.parentNode.replaceChild(gallery, shots);
    show(0);
  }

  function navFor(id) {
    var i = order.indexOf(id);
    var prev = order[(i - 1 + order.length) % order.length];
    var next = order[(i + 1) % order.length];
    var nav = document.createElement("div");
    nav.className = "sheet-nav";
    nav.innerHTML =
      '<button type="button" data-go="' + prev + '">' + ICON_PREV +
      "<span><small>Previous</small>" + escapeHtml(titleOf(prev)) + "</span></button>" +
      '<button type="button" data-go="' + next + '"><span><small>Next</small>' +
      escapeHtml(titleOf(next)) + "</span>" + ICON_NEXT + "</button>";
    return nav;
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function putBack() {
    if (!current) return;
    var nav = body.querySelector(".sheet-nav");
    if (nav) nav.remove();
    current.home.parentNode.insertBefore(current.article, current.home);
    current.home.remove();
    current = null;
  }

  function open(id, opts) {
    opts = opts || {};
    var article = document.getElementById("p-" + id);
    if (!article) return false;
    putBack();
    var home = document.createComment("home of " + id);
    article.parentNode.insertBefore(home, article);
    enhanceGallery(article);
    body.appendChild(article);
    body.appendChild(navFor(id));
    current = { id: id, article: article, home: home };
    crumb.textContent = "Project " + (order.indexOf(id) + 1) + " of " + order.length;
    dialog.setAttribute("aria-labelledby", "t-" + id);
    body.scrollTop = 0;
    if (!dialog.open) {
      lastFocus = document.activeElement;
      dialog.showModal();
      doc.style.overflow = "hidden";
    }
    var h = article.querySelector("h3");
    if (h) {
      h.setAttribute("tabindex", "-1");
      h.focus({ preventScroll: true });
    }
    var hash = "#p-" + id;
    if (location.hash !== hash) {
      if (opts.replace || opts.fromHash) history.replaceState(null, "", hash);
      else history.pushState({ sheet: id }, "", hash);
    }
    return true;
  }

  function close() {
    if (dialog.open) dialog.close();
  }

  dialog.addEventListener("close", function () {
    putBack();
    doc.style.overflow = "";
    if (/^#p-/.test(location.hash)) {
      history.replaceState(null, "", location.pathname + location.search + "#projects");
    }
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  });

  // Click on the dark area round the sheet closes it.
  dialog.addEventListener("click", function (e) {
    if (e.target === dialog) close();
    var go = e.target.closest && e.target.closest("[data-go]");
    if (go) open(go.getAttribute("data-go"), { replace: true });
  });
  dialog.querySelector("[data-close]").addEventListener("click", close);

  // Arrow keys move through the screenshots.
  dialog.addEventListener("keydown", function (e) {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    var g = body.querySelector(".gallery");
    if (!g || g._count < 2) return;
    var i = Number(g.getAttribute("data-index") || 0);
    i = (i + (e.key === "ArrowRight" ? 1 : -1) + g._count) % g._count;
    g._show(i);
    e.preventDefault();
  });

  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-project]");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
    if (open(a.getAttribute("data-project"))) e.preventDefault();
  });

  window.addEventListener("popstate", function () {
    var m = location.hash.match(/^#p-([\w-]+)$/);
    if (m && document.getElementById("p-" + m[1])) open(m[1], { fromHash: true });
    else close();
  });

  // Opened from a shared link like /#p-ar-cv
  var start = location.hash.match(/^#p-([\w-]+)$/);
  if (start) open(start[1], { fromHash: true });
})();
