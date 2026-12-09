#!/usr/bin/env python3
"""Gera a versão de conferência de uma página: um único arquivo .html, com a
folha de estilos, os scripts e as imagens embutidos, para abrir direto no
navegador ou enviar a alguém. Os links para outras páginas passam a apontar
para o site publicado. Não é usado pelo site; serve só para revisão.

    python3 scripts/gerar-arquivo-unico.py index.html saida/home.html
    python3 scripts/gerar-arquivo-unico.py trabalhista-empresarial/index.html saida/area.html
"""
import base64
import io
import mimetypes
import posixpath
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITE = "https://www.bgladvogados.com.br/"
LADO_MAXIMO = 1500  # as fotos são reduzidas para o arquivo não ficar pesado


def resolver(base: str, caminho: str) -> str:
    """Caminho relativo à raiz do site, a partir da pasta `base`."""
    if caminho.startswith("/"):
        return caminho.lstrip("/")
    return posixpath.normpath(posixpath.join(base, caminho))


def embutir(rel: str, cache: dict) -> str:
    if rel not in cache:
        arquivo = RAIZ / rel
        dados = arquivo.read_bytes()
        tipo = mimetypes.guess_type(arquivo.name)[0] or "application/octet-stream"
        if tipo == "image/jpeg":
            try:
                from PIL import Image
                im = Image.open(io.BytesIO(dados))
                if max(im.size) > LADO_MAXIMO:
                    im.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
                    saida = io.BytesIO()
                    im.convert("RGB").save(saida, "JPEG", quality=80, optimize=True)
                    dados = saida.getvalue()
            except ImportError:
                pass
        cache[rel] = "data:%s;base64,%s" % (tipo, base64.b64encode(dados).decode())
    return cache[rel]


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    pagina, destino = sys.argv[1], Path(sys.argv[2])
    base = posixpath.dirname(pagina)
    html = (RAIZ / pagina).read_text(encoding="utf-8")
    cache: dict = {}
    local = r'(?!https?:|data:|#|mailto:|tel:)([^"]+)'

    # Folha de estilos embutida, com as imagens de fundo
    def folha(m):
        rel = resolver(base, m.group(1))
        css = (RAIZ / rel).read_text(encoding="utf-8")
        pasta = posixpath.dirname(rel)
        css = re.sub(r'url\("(?!data:)([^"]+)"\)', lambda u: 'url("%s")' % embutir(resolver(pasta, u.group(1)), cache), css)
        return "<style>\n" + css + "\n</style>"
    html = re.sub(r'<link rel="stylesheet" href="' + local + r'">', folha, html)

    # Scripts locais embutidos
    def script(m):
        return "<script>\n" + (RAIZ / resolver(base, m.group(1))).read_text(encoding="utf-8") + "\n</script>"
    html = re.sub(r'<script src="' + local + r'"[^>]*></script>', script, html)

    # Imagens
    html = re.sub(r'\b(src|srcset)="' + local + r'"',
                  lambda m: '%s="%s"' % (m.group(1), embutir(resolver(base, m.group(2)), cache)), html)
    html = re.sub(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>\n?', "", html)

    # Links internos passam a apontar para o site publicado
    def link(m):
        rel = resolver(base, m.group(1))
        return 'href="%s%s"' % (SITE, "" if rel == "." else rel)
    html = re.sub(r'href="' + local + r'"', link, html)

    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html, encoding="utf-8")
    print("%s: %d KB, %d arquivos embutidos" % (destino, len(html.encode()) // 1024, len(cache)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
