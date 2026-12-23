#!/usr/bin/env python3
"""Gera as versões leves (WebP, em vários tamanhos) das imagens do site.

    python3 scripts/gerar-imagens.py            gera só o que falta ou mudou
    python3 scripts/gerar-imagens.py --tudo     refaz todas

Entrada: assets/*.jpg, assets/bgl/*.jpg e os dois logotipos em PNG.
Saída:   assets/web/NOME-LARGURA.webp. Os originais não são alterados.

Depois rode scripts/aplicar-moldura.py, que escreve o srcset nas páginas.
Página sem srcset continua funcionando com o JPG original: o ganho aqui é
de peso, nunca condição para a imagem aparecer. Requer Pillow.
"""
import glob
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "assets", "web")
LARGURAS = (480, 800, 1200, 1800)
QUALIDADE = 78

# As fotos do escritório foram entregues com um véu cinza (o branco parava perto
# de 60%). A versão web recupera a faixa de luz até este alvo, sem passar do
# ganho máximo. Estas ficam como estão, porque servem de fundo para texto:
ALVO, GANHO_MAX = 0.90, 1.42
FUNDO_DE_TEXTO = {"citacao", "contato"}
# Esta já foi entregue com a luz certa:
LUZ_PRONTA = {"cecilia-galvao"}


def recuperar_luz(im):
    hist = im.convert("L").histogram()
    limite, soma, p = sum(hist) * 0.995, 0, 255
    for i, n in enumerate(hist):
        soma += n
        if soma >= limite:
            p = i
            break
    ganho = max(1.0, min(GANHO_MAX, ALVO * 255 / max(p, 1)))
    tabela = [min(255, round(255 * (min(1.0, v / 255 * ganho) ** 1.05))) for v in range(256)]
    return im.point(tabela * 3)


def salvar(im, nome, largura, **kw):
    altura = round(im.height * largura / im.width)
    im.resize((largura, altura), Image.LANCZOS).save(
        os.path.join(SAIDA, f"{nome}-{largura}.webp"), "WEBP", method=6, **kw)


def uma_foto(tarefa):
    f, tudo = tarefa
    nome = os.path.splitext(os.path.basename(f))[0]
    do_escritorio = os.path.basename(os.path.dirname(f)) == "bgl"
    with Image.open(f) as cab:
        w = cab.width
    im, feitos = None, 0
    for l in [l for l in LARGURAS if l < w] + ([w] if w <= LARGURAS[-1] else []):
        destino = os.path.join(SAIDA, f"{nome}-{l}.webp")
        if not tudo and os.path.exists(destino) and os.path.getmtime(destino) >= os.path.getmtime(f):
            continue
        if im is None:
            im = Image.open(f).convert("RGB")
            if do_escritorio and nome not in FUNDO_DE_TEXTO | LUZ_PRONTA:
                im = recuperar_luz(im)
        salvar(im, nome, l, quality=QUALIDADE)
        feitos += 1
    return feitos


def main():
    tudo = "--tudo" in sys.argv
    os.makedirs(SAIDA, exist_ok=True)
    fontes = sorted(glob.glob(os.path.join(RAIZ, "assets", "bgl", "*.jpg")))
    fontes += [f for f in sorted(glob.glob(os.path.join(RAIZ, "assets", "*.jpg")))
               if os.path.basename(f).startswith(("cover", "guia-", "retrato-"))]
    with ProcessPoolExecutor() as grupo:
        feitos = sum(grupo.map(uma_foto, [(f, tudo) for f in fontes]))
    for nome, l in (("logo-mark", 176), ("logo-mark", 440), ("logo-bgl", 336)):
        destino = os.path.join(SAIDA, f"{nome}-{l}.webp")
        if tudo or not os.path.exists(destino):
            salvar(Image.open(os.path.join(RAIZ, "assets", nome + ".png")).convert("RGBA"), nome, l, quality=88)
            feitos += 1
    print(f"{feitos} arquivos gerados em assets/web")


if __name__ == "__main__":
    main()
