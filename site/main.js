/* Amy Luk Homes — site interactions */
(function () {
  "use strict";
  var doc = document.documentElement;
  var body = document.body;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Header shadow + mobile action bar on scroll */
  var header = document.querySelector(".site-header");
  var actionBar = document.querySelector(".action-bar");
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle("scrolled", y > 24);
    if (actionBar) actionBar.classList.toggle("show", y > 320);
  }
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  /* Mobile menu */
  var toggle = document.querySelector(".menu-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = body.classList.toggle("menu-open");
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && body.classList.contains("menu-open")) toggle.click();
    });
  }

  /* Reveal on scroll */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }

  /* Hero video: pause control + respect reduced motion */
  var video = document.querySelector(".hero-media video");
  var vbtn = document.querySelector(".video-toggle");
  if (video) {
    if (reduceMotion) { video.removeAttribute("autoplay"); video.pause(); }
    if (vbtn) {
      var setIcon = function () {
        var paused = video.paused;
        vbtn.setAttribute("aria-label", paused ? "Play background video" : "Pause background video");
        vbtn.innerHTML = paused
          ? '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>'
          : '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>';
      };
      vbtn.addEventListener("click", function () { video.paused ? video.play() : video.pause(); setIcon(); });
      video.addEventListener("play", setIcon);
      video.addEventListener("pause", setIcon);
      setIcon();
    }
  }

  /* Testimonial slider */
  document.querySelectorAll("[data-slider]").forEach(function (slider) {
    var slides = slider.querySelectorAll(".slide");
    var dotsWrap = slider.querySelector(".dots");
    var i = 0, timer = null;
    if (slides.length < 2) return;
    slides.forEach(function (_, n) {
      var b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", "Show review " + (n + 1) + " of " + slides.length);
      b.addEventListener("click", function () { go(n); restart(); });
      dotsWrap.appendChild(b);
    });
    var dots = dotsWrap.querySelectorAll("button");
    function go(n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) {
        s.classList.toggle("active", k === i);
        s.setAttribute("aria-hidden", k === i ? "false" : "true");
      });
      dots.forEach(function (d, k) { d.setAttribute("aria-current", k === i ? "true" : "false"); });
    }
    function restart() {
      clearInterval(timer);
      if (!reduceMotion) timer = setInterval(function () { go(i + 1); }, 8000);
    }
    slider.querySelector("[data-prev]").addEventListener("click", function () { go(i - 1); restart(); });
    slider.querySelector("[data-next]").addEventListener("click", function () { go(i + 1); restart(); });
    slider.addEventListener("mouseenter", function () { clearInterval(timer); });
    slider.addEventListener("mouseleave", restart);
    slider.addEventListener("focusin", function () { clearInterval(timer); });
    slider.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { go(i - 1); restart(); }
      if (e.key === "ArrowRight") { go(i + 1); restart(); }
    });
    go(0); restart();
  });

  /* Long reviews: read more */
  document.querySelectorAll(".review blockquote").forEach(function (q) {
    q.classList.add("clamp");
    if (q.scrollHeight <= q.clientHeight + 4) { q.classList.remove("clamp"); return; }
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = "read-more"; btn.textContent = "Read full review";
    btn.setAttribute("aria-expanded", "false");
    btn.addEventListener("click", function () {
      var open = q.classList.toggle("clamp") === false;
      btn.textContent = open ? "Show less" : "Read full review";
      btn.setAttribute("aria-expanded", String(open));
    });
    q.after(btn);
  });

  /* Forms: POST to data-endpoint if configured, else open a pre-filled email */
  document.querySelectorAll("form[data-lead-form]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var data = new FormData(form);
      // Email subject for Formspree, e.g. "Home valuation request — Jane Doe"
      var subj = (form.getAttribute("data-subject") || "Website inquiry") + (data.get("name") ? " — " + data.get("name") : "");
      data.set("_subject", subj);
      if (data.get("email")) data.set("_replyto", data.get("email"));
      var endpoint = form.getAttribute("data-endpoint");
      var btn = form.querySelector("[type=submit]");
      var done = function () {
        form.classList.add("sent");
        var ok = form.nextElementSibling;
        if (ok) { ok.setAttribute("tabindex", "-1"); ok.focus(); }
      };
      if (endpoint) {
        btn.disabled = true; btn.textContent = "Sending…";
        fetch(endpoint, { method: "POST", body: data, headers: { Accept: "application/json" } })
          .then(function (r) { if (!r.ok) throw new Error(r.status); done(); })
          .catch(function () { btn.disabled = false; btn.textContent = "Try again"; mailto(); });
      } else {
        mailto(); done();
      }
      function mailto() {
        var lines = [];
        data.forEach(function (v, k) { if (v && k.charAt(0) !== "_") lines.push(k.replace(/_/g, " ") + ": " + v); });
        var subject = form.getAttribute("data-subject") || "Website inquiry";
        var name = data.get("name");
        if (name) subject += " — " + name;
        window.location.href = "mailto:" + form.getAttribute("data-email") +
          "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n"));
      }
    });
  });

  /* Pre-select contact intent from ?intent= */
  var intent = new URLSearchParams(location.search).get("intent");
  if (intent) {
    var radio = document.querySelector('input[name="looking_to"][value="' + intent + '"]');
    if (radio) radio.checked = true;
  }
})();
