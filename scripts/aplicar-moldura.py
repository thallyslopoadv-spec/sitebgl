#!/usr/bin/env python3
"""Aplica a mesma moldura a todas as páginas do site.

    python3 scripts/aplicar-moldura.py              escreve
    python3 scripts/aplicar-moldura.py --conferir   só diz o que mudaria

Moldura é o que se repete: cabeçalho com menu, rodapé, botão de WhatsApp,
folhas de estilo, fontes e o srcset das imagens. Mude aqui e rode, em vez de editar página por
página. Pode rodar quantas vezes quiser: o resultado é o mesmo.

Entram as páginas que usam css/styles.css ou css/artigos.css. As de links da bio, marcadas com
data-moldura="nao", recebem só as fontes e as imagens. As landing pages
(avaliação, calculadora, dívida empresarial) e os redirecionamentos ficam fora.
"""
import glob
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FRENTES = (
    ("Patrimônio", (
        ("direito-imobiliario", "Direito Imobiliário", "Compra e venda, atraso na entrega e distrato"),
        ("direito-civel", "Direito Civil", "Execuções, cobranças e indenizações"),
    )),
    ("Empresas", (
        ("direito-empresarial", "Direito Empresarial", "Contratos, parcerias e proteção do negócio"),
        ("trabalhista-empresarial", "Trabalhista Empresarial", "Defesa em reclamações e auditoria"),
    )),
)
MAPA = "https://www.google.com/maps/search/?api=1&amp;query=-16.695603,-49.291391"
ICO_WA = '<svg viewBox="0 0 32 32" fill="currentColor" aria-hidden="true"><path d="M16 3C9 3 3.3 8.7 3.3 15.7c0 2.5.7 4.8 1.9 6.8L3 29l6.7-2.1c2 1.1 4.2 1.6 6.3 1.6 7 0 12.7-5.7 12.7-12.7S23 3 16 3Zm0 23c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4 1.2 1.3-3.9-.3-.4a10.4 10.4 0 0 1-1.6-5.5C5.6 10 10.2 5.4 16 5.4S26.4 10 26.4 15.7 21.8 26 16 26Zm5.9-7.7c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.6-1.6-.9-.8-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.2.2 2.1 3.3 5.2 4.6.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.9-.8 2.1-1.5.3-.7.3-1.4.2-1.5-.1-.2-.3-.2-.6-.4Z"/></svg>'

# Largura em que cada imagem aparece, pela classe do bloco onde ela está.
TAMANHOS = {
    "hero__media": "(max-width: 900px) 100vw, 88vw",
    "roda__foto": "300px",
    "place__sala": "(max-width: 900px) 125vw, 66vw",
    "place__faixa": "(max-width: 900px) 60vw, 480px",
    "pub__cover": "(max-width: 900px) 92vw, 700px",
    "pillar-hero__photo": "(max-width: 900px) 100vw, 50vw",
    "pillar-hero__portrait": "(max-width: 900px) 330px, 520px",
    "post-card__cover": "(max-width: 700px) 92vw, 400px",
    "pub-card__media": "(max-width: 700px) 92vw, 400px",
    "pub-feature__media": "(max-width: 900px) 92vw, 720px",
    "article-hero__bg": "(max-width: 900px) 100vw, 580px",
    "author-box": "140px",
    "ebook__capa": "150px",
    "bio__hero": "480px",
    "link-card": "64px",
}


def cabecalho(b, casa, pagina):
    ini = "" if pagina == "index.html" else casa
    aqui = lambda alvo: ' aria-current="page"' if pagina == alvo + "/index.html" else ""
    grupos = ""
    for frente, areas in FRENTES:
        itens = "".join(
            f'\n              <a href="{b}{slug}/"{aqui(slug)}><b>{nome}</b><span>{resumo}</span></a>'
            for slug, nome, resumo in areas)
        grupos += f'\n            <div class="nav__front">\n              <p>{frente}</p>{itens}\n            </div>'
    return f'''<header class="header" id="topo">
    <div class="wrap">
      <a class="brand" href="{casa if pagina != "index.html" else "#topo"}" aria-label="BGL Advogados, início">
        <img src="{b}assets/marca/monograma-prata.svg" alt="" width="1000" height="637">
        <img src="{b}assets/marca/nome-prata.svg" alt="" width="1000" height="57">
      </a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="nav"><span class="menu-toggle__txt">Menu</span><i aria-hidden="true"></i></button>
      <nav class="nav" id="nav" aria-label="Principal">
        <div class="nav__group">
          <a href="{ini}#atuacao">Atuação</a>
          <button class="nav__more" type="button" aria-expanded="false" aria-controls="nav-areas" aria-label="Mostrar as áreas de atuação"><svg viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M1 1.5 6 6.5l5-5"/></svg></button>
          <div class="nav__panel" id="nav-areas">{grupos}
          </div>
        </div>
        <a href="{ini}#para-quem">Para quem atuamos</a>
        <a href="{ini}#socios">Advogados</a>
        <a href="{ini}#escritorio">O escritório</a>
        <a href="{b}publicacoes/"{aqui("publicacoes")}>Publicações</a>
        <a class="btn" href="https://wa.me/5562992509988?text=Ol%C3%A1%21%20Vim%20pelo%20site%20da%20BGL%20e%20gostaria%20de%20agendar%20uma%20consulta." target="_blank" rel="noopener">Agendar consulta</a>
      </nav>
    </div>
  </header>'''


