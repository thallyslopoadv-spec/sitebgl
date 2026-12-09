#!/usr/bin/env python3
"""Gera prototipo/prototipo-bgl-home.html: o protótipo num único arquivo.

As imagens entram embutidas (base64) e os links para as outras páginas
passam a apontar para o site publicado. Serve para abrir o protótipo
direto no navegador, sem servidor.

Uso:  python3 prototipo/gerar_arquivo_unico.py
"""
import base64
import mimetypes
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
SITE = "https://www.bgladvogados.com.br/"


def embutir(caminho):
    arquivo = (AQUI / caminho).resolve()
    tipo = mimetypes.guess_type(arquivo.name)[0] or "application/octet-stream"
    return f"data:{tipo};base64,{base64.b64encode(arquivo.read_bytes()).decode()}"


def main():
    html = (AQUI / "index.html").read_text(encoding="utf-8")
    cache = {}

    def trocar(m):
        caminho = m.group(2)
        if caminho not in cache:
            cache[caminho] = embutir(caminho)
        return f'{m.group(1)}="{cache[caminho]}"'

    html = re.sub(r'(src|srcset)="(\.\./assets/[^"]+)"', trocar, html)
    html = re.sub(r'<link rel="icon" href="\.\./assets/[^"]+">\n?', "", html)
    html = re.sub(r'href="\.\./([^"]*)"', lambda m: f'href="{SITE}{m.group(1)}"', html)
    assert "../" not in html, "sobrou caminho relativo"

    destino = AQUI / "prototipo-bgl-home.html"
    destino.write_text(html, encoding="utf-8")
    print(f"{destino.relative_to(RAIZ)}: {len(html) // 1024} KB, {len(cache)} imagens embutidas")


if __name__ == "__main__":
    main()
