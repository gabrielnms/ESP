
from PIL import Image

# Caminho da imagem original
    #caminho notebook
note_caminho_imagem = r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\CPP\Platformio\build\display\chatthermometer.png"    
    #caminho DeskTop       
desk_caminho_imagem = r"C:\Users\gabri\Desktop\ESP32\display\chatthermometer.png"

# Arquivo RGB565
    #caminho notebook
note_caminho_saida = r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\CPP\Platformio\build\display\chat 2thermometer.rgb"
    #caminho DeskTop    
desk_caminho_saida = r"C:\Users\gabri\Desktop\ESP32\display\chat 2thermometer.rgb"

# Arquivo da máscara
    #caminho notebook
note_caminho_mascara = r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\CPP\Platformio\build\display\chat 2thermometer.mask"
    #caminho DeskTop       
desk_caminho_mascara = r"C:\Users\gabri\Desktop\ESP32\display\chat 2thermometer.mask"

# Imagens de verificação
    #caminho notebook
note_caminho_verificacao = r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\CPP\Platformio\build\display\verificacao.png"
note_caminho_verificacao_mask = r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\CPP\Platformio\build\display\verificacaomask.png"
note_caminho_verificacao_cores = r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\CPP\Platformio\build\display\verificacao_cores.png"
    #caminho DeskTop 
desk_caminho_verificacao = r"C:\Users\gabri\Desktop\ESP32\display\verificacao.png"
desk_caminho_verificacao_mask = r"C:\Users\gabri\Desktop\ESP32\display\verificacaomask.png"
desk_caminho_verificacao_cores = r"C:\Users\gabri\Desktop\ESP32\display\verificacao_cores.png"

while True:
    resp = input("(N)otebook ou (D)esktop \n>>>").upper()
    if resp != "N" and resp != "D":
        print("opção invalida")
    else: 
        break

if resp =="D":
    caminho_imagem=desk_caminho_imagem
    caminho_saida= desk_caminho_saida
    caminho_mascara= desk_caminho_mascara
    caminho_verificacao= desk_caminho_verificacao
    caminho_verificacao_mask= desk_caminho_verificacao_mask
    caminho_verificacao_cores= desk_caminho_verificacao_cores
else:
    caminho_imagem= note_caminho_imagem
    caminho_saida= note_caminho_saida
    caminho_mascara= note_caminho_mascara
    caminho_verificacao= note_caminho_verificacao
    caminho_verificacao_mask= note_caminho_verificacao_mask
    caminho_verificacao_cores= note_caminho_verificacao_cores



# 1. Abre e redimensiona a imagem
imagem = Image.open(caminho_imagem).convert("RGBA")

print("Modo original:", imagem.mode)
print("Pixel do canto:", imagem.getpixel((0, 0)))
print("Pixel central:", imagem.getpixel((400, 400)))

imagem = imagem.resize((48, 48), Image.Resampling.LANCZOS)


# 2. Extrai a máscara da transparência original
mascara = imagem.getchannel("A")

# Salva a máscara como arquivo binário
with open(caminho_mascara, "wb") as arquivo:
    arquivo.write(mascara.tobytes())


# 3. Gera a imagem visual da máscara
# Branco = objeto; preto = fundo; cinza = bordas suavizadas
imagem_mask = mascara.convert("L")
imagem_mask.save(caminho_verificacao_mask)


# 4. Cria o termômetro vermelho sobre fundo ciano
objeto_vermelho = Image.new(
    "RGBA",
    imagem.size,
    (255, 0, 0, 255)
)
objeto_vermelho.putalpha(mascara)

fundo_ciano = Image.new(
    "RGBA",
    imagem.size,
    (0, 255, 255, 255)
)

imagem_verificacao = Image.alpha_composite(
    fundo_ciano,
    objeto_vermelho
)

imagem_verificacao.save(caminho_verificacao)


# 5. Simula a aplicação da máscara com outras cores
# Exemplo: objeto verde sobre fundo preto
cor_objeto = (0, 255, 0)
cor_fundo = (0, 0, 0)

objeto_teste = Image.new(
    "RGBA",
    imagem.size,
    (*cor_objeto, 255)
)
objeto_teste.putalpha(mascara)

fundo_teste = Image.new(
    "RGBA",
    imagem.size,
    (*cor_fundo, 255)
)

imagem_cores = Image.alpha_composite(
    fundo_teste,
    objeto_teste
)

imagem_cores.save(caminho_verificacao_cores)


# 6. Converte a imagem de teste vermelho/ciano para RGB565
imagem_rgb = imagem_verificacao.convert("RGB")

with open(caminho_saida, "wb") as arquivo:
    for r, g, b in imagem_rgb.getdata():
        pixel = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

        arquivo.write(bytes([
            (pixel >> 8) & 0xFF,
            pixel & 0xFF
        ]))


# 7. Mostra os resultados
print()
print("Dimensões:", imagem.size)
print("RGB565:", caminho_saida)
print("Máscara binária:", caminho_mascara)
print("Máscara visual:", caminho_verificacao_mask)
print("Imagem vermelho/ciano:", caminho_verificacao)
print("Simulação verde/preto:", caminho_verificacao_cores)
print("Conversão concluída!")
