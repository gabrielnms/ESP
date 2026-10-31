
from PIL import Image
from pathlib import Path

# Pasta onde ficam as imagens a serem convertidas
    #caminho no notebook
note_caminho_folder= r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\CPP\Platformio\build\display"    
    #caminho no DeskTop       
desk_caminho_folder = r"C:\Users\gabri\Desktop\ESP32\display"



while True:
    resp = input("(N)otebook ou (D)esktop \n>>>").upper()
    
    if resp != "N" and resp != "D":
        print("opção invalida")
    else:

        while True:
            resp_img = input("qual nome da imagem a ser convertida? \n>>> ")
            if resp=="D":             
                caminho_completostr = rf"{desk_caminho_folder}\{resp_img}.png"
            else:
                caminho_completostr = rf"{note_caminho_folder}\{resp_img}.png"       
            caminho_completo=Path(caminho_completostr) 
            if caminho_completo.is_file():
                print(f"✅ Arquivo encontrado: {caminho_completo} \n")
                print(f"Tamanho: {caminho_completo.stat().st_size} bytes \n")
                break
            elif caminho_completo.exists():
                print(f"⚠️ O caminho existe, mas NÃO é um arquivo: {caminho_completo} \n Digite Novamente\n")
            else:
                print(f"❌ Arquivo não encontrado: {caminho_completo} \nDigite Novamente\n")

    break


caminho_imagem=caminho_completostr
caminho_saida= caminho_completostr.replace(".png","RGB.rgb")
caminho_mascara= caminho_completostr.replace(".png","MASK.mask")
caminho_verificacao= caminho_completostr.replace(".png","verificação.png")
caminho_verificacao_mask= caminho_completostr.replace(".png","mask.png")
caminho_verificacao_cores= caminho_completostr.replace(".png","cores.png")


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