def rodape(b, casa, pagina):
    ini = "" if pagina == "index.html" else casa
    areas = "\n".join(f'            <li><a href="{b}{slug}/">{nome}</a></li>'
                      for _, grupo in reversed(FRENTES) for slug, nome, _ in grupo)
    return f'''<footer class="footer">
    <div class="wrap">
      <div class="footer__grid">
        <div>
          <img src="{b}assets/marca/monograma-prata.svg" alt="BGL Advogados" width="1000" height="637" loading="lazy">
          <p>Advocacia boutique em Goiânia, patrimonial e para empresas.</p>
        </div>
        <div>
          <h2>Atuação</h2>
          <ul>
{areas}
          </ul>
        </div>
        <div>
          <h2>Escritório</h2>
          <ul>
            <li><a href="{ini}#escritorio">O escritório</a></li>
            <li><a href="{ini}#socios">Advogados</a></li>
            <li><a href="{b}publicacoes/">Publicações</a></li>
            <li><a href="{ini}#contato">Contato</a></li>
          </ul>
        </div>
        <div>
          <h2>Contato</h2>
          <ul>
            <li><a href="https://wa.me/5562992509988" target="_blank" rel="noopener">(62) 99250-9988</a></li>
            <li><a href="mailto:contato@bgladvogados.com.br">contato@bgladvogados.com.br</a></li>
          </ul>
          <p>Edifício Terra Office, Sala 1301-A<br>Avenida C4, Qd. 49, Lt. 1 a 14<br>Jardim América, Goiânia/GO<br>74265-040</p>
          <p><a class="footer__map" href="{MAPA}" target="_blank" rel="noopener">Como chegar</a></p>
        </div>
      </div>
      <img class="footer__nome" src="{b}assets/marca/nome-prata.svg" alt="Brito Galvão &amp; Lopo Advogados" width="1000" height="57" loading="lazy">
      <div class="footer__legal">
        <p>© <span data-year>2026</span> BGL Advogados · Brito Galvão &amp; Lopo Advogados · Sociedade inscrita na OAB/GO sob o n. 9.952.</p>
        <p>Este site tem caráter meramente informativo e não constitui publicidade, propaganda ou captação de clientela vedada pelo Código de Ética da OAB. As informações aqui contidas não substituem a consulta jurídica.</p>
      </div>
    </div>
  </footer>'''


def variantes():
    v = {}
    for f in glob.glob(os.path.join(RAIZ, "assets", "web", "*.webp")):
        nome, larg = os.path.basename(f)[:-5].rsplit("-", 1)
        v.setdefault(nome, []).append(int(larg))
    return {k: sorted(x) for k, x in v.items()}


