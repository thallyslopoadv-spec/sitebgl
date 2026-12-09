/* ==========================================================================
   BGL Advogados — comportamento do site
   Vale para a home e para as páginas internas: cada bloco confere se o
   elemento existe antes de agir. Sem bibliotecas. Respeita
   prefers-reduced-motion.
   ========================================================================== */
(function () {
  "use strict";

  var doc = document.documentElement;
  doc.classList.remove("no-js");
  doc.classList.add("js");

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var mobile = window.matchMedia("(max-width: 900px)");
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  requestAnimationFrame(function () { requestAnimationFrame(function () { doc.classList.add("is-loaded"); }); });

  /* --- Cabeçalho e menu --- */
  var header = document.querySelector(".header");
  var nav = document.getElementById("nav");
  var toggle = document.querySelector(".menu-toggle");
  if (header && nav && toggle) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open);
      header.classList.toggle("is-scrolled", open || window.scrollY > 40);
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { nav.classList.remove("is-open"); toggle.setAttribute("aria-expanded", "false"); }
    });
  }

  /* --- Abertura da home: cada palavra do título sobe separadamente --- */
  var n = 0;
  function split(node) {
    Array.prototype.slice.call(node.childNodes).forEach(function (c) {
      if (c.nodeType === 3) {
        var frag = document.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach(function (part) {
          if (!part) return;
          if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(" ")); return; }
          var w = document.createElement("span"); w.className = "w";
          var i = document.createElement("span"); i.className = "w__i"; i.style.setProperty("--i", n++); i.textContent = part;
          w.appendChild(i); frag.appendChild(w);
        });
        node.replaceChild(frag, c);
      } else if (c.nodeType === 1) { split(c); }
    });
  }
  each(document.querySelectorAll("[data-split]"), split);

  var hero = document.querySelector("[data-hero]");
  var media = document.querySelector("[data-hero-media]");
  var inner = document.querySelector("[data-hero-inner]");
  if (hero) requestAnimationFrame(function () { requestAnimationFrame(function () { hero.classList.add("is-ready"); }); });

  /* --- Rolagem: cabeçalho, fio de progresso, deslocamento das fotos --- */
  var progress = document.querySelector(".scroll-progress");
  var parallax = Array.prototype.slice.call(document.querySelectorAll("[data-parallax]"));
  var ticking = false;
  function onScroll() {
    var y = window.scrollY;
    if (header && !(nav && nav.classList.contains("is-open"))) header.classList.toggle("is-scrolled", y > 40);
    if (progress) {
      var total = doc.scrollHeight - window.innerHeight;
      progress.style.width = (total > 0 ? Math.min(100, (y / total) * 100) : 0) + "%";
    }
    if (hero && media && inner && !reduce && !mobile.matches) {
      var h = hero.offsetHeight, p = Math.min(1, y / h);
      media.style.transform = "translate3d(0," + (p * h * 0.16).toFixed(1) + "px,0)";
      inner.style.transform = "translate3d(0," + (p * -60).toFixed(1) + "px,0)";
      inner.style.opacity = (1 - p * 0.9).toFixed(3);
    }
    if (!reduce) parallax.forEach(function (el) {
      var r = el.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < 0 || r.top > vh || !el.firstElementChild) return;
      var k = ((r.top + r.height / 2) - vh / 2) / vh;
      el.firstElementChild.style.transform = "translate3d(0," + (k * -r.height * 0.14).toFixed(1) + "px,0)";
    });
    ticking = false;
  }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  /* --- Revelação ao entrar na tela ---
     A home usa [data-reveal] e [data-wipe]; as páginas internas usam a classe
     .reveal. Um grupo .reveal[data-stagger] revela os filhos em sequência. */
  each(document.querySelectorAll(".reveal[data-stagger]"), function (group) {
    group.classList.remove("reveal");
    each(group.children, function (el) { el.classList.add("reveal"); });
  });
  each(document.querySelectorAll("[data-stagger]"), function (group) {
    each(group.children, function (el, i) { el.style.setProperty("--d", (Math.min(i, 8) * 0.09) + "s"); });
  });
  var targets = document.querySelectorAll("[data-reveal], [data-wipe], .reveal");
  function show(el) { el.classList.add("is-in"); }
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { show(en.target); io.unobserve(en.target); } });
    }, { threshold: 0.01, rootMargin: "0px 0px -9% 0px" });
    each(targets, function (el) { io.observe(el); });
  } else { each(targets, show); }
  /* Rede de segurança: quem chega por âncora ou imprime a página não fica com
     conteúdo oculto. */
  window.addEventListener("load", function () {
    setTimeout(function () {
      each(targets, function (el) { if (el.getBoundingClientRect().top < window.innerHeight) show(el); });
    }, 2500);
  });
  window.addEventListener("beforeprint", function () { each(targets, show); });

  /* --- Atuação (home): o painel troca conforme a área em foco --- */
  each(document.querySelectorAll("[data-areas]"), function (root) {
    var items = Array.prototype.slice.call(root.querySelectorAll("[data-area]"));
    function activate(item, allowClose) {
      var wasActive = item.classList.contains("is-active");
      items.forEach(function (it) {
        var on = it === item && !(allowClose && wasActive);
        it.classList.toggle("is-active", on);
        var b = it.querySelector(".area__btn");
        if (b) b.setAttribute("aria-expanded", on);
      });
    }
    items.forEach(function (item) {
      var btn = item.querySelector(".area__btn");
      if (!btn) return;
      item.addEventListener("mouseenter", function () { if (!mobile.matches) activate(item); });
      btn.addEventListener("focus", function () { if (!mobile.matches) activate(item); });
      btn.addEventListener("click", function () { activate(item, mobile.matches); });
    });
  });

  /* --- Triagem (home): monta a mensagem e abre o WhatsApp do escritório.
         Nada é armazenado. --- */
  var triagem = document.getElementById("triagem");
  if (triagem) triagem.addEventListener("submit", function (e) {
    e.preventDefault();
    var f = e.target, nome = f.nome.value.trim(), contexto = f.contexto.value.trim();
    var msg = "Olá, vim pelo site da BGL." + (nome ? "\nNome: " + nome : "") + "\nPerfil: " + f.perfil.value + "\nAssunto: " + f.assunto.value + (contexto ? "\nContexto: " + contexto : "");
    if (typeof window.bglReferencia === "function") msg += "\nRef.: " + window.bglReferencia();
    if (typeof window.bglWhatsAppClick === "function") window.bglWhatsAppClick({ posicao: "triagem", texto: "Enviar pelo WhatsApp" });
    window.open("https://wa.me/5562992509988?text=" + encodeURIComponent(msg), "_blank", "noopener");
  });

  /* --- Publicações: filtro por tema --- */
  var pubButtons = document.querySelectorAll(".pub-filter__btn");
  if (pubButtons.length) {
    var pubItems = document.querySelectorAll(".pub-item");
    var pubBlocks = document.querySelectorAll(".pub-block");
    each(pubButtons, function (btn) {
      btn.addEventListener("click", function () {
        var topic = btn.getAttribute("data-filter");
        each(pubButtons, function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
        each(pubItems, function (item) {
          item.hidden = topic !== "todos" && item.getAttribute("data-topic") !== topic;
          if (!item.hidden) show(item);
        });
        each(pubBlocks, function (block) { block.hidden = !block.querySelector(".pub-item:not([hidden])"); });
      });
    });
  }

  /* --- Ano no rodapé --- */
  each(document.querySelectorAll("[data-year]"), function (el) { el.textContent = new Date().getFullYear(); });
})();
