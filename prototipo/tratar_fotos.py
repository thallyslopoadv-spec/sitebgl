#!/usr/bin/env python3
"""Tratamento das fotos do escritório para o site da BGL.

Uso:  python3 prototipo/tratar_fotos.py /caminho/para/as/fotos/originais

As fotos originais (BGL-1.jpg a BGL-58.jpg) não ficam no repositório, por
causa do tamanho. O script recorta, reduz e aplica o mesmo tratamento a
todas: contraste achatado, exposição menor, cor parcialmente retirada,
sombras puxadas para o azul do logotipo, vinheta e um pouco de grão.
O resultado vai para assets/bgl/.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

SAIDA = Path(__file__).resolve().parent.parent / "assets" / "bgl"
AZUL = np.array([0.055, 0.085, 0.160])  # azul quase preto do site

# Curvas de tom (entrada -> saída). Quanto mais baixa a ponta direita,
# mais escura e menos contrastada fica a imagem.
PRESETS = {
    # detalhe: a madeira fica em tom de nogueira, discreta; o azul conserva a cor
    "detalhe": dict(curva=[0.025, 0.125, 0.300, 0.505, 0.740], cor=0.20, cor_azul=1.0, cor_quente=0.50, azul=0.32, vinheta=0.40),
    # abertura: o mesmo tratamento, um pouco mais aberto nos meios-tons
    "abertura": dict(curva=[0.025, 0.140, 0.335, 0.555, 0.780], cor=0.20, cor_azul=1.0, cor_quente=0.50, azul=0.30, vinheta=0.34),
    # fundo: bem escuro, para ficar atrás de texto
    "fundo": dict(curva=[0.020, 0.095, 0.230, 0.400, 0.600], cor=0.14, cor_azul=0.95, cor_quente=0.36, azul=0.44, vinheta=0.45),
    # retrato: pele e madeira do fundo com cor contida, entorno frio
    "retrato": dict(curva=[0.025, 0.165, 0.385, 0.610, 0.810], cor=0.34, cor_azul=1.0, cor_quente=0.52, azul=0.28, vinheta=0.38),
    # capa: fotos de banco das publicações, claras de origem
    "capa": dict(curva=[0.025, 0.110, 0.250, 0.420, 0.620], cor=0.16, cor_azul=1.0, cor_quente=0.40, azul=0.46, vinheta=0.42),
}

# (foto, nome de saída, recorte em frações [esq, topo, dir, base], largura final, preset)
FOTOS = [
    (10, "abertura", (0.00, 0.300, 1.00, 0.900), 2000, "abertura"),
    (10, "abertura-vertical", (0.00, 0.200, 1.00, 0.930), 1100, "abertura"),
    (3, "escritorio-sala", (0.00, 0.300, 1.00, 0.744), 2000, "detalhe"),
    (16, "escritorio-bonsai", (0.00, 0.120, 1.00, 0.900), 900, "detalhe"),
    (19, "escritorio-quadro", (0.22, 0.240, 0.90, 0.700), 900, "detalhe"),
    (9, "area-empresarial", (0.00, 0.250, 1.00, 0.900), 1100, "detalhe"),
    (2, "area-trabalhista", (0.00, 0.300, 1.00, 0.850), 1100, "detalhe"),
    (14, "area-imobiliario", (0.00, 0.150, 1.00, 0.950), 1100, "detalhe"),
    (12, "area-civil", (0.00, 0.100, 1.00, 0.900), 1100, "detalhe"),
    (8, "para-quem", (0.00, 0.120, 1.00, 0.980), 1300, "detalhe"),
    (15, "citacao", (0.00, 0.180, 1.00, 0.700), 2000, "fundo"),
    (7, "espaco-quadros", (0.00, 0.000, 1.00, 1.000), 1600, "detalhe"),
    (6, "espaco-cartao", (0.00, 0.100, 1.00, 0.900), 1000, "detalhe"),
    (18, "espaco-tacas", (0.00, 0.100, 1.00, 0.900), 1000, "detalhe"),
    (4, "espaco-poltrona", (0.00, 0.150, 1.00, 0.950), 1000, "detalhe"),
    (5, "espaco-diplomas", (0.00, 0.050, 1.00, 0.850), 1000, "detalhe"),
    (11, "contato", (0.00, 0.180, 1.00, 0.900), 1400, "fundo"),
    (37, "cecilia-galvao", (0.02, 0.050, 0.98, 0.870), 900, "retrato"),
    (23, "thallys-lopo", (0.02, 0.020, 0.98, 0.840), 900, "retrato"),
]

# Capas das publicações (já no repositório, em assets/): recebem o mesmo
# tratamento para não destoarem das fotos do escritório.
CAPAS = [
    ("cover-o-que-conferir-antes-de-assinar-contrato-com-novo-parceiro-comercial.jpg", "capa-parceiro-comercial"),
    ("cover-notificacao-justica-do-trabalho-empresa.jpg", "capa-notificacao-trabalho"),
    ("cover-bens-penhorados-na-execucao.jpg", "capa-bens-penhorados"),
]

# Retoques pontuais, em frações da foto original: {foto: [((destino), (origem do remendo))]}.
RETOQUES = {}


def retocar(im, numero):
    w, h = im.size
    for destino, origem in RETOQUES.get(numero, []):
        d = (int(destino[0] * w), int(destino[1] * h), int(destino[2] * w), int(destino[3] * h))
        o = (int(origem[0] * w), int(origem[1] * h))
        tam = (d[2] - d[0], d[3] - d[1])
        remendo = im.crop((o[0], o[1], o[0] + tam[0], o[1] + tam[1]))
        mascara = Image.new("L", tam, 0)
        borda = max(2, tam[1] // 8)
        mascara.paste(255, (borda, borda, tam[0] - borda, tam[1] - borda))
        mascara = mascara.filter(ImageFilter.GaussianBlur(borda / 2))
        im.paste(remendo, d[:2], mascara)
    return im


def tratar(im, curva, cor, azul, vinheta, cor_azul=None, cor_quente=None, semente=7):
    a = np.asarray(im, dtype=np.float32) / 255.0
    pesos = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    lum = (a * pesos).sum(axis=2, keepdims=True)

    # 1. retira parte da cor (cor=1 mantém tudo, cor=0 vira preto e branco).
    #    Com cor_azul, o que já é azul na foto (cartão, parede, tela) conserva
    #    a cor, e só os tons quentes da madeira e da luz são retirados.
    if cor_azul is not None:
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        quanto_azul = np.clip((b - np.maximum(r, g)) * 6.0 + 0.15, 0.0, 1.0)[..., None]
        cor = cor + (cor_azul - cor) * quanto_azul
    #    Com cor_quente, a madeira e a luz quente conservam parte da cor; a
    #    curva de tom, logo abaixo, escurece o dourado para um tom de nogueira.
    if cor_quente is not None:
        r, b = a[..., 0], a[..., 2]
        quanto_quente = np.clip((r - b) * 3.5 - 0.10, 0.0, 1.0)[..., None]
        cor = cor + (cor_quente - cor) * quanto_quente
        a = a.copy()
        a[..., 1] *= 1.0 - 0.05 * quanto_quente[..., 0]  # dourado um pouco menos esverdeado
    a = lum + (a - lum) * cor

    # 2. curva de tom: escurece e achata o contraste
    xs = np.linspace(0.0, 1.0, len(curva))
    a = np.interp(a, xs, curva).astype(np.float32)
    lum = (a * pesos).sum(axis=2, keepdims=True)

    # 3. sombras e meios-tons puxados para o azul do logotipo
    peso = azul * (1.0 - lum) ** 1.4
    tinta = AZUL.astype(np.float32) + lum * np.array([0.78, 0.86, 1.00], dtype=np.float32)
    a = a * (1.0 - peso) + np.clip(tinta, 0, 1) * peso

    # 4. vinheta
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    a *= (1.0 - vinheta * np.clip(d, 0, 1) ** 2.2)[..., None]

    # 5. grão discreto
    rng = np.random.default_rng(semente)
    a += rng.normal(0.0, 0.012, size=(h, w, 1)).astype(np.float32)

    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    origem = Path(sys.argv[1])
    SAIDA.mkdir(parents=True, exist_ok=True)
    for numero, nome, recorte, largura, preset in FOTOS:
        im = Image.open(origem / f"BGL-{numero}.jpg").convert("RGB")
        im = retocar(im, numero)
        w, h = im.size
        e, t, d, b = recorte
        im = im.crop((int(e * w), int(t * h), int(d * w), int(b * h)))
        if im.width > largura:
            im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
        im = tratar(im, **PRESETS[preset])
        destino = SAIDA / f"{nome}.jpg"
        im.save(destino, "JPEG", quality=80, progressive=True, optimize=True)
        print(f"{destino.name:28s} {im.width}x{im.height}  {destino.stat().st_size // 1024} KB")
    for arquivo, nome in CAPAS:
        im = Image.open(SAIDA.parent / arquivo).convert("RGB")
        im = tratar(im, **PRESETS["capa"])
        destino = SAIDA / f"{nome}.jpg"
        im.save(destino, "JPEG", quality=80, progressive=True, optimize=True)
        print(f"{destino.name:28s} {im.width}x{im.height}  {destino.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