def imagens(s, web):
    def troca(m):
        tag = m.group(0)
        src = re.search(r'\ssrc="([^"]*?)assets/(bgl/)?([^"/]+)\.(jpg|png)"', tag)
        if not src or src.group(3) not in web or (src.group(2) is None and src.group(3) in ("cecilia-galvao", "thallys-lopo")):
            return tag
        base, nome, larguras = src.group(1), src.group(3), web[src.group(3)]
        tag = re.sub(r'\s(srcset|sizes)="[^"]*"', "", tag)
        if nome.startswith("logo-"):
            menor = f'{base}assets/web/{nome}-{larguras[0]}.webp'
            grande = 'watermark' in tag or '__mark' in tag
            return tag.replace(" src=", f' srcset="{base}assets/web/{nome}-{larguras[-1]}.webp" src=' if grande else f' srcset="{menor}" src=', 1)
        # A classe mais próxima, antes da imagem ou nela mesma, diz onde ela está.
        antes = s[max(0, m.start() - 6000):m.start()] + tag
        tam = "100vw"
        for classes in re.findall(r'class="([^"]*)"', antes):
            for c in classes.split():
                tam = TAMANHOS.get(c, tam)
        if 'loading="lazy"' in tag and "vw" in tam:
            tam = "auto, " + tam
        conj = ", ".join(f"{base}assets/web/{nome}-{l}.webp {l}w" for l in larguras)
        return tag.replace(" src=", f' srcset="{conj}" sizes="{tam}" src=', 1)
    return re.sub(r"<img\b[^>]*>", troca, s)


def folhas(s, b, pagina):
    """Folhas de estilo e fontes. As páginas de publicacoes/ têm folha própria
    (artigos.css), para que mudanças na parte institucional não as alcancem."""
    s = re.sub(r'\s*<!-- Fontes \([^>]*-->', "", s)
    s = re.sub(r'\s*<link[^>]*href="https://fonts\.(?:googleapis|gstatic)\.com[^>]*>', "", s)
    s = re.sub(r'\s*<link rel="preload"[^>]*assets/fonts/[^>]*>', "", s)
    s = re.sub(r'\s*<link rel="stylesheet" href="[^"]*css/moldura\.css">', "", s)
    artigo = pagina.startswith("publicacoes/")
    pre = "".join(f'\n  <link rel="preload" href="{b}assets/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>'
                  for f in ("bodoni-moda" if artigo else "forum", "dm-sans"))
    folha = f'\n  <link rel="stylesheet" href="{b}css/{"artigos" if artigo else "styles"}.css">'
    moldura = "" if 'data-moldura="nao"' in s else f'\n  <link rel="stylesheet" href="{b}css/moldura.css">'
    return re.sub(r'\s*<link rel="stylesheet" href="[^"]*css/(?:styles|artigos)\.css">', lambda m: pre + folha + moldura, s, count=1)


# Se o main.js não carregar, a classe js sai e nada fica escondido à espera dele.
SCRIPT_JS = "<script>document.documentElement.classList.add('js');setTimeout(function(){if(!window.bglPronto)document.documentElement.classList.remove('js')},4000);</script>"


def aplicar(pagina, s, web):
    if pagina == "404.html":
        b = casa = "/"
    else:
        b = "../" * pagina.count("/")
        casa = b or "./"
    s = folhas(s, b, pagina)
    if 'data-moldura="nao"' not in s:
        s = re.sub(r"<script>document\.documentElement\.classList\.add\('js'\);.*?</script>", lambda m: SCRIPT_JS, s, count=1)
        s = re.sub(r'<header class="header".*?</header>', lambda m: cabecalho(b, casa, pagina), s, count=1, flags=re.S)
        s = re.sub(r'<footer class="footer".*?</footer>', lambda m: rodape(b, casa, pagina), s, count=1, flags=re.S)
        s = re.sub(r'<a class="wa-float".*?</a>', lambda m: f'<a class="wa-float" href="https://wa.me/5562992509988" target="_blank" rel="noopener" aria-label="Falar pelo WhatsApp">{ICO_WA}</a>', s, count=1, flags=re.S)
        if "main.js" not in s or '<header class="header"' not in s or '<footer class="footer"' not in s:
            print("ATENÇÃO, moldura incompleta em", pagina)
    return imagens(s, web)


def main():
    conferir, web, mudou = "--conferir" in sys.argv, variantes(), 0
    for f in sorted(glob.glob(os.path.join(RAIZ, "**", "*.html"), recursive=True)):
        pagina = os.path.relpath(f, RAIZ).replace(os.sep, "/")
        with open(f, encoding="utf-8", newline="") as arq:
            s = arq.read()
        if not re.search(r'href="[^"]*css/(?:styles|artigos)\.css"', s) or pagina.startswith("ss/"):
            continue
        novo = aplicar(pagina, s, web)
        if novo != s:
            mudou += 1
            print(("mudaria  " if conferir else "escrita  ") + pagina)
            if not conferir:
                with open(f, "w", encoding="utf-8", newline="") as arq:
                    arq.write(novo)
    print(f"{mudou} página(s)" + (" fora do padrão" if conferir else " atualizada(s)"))


if __name__ == "__main__":
    main()
