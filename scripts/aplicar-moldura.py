#!/usr/bin/env python3
"""Aplica a moldura do site (cabeçalho, rodapé, botão de WhatsApp, fontes) em
todas as páginas que usam css/styles.css.

É o único lugar onde cabeçalho e rodapé são editados. Pode ser rodado quantas
vezes for preciso: o resultado é sempre o mesmo. Rodar depois de criar um
artigo novo ou de mudar a moldura.

    python3 scripts/aplicar-moldura.py            # todas as páginas
    python3 scripts/aplicar-moldura.py --conferir # só informa o que mudaria
    python3 scripts/aplicar-moldura.py publicacoes/novo-artigo.html
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WHATSAPP = "https://wa.me/5562992509988"

FONTES = ('<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..600;'
          '1,6..96,400..600&family=DM+Sans:opsz,wght@9..40,400..600&display=swap" rel="stylesheet">')

# Sem JavaScript a página aparece inteira; com ele, a classe "js" libera as
# animações de entrada antes da primeira pintura.
MARCA_JS = "<script>document.documentElement.classList.add('js');</script>"

# Foto de detalhe na abertura de cada página (arquivo em assets/bgl/).
FOTO_ABERTURA = {
    "trabalhista-empresarial/index.html": ("area-trabalhista.jpg", 1100, 1283),
    "direito-empresarial/index.html": ("area-empresarial.jpg", 1100, 1072),
    "direito-imobiliario/index.html": ("area-imobiliario.jpg", 1100, 1320),
    "direito-civel/index.html": ("espaco-cartao.jpg", 1000, 1200),
    "publicacoes/index.html": ("espaco-quadros.jpg", 1600, 1067),
}

# Perfis dos sócios: a abertura mostra o retrato, e não uma foto do escritório.
PERFIS = {"advogados/cecilia-galvao/index.html", "advogados/thallys-lopo/index.html"}

CABECALHO = """<header class="header" id="topo">
    <div class="wrap">
      <a class="brand" href="{inicio}" aria-label="BGL Advogados, início">
        <img src="{p}assets/logo-mark.png" alt="BGL" width="58" height="37">
        <span>Brito Galvão<br>&amp; Lopo Advogados</span>
      </a>
      <button class="menu-toggle" aria-expanded="false" aria-controls="nav">Menu</button>
      <nav class="nav" id="nav" aria-label="Principal">
        <a href="{p}#escritorio">O escritório</a>
        <a href="{p}#atuacao">Atuação</a>
        <a href="{p}#para-quem">Para quem atuamos</a>
        <a href="{p}#socios">Sócios</a>
        <a href="{p}publicacoes/">Publicações</a>
        <a class="btn btn--ghost" href="{p}#contato">Agendar conversa</a>
      </nav>
    </div>
  </header>"""

RODAPE = """<footer class="footer">
    <img class="footer__mark" src="{p}assets/logo-mark.png" alt="" width="440" height="280" loading="lazy">
    <div class="wrap">
      <div class="footer__grid">
        <div>
          <img src="{p}assets/logo-bgl.png" alt="BGL Advogados, Brito Galvão &amp; Lopo Advogados" width="760" height="546" loading="lazy">
          <p>Advocacia boutique em Goiânia, para empresas, empresários e pessoas com patrimônio relevante.</p>
        </div>
        <div>
          <h4>Atuação</h4>
          <ul>
            <li><a href="{p}direito-empresarial/">Direito Empresarial</a></li>
            <li><a href="{p}trabalhista-empresarial/">Trabalhista Empresarial</a></li>
            <li><a href="{p}direito-imobiliario/">Direito Imobiliário</a></li>
            <li><a href="{p}direito-civel/">Direito Civil</a></li>
          </ul>
        </div>
        <div>
          <h4>Escritório</h4>
          <ul>
            <li><a href="{p}#escritorio">O escritório</a></li>
            <li><a href="{p}#socios">Sócios</a></li>
            <li><a href="{p}publicacoes/">Publicações</a></li>
            <li><a href="{p}#contato">Contato</a></li>
          </ul>
        </div>
        <div>
          <h4>Endereço</h4>
          <p>Edifício Terra Office, Sala 1301-A<br>Avenida C4, Qd. 49, Lt. 1 a 14<br>Jardim América, Goiânia/GO<br>74265-040</p>
        </div>
      </div>
      <div class="footer__legal">
        <p>© <span data-year>2026</span> BGL Advogados · Brito Galvão &amp; Lopo Advogados · Sociedade inscrita na OAB/GO sob o n. 9.952.</p>
        <p>Este site tem caráter meramente informativo e não constitui publicidade, propaganda ou captação de clientela vedada pelo Código de Ética da OAB. As informações aqui contidas não substituem a consulta jurídica.</p>
      </div>
    </div>
  </footer>"""

BOTAO_WA = """<a class="wa-float" href="{wa}" target="_blank" rel="noopener" aria-label="Falar pelo WhatsApp">
    <svg viewBox="0 0 32 32" fill="currentColor" aria-hidden="true"><path d="M16 3C9 3 3.3 8.7 3.3 15.7c0 2.5.7 4.8 1.9 6.8L3 29l6.7-2.1c2 1.1 4.2 1.6 6.3 1.6 7 0 12.7-5.7 12.7-12.7S23 3 16 3Zm0 23c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4 1.2 1.3-3.9-.3-.4a10.4 10.4 0 0 1-1.6-5.5C5.6 10 10.2 5.4 16 5.4S26.4 10 26.4 15.7 21.8 26 16 26Zm5.9-7.7c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.6-1.6-.9-.8-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.2.2 2.1 3.3 5.2 4.6.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.9-.8 2.1-1.5.3-.7.3-1.4.2-1.5-.1-.2-.3-.2-.6-.4Z"/></svg>
  </a>"""

RE_FOLHA = re.compile(r'<link rel="stylesheet" href="((?:\.\./)*|/)css/styles\.css">')
RE_FONTES = re.compile(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*"[^>]*>')
RE_CABECALHO = re.compile(r'<header class="(?:nav|header)"[\s\S]*?</header>')
RE_RODAPE = re.compile(r'<footer class="footer"[\s\S]*?</footer>')
RE_BOTAO = re.compile(r'<a class="wa-float"[\s\S]*?</a>')
RE_ABERTURA = re.compile(r'(<section class="pillar-hero[^"]*"[^>]*>)(\s*<figure class="pillar-hero__photo">[\s\S]*?</figure>)?')

# Páginas de área: a abertura fica só com título, uma frase e um botão. O
# rótulo, o segundo parágrafo e os atalhos para as seções descem para uma faixa
# logo abaixo. Nenhum texto é alterado, só muda de lugar.
AREAS = {"trabalhista-empresarial/index.html", "direito-empresarial/index.html",
         "direito-imobiliario/index.html", "direito-civel/index.html"}
RE_SECAO_ABERTURA = re.compile(r'<section class="pillar-hero"[^>]*>[\s\S]*?</section>')
RE_ROTULO = re.compile(r'\n[ \t]*<span class="eyebrow">[\s\S]*?</span>')
RE_APOIO = re.compile(r'\n[ \t]*<p class="pillar-hero__support">[\s\S]*?</p>')
RE_ATALHO = re.compile(r'\n[ \t]*<a class="link-arrow"[\s\S]*?</a>')


def enxugar_abertura(html: str) -> str:
    if 'class="pillar-intro"' in html:
        return html
    m = RE_SECAO_ABERTURA.search(html)
    if not m:
        return html
    secao = m.group(0)
    rotulo, apoio, atalhos = RE_ROTULO.search(secao), RE_APOIO.search(secao), RE_ATALHO.findall(secao)
    if not apoio:
        return html
    for trecho in ([rotulo.group(0)] if rotulo else []) + [apoio.group(0)] + atalhos:
        secao = secao.replace(trecho, "", 1)
    secao = secao.replace('<section class="pillar-hero"', '<section class="pillar-hero pillar-hero--area"', 1)
    limpar = lambda t: re.sub(r"\s*\n\s*", " ", t.strip())
    faixa = ['', '', '    <section class="pillar-intro">', '      <div class="container">', '        <div class="pillar-intro__text">']
    if rotulo:
        faixa.append("          " + limpar(rotulo.group(0)))
    faixa += ["          " + limpar(apoio.group(0)), "        </div>"]
    if atalhos:
        faixa.append('        <div class="pillar-intro__links">')
        faixa += ["          " + limpar(a) for a in atalhos]
        faixa.append("        </div>")
    faixa += ["      </div>", "    </section>"]
    return html[:m.start()] + secao + "\n".join(faixa) + html[m.end():]


RE_FOTO_PERFIL = re.compile(r'\n[ \t]*<div class="profile__photo">\s*(<img[^>]*>)\s*</div>')
RE_LATERAL_PERFIL = re.compile(r'(\n[ \t]*)(<h2 class="profile__subtitle">[\s\S]*?<p class="profile__links">[\s\S]*?</p>)')
RE_FIM_ABERTURA = re.compile(r'(\n[ \t]*</div>)(\s*</div>\s*</section>)')


def abertura_perfil(html: str, p: str) -> str:
    """Leva o retrato para a abertura e agrupa áreas e redes ao lado da trajetória."""
    if "pillar-hero__portrait" in html:
        return html
    sec, foto = RE_SECAO_ABERTURA.search(html), RE_FOTO_PERFIL.search(html)
    if not sec or not foto:
        return html
    retrato = '\n        <figure class="pillar-hero__portrait">%s</figure>' % foto.group(1)
    botao = ('\n          <div class="hero__actions"><a class="btn btn--primary" href="%s#contato">'
             'Agendar conversa</a></div>' % p)
    secao = re.sub(r'\s*<figure class="pillar-hero__photo">[\s\S]*?</figure>', "", sec.group(0))
    secao = secao.replace('<section class="pillar-hero"', '<section class="pillar-hero pillar-hero--perfil"', 1)
    secao = RE_FIM_ABERTURA.sub(lambda m: botao + m.group(1) + retrato + m.group(2), secao, count=1)
    html = html[:sec.start()] + secao + html[sec.end():]
    html = html.replace(foto.group(0), "", 1)
    html = html.replace('<div class="profile">', '<div class="profile profile--texto">', 1)
    html = RE_LATERAL_PERFIL.sub(
        lambda m: m.group(1) + '<aside class="profile__aside">' + m.group(1) + m.group(2) + m.group(1) + "</aside>",
        html, count=1)
    return html


RE_BIO_PERFIL = re.compile(r'(<span class="eyebrow">Trajetória</span>)\n[ \t]*<p>([\s\S]*?)</p>')
RE_REDES_PERFIL = re.compile(r'\n[ \t]*(<p class="profile__links">[\s\S]*?</p>)')
RE_FRASE_ABERTURA = re.compile(r'(\n[ \t]*<p class="pillar-hero__lead">[\s\S]*?</p>)')
RE_ACOES_ABERTURA = re.compile(r'(<div class="hero__actions">[\s\S]*?</a>)(</div>)')


def compor_abertura_perfil(html: str) -> str:
    """Leva para a abertura o primeiro parágrafo da trajetória e os links das redes."""
    if "pillar-hero__portrait" not in html:
        return html
    if "pillar-hero__bio" not in html:
        bio = RE_BIO_PERFIL.search(html)
        if bio:
            html = html[:bio.start()] + bio.group(1) + html[bio.end():]
            html = RE_FRASE_ABERTURA.sub(
                lambda m: m.group(1) + '\n          <p class="pillar-hero__bio">' + bio.group(2) + "</p>", html, count=1)
    sec = RE_SECAO_PERFIL.search(html)
    if sec and "profile__links" not in sec.group(0):
        redes = RE_REDES_PERFIL.search(html)
        if redes:
            html = html.replace(redes.group(0), "", 1)
            compacto = re.sub(r"\s*\n\s*", "", redes.group(1))
            html = RE_ACOES_ABERTURA.sub(lambda m: m.group(1) + compacto + m.group(2), html, count=1)
    return html


RE_SECAO_PERFIL = re.compile(r'<section class="pillar-hero pillar-hero--perfil"[^>]*>[\s\S]*?</section>')
RE_RETRATO = re.compile(r'(<img[^>]*\bsrc="(?:\.\./)*)assets/(cecilia-galvao|thallys-lopo)\.jpg"')


def aplicar(caminho: Path) -> str | None:
    """Devolve o HTML com a moldura atual, ou None se a página não usa a folha."""
    html = caminho.read_text(encoding="utf-8")
    folha = RE_FOLHA.search(html)
    # As páginas de links (bio do Instagram) usam a folha, mas não têm cabeçalho
    # nem rodapé do site: ficam de fora com data-moldura="nao" no <body>.
    if not folha or 'data-moldura="nao"' in html:
        return None
    p = folha.group(1)
    rel = caminho.relative_to(RAIZ).as_posix()
    campos = dict(p=p, wa=WHATSAPP, inicio=p if p else "#topo")
    cabecalho = CABECALHO.format(**campos)
    rodape = RODAPE.format(**campos)
    botao = BOTAO_WA.format(**campos)

    # Fontes e marca de JavaScript no <head>
    if RE_FONTES.search(html):
        html = RE_FONTES.sub(lambda m: FONTES, html, count=1)
    else:
        html = html.replace(folha.group(0), FONTES + "\n  " + folha.group(0), 1)
    if MARCA_JS not in html:
        html = html.replace(folha.group(0), folha.group(0) + "\n  " + MARCA_JS, 1)

    # Cabeçalho
    if RE_CABECALHO.search(html):
        html = RE_CABECALHO.sub(lambda m: cabecalho, html, count=1)
    else:
        html = re.sub(r"(<body[^>]*>\n?)", lambda m: m.group(1) + "  " + cabecalho + "\n\n", html, count=1)

    # Rodapé
    if RE_RODAPE.search(html):
        html = RE_RODAPE.sub(lambda m: rodape, html, count=1)
    else:
        html = html.replace("</main>", "</main>\n\n  " + rodape, 1)

    # Botão flutuante de WhatsApp
    if RE_BOTAO.search(html):
        html = RE_BOTAO.sub(lambda m: botao, html, count=1)
    else:
        html = html.replace("</footer>", "</footer>\n\n  <!-- WhatsApp flutuante -->\n  " + botao, 1)

    # main.js presente (a 404 antiga não carregava)
    if "js/main.js" not in html:
        html = re.sub(r'(<script src="((?:\.\./)*|/)js/wa-tracking\.js" defer></script>)',
                      lambda m: m.group(1) + '\n  <script src="' + m.group(2) + 'js/main.js" defer></script>', html, count=1)

    # Abertura enxuta nas páginas de área
    if rel in AREAS:
        html = enxugar_abertura(html)

    # Perfil de sócio: retrato na abertura
    if rel in PERFIS:
        html = compor_abertura_perfil(abertura_perfil(html, p))

    # Foto da abertura
    if rel in FOTO_ABERTURA:
        arquivo, larg, alt = FOTO_ABERTURA[rel]
        figura = ('\n      <figure class="pillar-hero__photo"><img src="%sassets/bgl/%s" alt="" width="%d" height="%d" '
                  'fetchpriority="high"></figure>' % (p, arquivo, larg, alt))
        html = RE_ABERTURA.sub(lambda m: m.group(1) + figura, html, count=1)

    # Retratos dos sócios: versão tratada (as originais continuam para Open Graph)
    html = RE_RETRATO.sub(lambda m: m.group(1) + "assets/bgl/" + m.group(2) + '.jpg"', html)
    return html


def paginas() -> list[Path]:
    ignorar = {"prototipo", "ss", "_build", "node_modules", ".git"}
    return sorted(c for c in RAIZ.rglob("*.html") if not ignorar & set(c.relative_to(RAIZ).parts))


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    conferir = "--conferir" in sys.argv
    alvos = [(RAIZ / a).resolve() for a in args] if args else paginas()
    mudou = 0
    for caminho in alvos:
        novo = aplicar(caminho)
        if novo is None:
            if args:
                print("ignorada (sem css/styles.css ou marcada com data-moldura=\"nao\"):", caminho.relative_to(RAIZ))
            continue
        if novo != caminho.read_text(encoding="utf-8"):
            mudou += 1
            print(("mudaria: " if conferir else "atualizada: ") + caminho.relative_to(RAIZ).as_posix())
            if not conferir:
                caminho.write_text(novo, encoding="utf-8")
    print("%d página(s) %s." % (mudou, "a atualizar" if conferir else "atualizada(s)"))
    return 1 if (conferir and mudou) else 0


if __name__ == "__main__":
    sys.exit(main())
