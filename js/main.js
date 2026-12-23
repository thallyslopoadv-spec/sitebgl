/* ==========================================================================
   BGL Advogados: comportamento do site
   Vale para a home e para as páginas internas: cada bloco confere se o
   elemento existe antes de agir. Sem bibliotecas. Respeita
   prefers-reduced-motion.
   ========================================================================== */
(function () {
  "use strict";

  var doc = document.documentElement;
  window.bglPronto = true;
  doc.classList.add("js");

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var mobile = window.matchMedia("(max-width: 900px)");
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var temIO = "IntersectionObserver" in window;
  function criar(tag, classe, texto) {
    var el = document.createElement(tag);
    if (classe) el.className = classe;
    if (texto) el.textContent = texto;
    return el;
  }
  function semAcento(t) { return t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); }

  /* --- Cabeçalho e menu --- */
  var header = $(".header"), nav = $("#nav"), toggle = $(".menu-toggle");
  var grupo = $(".nav__group"), mais = $(".nav__more");
  function menu(abrir) {
    nav.classList.toggle("is-open", abrir);
    doc.classList.toggle("menu-aberto", abrir);
    toggle.setAttribute("aria-expanded", abrir);
    $(".menu-toggle__txt").textContent = abrir ? "Fechar" : "Menu";
    header.classList.toggle("is-scrolled", abrir || window.scrollY > 40);
    /* Com o menu aberto, o teclado e o leitor de tela ficam dentro dele. */
    [$("main"), $(".footer"), $(".wa-float")].forEach(function (el) { if (el) el.inert = abrir; });
  }
  function areas(abrir) {
    grupo.classList.toggle("is-open", abrir);
    mais.setAttribute("aria-expanded", abrir);
  }
  if (header && nav && toggle) {
    toggle.addEventListener("click", function () { menu(!nav.classList.contains("is-open")); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) { if (nav.classList.contains("is-open")) menu(false); if (grupo) areas(false); } });
    mobile.addEventListener("change", function () { menu(false); });
  }
  if (grupo && mais) {
    mais.addEventListener("click", function () { areas(!grupo.classList.contains("is-open")); });
    grupo.addEventListener("focusout", function (e) { if (!grupo.contains(e.relatedTarget)) areas(false); });
    grupo.addEventListener("mouseleave", function () { grupo.classList.remove("is-closed"); });
    document.addEventListener("click", function (e) { if (!grupo.contains(e.target)) areas(false); });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    if (nav && nav.classList.contains("is-open")) { menu(false); toggle.focus(); }
    else if (grupo) {
      if (grupo.classList.contains("is-open")) mais.focus();
      areas(false); grupo.classList.add("is-closed");
    }
  });

  /* --- Abertura da home: cada palavra do título sobe separadamente --- */
  var n = 0;
  function split(node) {
    Array.prototype.slice.call(node.childNodes).forEach(function (c) {
      if (c.nodeType === 3) {
        var frag = document.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach(function (part) {
          if (!part) return;
          if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(" ")); return; }
          var w = criar("span", "w"), i = criar("span", "w__i", part);
          i.style.setProperty("--i", n++);
          w.appendChild(i); frag.appendChild(w);
        });
        node.replaceChild(frag, c);
      } else if (c.nodeType === 1) { split(c); }
    });
  }
  $$("[data-split]").forEach(function (t) { n = 0; split(t); });

  var hero = $("[data-hero]"), media = $("[data-hero-media]"), inner = $("[data-hero-inner]");
  if (hero) requestAnimationFrame(function () { requestAnimationFrame(function () { hero.classList.add("is-ready"); }); });

  /* --- Páginas de área: navegação entre as seções --- */
  var intro = $(".pillar-intro");
  if (intro) {
    var secoes = $$("main > .section[id]").map(function (s) {
      var r = $(".section-head .eyebrow", s);
      return r ? { el: s, nome: r.textContent.trim() } : null;
    }).filter(Boolean);
    if (secoes.length > 2) {
      var sub = criar("nav", "subnav"), cx = criar("div", "container"), lista = criar("ul");
      sub.setAttribute("aria-label", "Nesta página");
      secoes.forEach(function (s) {
        var li = criar("li"), a = criar("a", "", s.nome);
        a.href = "#" + s.el.id; s.link = a; li.appendChild(a); lista.appendChild(li);
      });
      cx.appendChild(lista); sub.appendChild(cx); intro.after(sub);
      doc.classList.add("has-subnav");
      acompanhar(secoes, function (a) {
        lista.scrollTo({ left: a.offsetLeft - lista.clientWidth / 2 + a.offsetWidth / 2, behavior: reduce ? "auto" : "smooth" });
      });
    }
  }

  /* Marca, num índice, o trecho que está sendo lido. */
  function acompanhar(itens, aoMudar) {
    var atual = null, espera = false;
    function medir() {
      espera = false;
      var ativo = null;
      itens.forEach(function (i) { if (i.el.getBoundingClientRect().top < window.innerHeight * 0.34) ativo = i; });
      if (ativo === atual) return;
      if (atual) atual.link.removeAttribute("aria-current");
      atual = ativo;
      if (ativo) { ativo.link.setAttribute("aria-current", "true"); if (aoMudar) aoMudar(ativo.link); }
    }
    window.addEventListener("scroll", function () { if (!espera) { espera = true; requestAnimationFrame(medir); } }, { passive: true });
    medir();
  }

  /* --- Artigos: tempo de leitura, índice e compartilhamento. Montados aqui
         para valerem também para os artigos futuros, sem mudar o modelo. --- */
  var artigo = $(".article-body"), corpo = $(".article-body > .container--narrow");
  if (artigo && corpo) {
    var meta = $(".article-meta");
    if (meta) {
      var palavras = $$("p, li, h2, h3, summary", corpo).filter(function (el) { return !el.closest(".ebook, .article-wa, .author-box"); })
        .reduce(function (t, el) { return t + el.textContent.trim().split(/\s+/).length; }, 0);
      var ponto = criar("span", "dot dot--tempo"); ponto.setAttribute("aria-hidden", "true");
      meta.appendChild(ponto);
      meta.appendChild(criar("span", "", Math.max(1, Math.round(palavras / 200)) + " min de leitura"));
    }
    var usados = {};
    var topicos = $$(".article-body > .container--narrow > h2").map(function (h) {
      if (!h.id) {
        var id = semAcento(h.textContent).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60);
        while (usados[id] || document.getElementById(id)) id += "-2";
        h.id = id;
      }
      usados[h.id] = 1;
      return { el: h, nome: h.textContent.trim() };
    });
    if (topicos.length > 2) {
      var toc = criar("details", "toc"), ol = criar("ol"), largo = window.matchMedia("(min-width: 1081px)");
      toc.appendChild(criar("summary", "", "Neste artigo"));
      topicos.forEach(function (t) {
        var li = criar("li"), a = criar("a", "", t.nome);
        a.href = "#" + t.el.id; t.link = a; li.appendChild(a); ol.appendChild(li);
      });
      toc.appendChild(ol);
      var ajustar = function () { toc.open = largo.matches; };
      ajustar(); largo.addEventListener("change", ajustar);
      var share = criar("button", "share"); share.type = "button";
      share.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3.5M7.8 7.5 12 3.3l4.2 4.2M5 12.5v6A2.5 2.5 0 0 0 7.5 21h9a2.5 2.5 0 0 0 2.5-2.5v-6"/></svg><span aria-live="polite">Compartilhar</span>';
      share.addEventListener("click", function () {
        var canon = $('link[rel="canonical"]'), url = canon ? canon.href : location.href, rot = $("span", share);
        if (navigator.share && mobile.matches) { navigator.share({ title: $("h1").textContent, url: url }).catch(function () {}); return; }
        if (!navigator.clipboard) { rot.textContent = url; return; }
        navigator.clipboard.writeText(url).then(function () {
          rot.textContent = "Link copiado";
          setTimeout(function () { rot.textContent = "Compartilhar"; }, 2400);
        }, function () { rot.textContent = url; });
      });
      toc.appendChild(share);
      artigo.insertBefore(toc, corpo);
      artigo.classList.add("has-toc");
      acompanhar(topicos);
    }
  }

  /* --- Rolagem: cabeçalho, fio de progresso, deslocamentos --- */
  var progress = $(".scroll-progress"), andam = $$("[data-p], .steps"), ticking = false;
  function onScroll() {
    var y = window.scrollY;
    ticking = false;
    if (header && !(nav && nav.classList.contains("is-open"))) header.classList.toggle("is-scrolled", y > 40);
    if (progress) {
      var total = doc.scrollHeight - window.innerHeight;
      progress.style.transform = "scaleX(" + (total > 0 ? Math.min(1, y / total) : 0).toFixed(4) + ")";
    }
    if (reduce) return;
    if (hero && media && inner && !mobile.matches) {
      var h = hero.offsetHeight, p = Math.min(1, y / h);
      media.style.transform = p ? "translate3d(0," + (p * h * 0.14).toFixed(1) + "px,0)" : "";
      inner.style.transform = p ? "translate3d(0," + (p * -50).toFixed(1) + "px,0)" : "";
    }
    /* Quanto da seção já foi percorrido: acende a linha do método e dos passos e
       aproxima as meias-luas de "Para quem atuamos". */
    andam.forEach(function (el) {
      var r = el.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < -vh * 0.3 || r.top > vh * 1.3) return;
      /* "lento": numa faixa baixa, o desenho acompanha mais da metade da tela */
      var p = el.getAttribute("data-p") === "lento" ? (vh * 0.86 - r.top) / (vh * 0.56) : (vh * 0.78 - r.top) / Math.min(r.height * 0.86, vh * 0.92);
      p = Math.max(0, Math.min(1, p));
      el.style.setProperty("--p", p.toFixed(3));
      if (el.classList.contains("metodo")) $$(".roda li", el).forEach(function (li, i, t) { li.classList.toggle("is-on", p > (i + 0.5) / t.length); });
    });
  }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  /* --- WhatsApp flutuante: recolhe quando já existe um contato na tela, para
         não cobrir botão nem texto --- */
  var flut = $(".wa-float");
  if (flut && temIO) {
    var visiveis = new Set();
    var olho = new IntersectionObserver(function (es) {
      es.forEach(function (e) { visiveis[e.isIntersecting ? "add" : "delete"](e.target); });
      flut.classList.toggle("is-off", visiveis.size > 0);
    });
    $$(".hero__actions, #contato, .cta-band, .article-wa, .ebook, .footer, .article-hero h1").forEach(function (el) { olho.observe(el); });
  }

  /* No celular, também se recolhe enquanto a leitura desce e volta ao subir. */
  if (flut) {
    var antes = window.scrollY;
    window.addEventListener("scroll", function () {
      var y = window.scrollY;
      if (Math.abs(y - antes) < 12) return;
      flut.classList.toggle("is-down", mobile.matches && y > antes);
      antes = y;
    }, { passive: true });
  }

  /* --- Revelação ao entrar na tela ---
     Só títulos, fotos e grafismos se movem: textos e listas já estão no lugar.
     Nas páginas internas a marcação .reveal continua, e o gesto entra por aqui. */
  var publicacao = !!$('link[href$="css/artigos.css"]');
  if (publicacao) {
    $$(".reveal[data-stagger]").forEach(function (g) {
      g.classList.remove("reveal");
      Array.prototype.forEach.call(g.children, function (el, i) { el.classList.add("reveal"); el.style.setProperty("--d", (Math.min(i, 6) * 0.06) + "s"); });
    });
  } else {
    $$(".section-head h2, .cta-band h2").forEach(function (t) {
      n = 0; split(t); t.classList.add("title"); t.setAttribute("data-wipe", "");
    });
  }
  var targets = $$(publicacao ? ".reveal" : "[data-wipe]");
  function show(el) { el.classList.add("is-in"); }
  if (temIO) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } });
    }, { threshold: 0.01, rootMargin: "0px 0px -8% 0px" });
    targets.forEach(function (el) { io.observe(el); });
  } else { targets.forEach(show); }
  /* Sócios: cada área se apresenta quando já está bem à vista. */
  var vaos = $$("[data-acende]");
  if (temIO && !reduce) {
    var luzes = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { show(e.target); luzes.unobserve(e.target); } });
    }, { threshold: 0.28 });
    vaos.forEach(function (v) { luzes.observe(v); });
  } else vaos.forEach(show);

  /* Rede de segurança: quem chega por âncora ou imprime a página não fica com
     conteúdo oculto. */
  window.addEventListener("load", function () {
    setTimeout(function () { targets.forEach(function (el) { if (el.getBoundingClientRect().top < window.innerHeight) show(el); }); }, 2500);
  });
  window.addEventListener("beforeprint", function () { targets.concat(vaos).forEach(show); });

  /* --- Linhas fluidas: o grafismo da marca ---
     Uma fita de linhas entre duas curvas-mestras, com o mesmo percurso da
     prancha: sobe pela esquerda, abre numa crista, desce, se adensa no vale e
     sobe outra vez. Desenha-se uma vez, ao entrar na tela; depois só se mexe
     com a rolagem. Parada a página, não há quadro nenhum sendo desenhado. */
  function fita(caixa) {
    var tela = criar("canvas", "fitas"), c = tela.getContext("2d");
    if (!c) return;
    tela.setAttribute("aria-hidden", "true");
    caixa.insertBefore(tela, caixa.firstChild);
    var L = 0, A = 0, LINHAS = 34, inicio = 0, fase = 0, alvo = 0, visivel = false, quadro = 0;
    function mix(a, b, t) { return a + (b - a) * t; }
    function medir() {
      var d = Math.min(2, window.devicePixelRatio || 1);
      L = caixa.clientWidth; A = caixa.clientHeight;
      tela.width = Math.round(L * d); tela.height = Math.round(A * d);
      c.setTransform(d, 0, 0, d, 0, 0);
      pedirRecorte();
    }
    /* Na abertura a fita passa pela parede e por trás do jaguar: o recorte da
       peça e dos livros é apagado do desenho, no mesmo enquadramento da foto. */
    var recorte = null, foto = $(".hero__media img", caixa);
    function pedirRecorte() {
      var nome = caixa.getAttribute(L <= 900 ? "data-recorte-vertical" : "data-recorte");
      if (!nome || !foto || (recorte && recorte.nome === nome)) return;
      recorte = new Image(); recorte.nome = nome; recorte.onload = pedir; recorte.src = nome;
    }
    function apagarFrente() {
      if (!recorte || !recorte.naturalWidth) return;
      var r = foto.getBoundingClientRect(), o = caixa.getBoundingClientRect(), e = getComputedStyle(foto).objectPosition.split(" ");
      var k = Math.max(r.width / recorte.naturalWidth, r.height / recorte.naturalHeight);
      var w = recorte.naturalWidth * k, h = recorte.naturalHeight * k;
      var x = r.left - o.left, y = r.top - o.top;
      c.save(); c.setLineDash([]);
      c.beginPath(); c.rect(x, y, r.width, r.height); c.clip();
      c.globalCompositeOperation = "destination-out";
      c.drawImage(recorte, x + (r.width - w) * parseFloat(e[0]) / 100, y + (r.height - h) * parseFloat(e[1]) / 100, w, h);
      c.restore();
    }
    function curso() {
      var r = caixa.getBoundingClientRect(), vh = window.innerHeight;
      return Math.max(0, Math.min(1, (vh - r.top) / (vh + r.height)));
    }
    function desenhar(agora) {
      var estreita = L < 700, f = fase * 2.4, tempo = reduce ? 1 : Math.min(1, (agora - inicio) / 2600);
      /* No celular a fita passa em pé; no computador, ocupa a faixa inteira. */
      var x0 = estreita ? -0.55 * L : 0.02 * L, W = estreita ? 1.75 * L : 1.02 * L;
      var X = function (v) { return x0 + v * W; }, Y = function (v) { return v * A; };
      c.clearRect(0, 0, L, A);
      var g = c.createLinearGradient(0, 0, L, 0);
      g.addColorStop(0, "rgba(197,201,211,.13)"); g.addColorStop(0.38, "rgba(197,201,211,.17)");
      g.addColorStop(0.5, "rgba(205,209,219,.42)");
      g.addColorStop(0.72, "rgba(214,218,228,.62)"); g.addColorStop(1, "rgba(197,201,211,.42)");
      c.strokeStyle = estreita ? "rgba(197,201,211,.2)" : g; c.lineWidth = 1;
      for (var i = 0; i < LINHAS; i++) {
        var t = i / (LINHAS - 1), k = Math.max(0, Math.min(1, tempo * 1.5 - t * 0.5));
        if (!k) continue;
        k = 1 - Math.pow(1 - k, 4);
        var sx = mix(0.12, -0.1, t), sy = mix(1.08, 0.84, t);
        var hx = 0.23 + 0.02 * Math.sin(f), hy = mix(-0.06, 0.6, t) + 0.09 * Math.sin(f + t * 1.6);
        var vx = mix(0.8, 0.77, t) + 0.025 * Math.cos(f), vy = mix(0.74, 0.95, t) - 0.07 * Math.sin(f + 0.6 - t);
        var ex = mix(0.82, 1.08, t) + 0.03 * Math.sin(f + t);
        c.beginPath();
        c.moveTo(X(sx), Y(sy));
        c.bezierCurveTo(X(sx + 0.01), Y(mix(0.5, 0.68, t)), X(hx - 0.1), Y(hy), X(hx), Y(hy));
        c.bezierCurveTo(X(hx + 0.2), Y(hy), X(vx - 0.18), Y(vy), X(vx), Y(vy));
        c.bezierCurveTo(X(mix(vx + 0.03, vx + 0.12, t)), Y(vy), X(ex - 0.02), Y(0.5), X(ex), Y(-0.05));
        var total = (W + A) * 1.9;
        c.setLineDash(k < 1 ? [total * k, total] : []);
        c.stroke();
      }
      apagarFrente();
      return tempo < 1;
    }
    function passo(agora) {
      quadro = 0;
      if (!visivel) return;
      alvo = reduce ? 0.5 : curso();
      if (!inicio) { inicio = agora; fase = alvo; }
      fase += (alvo - fase) * 0.09;
      var segue = desenhar(agora);
      if (segue || Math.abs(alvo - fase) > 0.0006) pedir();
    }
    function pedir() { if (!quadro) quadro = requestAnimationFrame(passo); }
    medir();
    if ("ResizeObserver" in window) new ResizeObserver(function () { medir(); pedir(); }).observe(caixa);
    if (!reduce) window.addEventListener("scroll", function () { if (visivel) pedir(); }, { passive: true });
    if (temIO) new IntersectionObserver(function (es) {
      visivel = es[es.length - 1].isIntersecting; if (visivel) pedir();
    }, { threshold: 0.02 }).observe(caixa);
    else { visivel = true; pedir(); }
  }
  $$(publicacao ? "[data-fitas]" : "[data-fitas], .cta-band").forEach(fita);

  /* --- Atuação e sócios: o texto de cada folha aparece com o cursor sobre ela.
         O teclado abre pelo foco. Nas telas menores, um toque abre e fecha cada
         folha, e a primeira já começa aberta. --- */
  $$("[data-elo]").forEach(function (elo) {
    var frentes = $$("[data-frente]", elo), empilhado = window.matchMedia("(max-width: 999px)"), espera = 0;
    function marcar(f, sim) { f.classList.toggle("is-aberta", sim); $("[aria-controls]", f).setAttribute("aria-expanded", sim ? "true" : "false"); }
    function so(f) { clearTimeout(espera); frentes.forEach(function (x) { marcar(x, x === f); }); }
    function noTeclado() { var a = document.activeElement; return elo.contains(a) && a.matches(":focus-visible"); }
    function fechar(ms) { clearTimeout(espera); espera = setTimeout(function () { if (!empilhado.matches && !noTeclado()) so(null); }, ms); }
    frentes.forEach(function (f) {
      f.addEventListener("pointerover", function (e) { if (e.pointerType === "mouse" && !empilhado.matches) so(f); });
      f.addEventListener("focusin", function (e) { if (!empilhado.matches && e.target.matches(":focus-visible")) so(f); });
      $("[aria-controls]", f).addEventListener("click", function () {
        if (empilhado.matches) marcar(f, !f.classList.contains("is-aberta")); else so(f);
      });
    });
    elo.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") fechar(220); });
    elo.addEventListener("focusout", function (e) { if (!elo.contains(e.relatedTarget)) fechar(0); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !empilhado.matches) so(null); });
    function comecar() { so(empilhado.matches ? frentes[0] : null); }
    empilhado.addEventListener("change", comecar);
    comecar();
  });

  /* --- Rodapé: o nome do escritório se escreve, letra por letra, uma vez, ao
         aparecer. Sem o arquivo das letras, fica a imagem de sempre. --- */
  var nome = $("img.footer__nome");
  if (nome && temIO && !reduce) {
    var NS = "http://www.w3.org/2000/svg", raiz = nome.getAttribute("src").replace(/assets\/marca\/[^/]*$/, "");
    var escrever = function () {
      if (!window.BGL_NOME) return;
      var svg = document.createElementNS(NS, "svg"), LG = 1.5;
      svg.setAttribute("viewBox", "0 0 1000 57.4"); svg.setAttribute("class", "footer__nome footer__nome--letras");
      svg.setAttribute("role", "img"); svg.setAttribute("aria-label", nome.alt);
      svg.innerHTML = '<defs><linearGradient id="nome-prata" gradientUnits="userSpaceOnUse" x1="0" x2="1000" y1="11" y2="29"><stop offset="0" stop-color="#979db2"/><stop offset=".14" stop-color="#c6c9d5"/><stop offset=".3" stop-color="#d6d9e2"/><stop offset=".46" stop-color="#bcc0cd"/><stop offset=".62" stop-color="#a5abbc"/><stop offset=".78" stop-color="#9399ad"/><stop offset=".9" stop-color="#9ea5b9"/><stop offset="1" stop-color="#c0c4d0"/></linearGradient></defs>' +
        window.BGL_NOME.map(function (l) { return '<path pathLength="1" style="--t:' + (l[0] / 1000 * LG).toFixed(2) + 's" d="' + l[1] + '"/>'; }).join("");
      nome.parentNode.replaceChild(svg, nome);
      new IntersectionObserver(function (es, o) {
        if (es[es.length - 1].isIntersecting) { svg.classList.add("is-escrito"); o.disconnect(); }
      }, { threshold: 0.9 }).observe(svg);
    };
    new IntersectionObserver(function (es, o) {
      if (!es[es.length - 1].isIntersecting) return;
      o.disconnect();
      if (window.BGL_NOME) return escrever();
      var arq = criar("script"); arq.src = raiz + "js/nome.js"; arq.onload = escrever; document.head.appendChild(arq);
    }, { rootMargin: "900px 0px" }).observe(nome);
  }

  /* --- Método: o ponto de luz vai ao princípio que está sob o cursor --- */
  $$("[data-roda] li").forEach(function (li) {
    li.addEventListener("pointerenter", function () { li.closest("[data-roda]").style.setProperty("--ang", li.style.getPropertyValue("--a")); });
    if (reduce) li.classList.add("is-on");
  });

  /* --- Luz que acompanha o cursor, só com mouse --- */
  if (!publicacao && !reduce && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    $$(".tile").forEach(function (t) { t.setAttribute("data-luz", ""); });
    $$("[data-luz]").forEach(function (el) {
      el.addEventListener("pointermove", function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty("--mx", (e.clientX - r.left).toFixed(0) + "px");
        el.style.setProperty("--my", (e.clientY - r.top).toFixed(0) + "px");
      }, { passive: true });
    });
  }

  /* --- Publicações: filtro por tema e busca. O tema fica no endereço
         (?tema=imobiliario), para poder ser enviado como link. --- */
  var pubButtons = $$(".pub-filter__btn");
  if (pubButtons.length) {
    var pubItems = $$(".pub-item"), pubBlocks = $$(".pub-block"), busca = $("#pub-busca"), conta = $(".pub-count");
    var tema = "todos";
    var filtrar = function () {
      var termos = busca ? semAcento(busca.value).split(/\s+/).filter(Boolean) : [], total = 0;
      pubItems.forEach(function (item) {
        var texto = semAcento(item.textContent);
        item.hidden = (tema !== "todos" && item.getAttribute("data-topic") !== tema) || !termos.every(function (t) { return texto.indexOf(t) > -1; });
        if (!item.hidden) { show(item); if (!item.classList.contains("pub-guide")) total++; }
      });
      pubBlocks.forEach(function (b) { b.hidden = !$(".pub-item:not([hidden])", b); });
      pubButtons.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-filter") === tema); });
      if (conta) conta.textContent = total ? total + (total === 1 ? " artigo" : " artigos") : "Nenhum artigo encontrado. Tente outra palavra ou outro tema.";
    };
    pubButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        tema = btn.getAttribute("data-filter");
        try { history.replaceState(null, "", tema === "todos" ? location.pathname : "?tema=" + tema); } catch (e) {}
        filtrar();
      });
    });
    if (busca) busca.addEventListener("input", filtrar);
    var pedido = new URLSearchParams(location.search).get("tema");
    if (pubButtons.some(function (b) { return b.getAttribute("data-filter") === pedido; })) tema = pedido;
    filtrar();
  }

  /* --- Ano no rodapé --- */
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
