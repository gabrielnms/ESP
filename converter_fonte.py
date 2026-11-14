
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from pprint import pformat


# ==================================================
# CONFIGURAÇÃO
# ==================================================

PASTA = Path(__file__).resolve().parent
PASTA_WINDOWS = Path(r"C:\Windows\Fonts")

ARQUIVO_REGULAR = "ARIAL.TTF"
ARQUIVO_NEGRITO = "ARLRDBD.TTF"

# Altura de referência para a rasterização.
# As dimensões individuais dos caracteres serão preservadas.
ALTURA_REFERENCIA = 12

CARACTERES = (
    " "
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz"
    "0123456789"
    "áàâãäéèêëíìîïóòôõöúùûüç"
    "ÁÀÂÃÄÉÈÊËÍÌÎÏÓÒÔÕÖÚÙÛÜÇ"
    "°"
    "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
)


# ==================================================
# LOCALIZAR ARQUIVOS
# ==================================================

def localizar_fonte(nome):

    caminhos = [
        PASTA / nome,
        PASTA_WINDOWS / nome
    ]

    for caminho in caminhos:
        if caminho.is_file():
            return caminho

    raise FileNotFoundError(
        f"Não encontrei o arquivo {nome}.\n"
        f"Coloque-o na pasta {PASTA}."
    )


# ==================================================
# CONVERTER FONTE
# ==================================================

def converter_fonte(caminho):

    fonte = ImageFont.truetype(
        str(caminho),
        ALTURA_REFERENCIA
    )

    ascent, descent = fonte.getmetrics()
    altura_linha = ascent + descent

    glyphs = {}

    for caractere in CARACTERES:

        esquerda, topo, direita, baixo = fonte.getbbox(
            caractere,
            anchor="ls"
        )

        largura = direita - esquerda
        altura = baixo - topo

        advance = round(fonte.getlength(caractere))

        # Espaços não possuem pixels visíveis.
        if largura <= 0 or altura <= 0:

            glyphs[caractere] = {
                "bitmap": [],
                "width": 0,
                "height": 0,
                "x_offset": esquerda,
                "y_offset": topo + ascent,
                "advance": advance
            }

            continue

        imagem = Image.new(
            "L",
            (largura, altura),
            0
        )

        desenho = ImageDraw.Draw(imagem)

        desenho.text(
            (-esquerda, -topo),
            caractere,
            font=fonte,
            fill=255,
            anchor="ls"
        )

        pixels = imagem.load()

        bitmap = []

        for y in range(altura):

            linha = 0

            for x in range(largura):

                if pixels[x, y] >= 128:
                    linha |= 1 << x

            bitmap.append(linha)

        glyphs[caractere] = {
            "bitmap": bitmap,
            "width": largura,
            "height": altura,
            "x_offset": esquerda,
            "y_offset": topo + ascent,
            "advance": advance
        }

    return {
        "glyphs": glyphs,
        "width": 0,
        "height": altura_linha,
        "line_height": altura_linha,
        "spacing": 0,
        "layout": "rows"
    }


# ==================================================
# SALVAR FONTES
# ==================================================

def salvar_fontes(font_1, font_3):

    destino = PASTA / "font_bitmap.py"

    with open(destino, "w", encoding="utf-8") as arquivo:

        arquivo.write("# Fontes para o driver ST7789\n\n")

        arquivo.write("FONT_1 = ")
        arquivo.write(
            pformat(font_1, width=100, sort_dicts=False)
        )

        arquivo.write("\n\nFONT_3 = ")
        arquivo.write(
            pformat(font_3, width=100, sort_dicts=False)
        )

        arquivo.write("\n")

    return destino


# ==================================================
# PROGRAMA PRINCIPAL
# ==================================================

def main():

    regular = localizar_fonte(ARQUIVO_REGULAR)
    negrito = localizar_fonte(ARQUIVO_NEGRITO)

    print("Convertendo Arial Regular...")
    font_1 = converter_fonte(regular)

    print("Convertendo Arial Bold...")
    font_3 = converter_fonte(negrito)

    destino = salvar_fontes(font_1, font_3)

    print("\nConversão concluída!")
    print("Arquivo:", destino)
    print("Caracteres por fonte:", len(CARACTERES))
    print("Altura de referência:", ALTURA_REFERENCIA, "pixels")


if __name__ == "__main__":
    main()
