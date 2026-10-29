from PIL import Image

# Caminho completo do arquivo PNG
caminho_imagem = r"C:\Users\gabri\Desktop\ESP32\display\chatthermometer.png"

# Caminho completo do arquivo RGB565 que será criado
caminho_saida = r"C:\Users\gabri\Desktop\ESP32\display\chat 2thermometer.rgb"

# Abre a imagem indicada pelo caminho
imagem = Image.open(caminho_imagem)

###
print("Modo original:", imagem.mode)
print("Pixel do canto:", imagem.getpixel((0, 0)))
print("Pixel central:", imagem.getpixel((400, 400)))
###

# Define as dimensões
imagem = imagem.resize((48, 48), Image.Resampling.LANCZOS)

# Converte a imagem para RGB
###imagem = imagem.convert("RGB")

# fundo = Image.new("RGBA", imagem.size, (255, 255, 255, 255))
# imagem = Image.alpha_composite(fundo, imagem)
# imagem = imagem.convert("RGB")

# Cria uma versão vermelha, preservando a transparência original
alfa = imagem.getchannel("A")

imagem_vermelha = Image.new(
    "RGBA",
    imagem.size,
    (255, 0, 0, 255)
)

imagem_vermelha.putalpha(alfa)
imagem = imagem_vermelha

# Mantém o fundo branco neste teste
fundo = Image.new(
    "RGBA",
    imagem.size,
    (0, 255, 255, 255)
)

imagem = Image.alpha_composite(fundo, imagem)
imagem = imagem.convert("RGB")

# Grava os pixels no formato RGB565
with open(caminho_saida, "wb") as arquivo:
    for r, g, b in imagem.getdata():
        pixel = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

        arquivo.write(bytes([
            (pixel >> 8) & 0xFF,
            pixel & 0xFF
        ]))

imagem.save(r"C:\Users\gabri\Desktop\ESP32\display\verificacao.png")
print(imagem.size, imagem.mode)

print("Conversão concluída!")
print("Arquivo criado em:", caminho_saida)
