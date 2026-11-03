from pathlib import Path

note_caminho_imagem = r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\CPP"
resp = input("qual nome do arquivo?")

# foto="exemplo.png"
caminho_completo = rf"{note_caminho_imagem}\{resp}.png"
print(f"{caminho_completo}\n")

# "até aqui é possivel digitar apenas o nome da imagem e com o diretorio ja pre cadastrado mostrar o endereço completo da imagem. Para esse caso" #
caminho_completo=Path(caminho_completo)
if caminho_completo.is_file():
    print(f"✅ Arquivo encontrado: {caminho_completo}")
    print(f"Tamanho: {caminho_completo.stat().st_size} bytes")
elif caminho_completo.exists():
    print(f"⚠️ O caminho existe, mas NÃO é um arquivo: {caminho_completo}")
else:
    print(f"❌ Arquivo não encontrado: {caminho_completo}")

# "str não tem o método .is_file(). Esse método só existe em objetos Path (do pathlib). Por isso é preciso converter o caminho_completo em Path para poder o programa interpretar e entrar na condicional"#

    """
   Para o converter2.py

   Para o conversor de imagem a gente precisaria sempre fornecer o caminho completo. O que era necessario:
   ❓ Preservar diretorio dos computadores, tando o note como o desktop
   ❓ Se precisar converter outras imagens facilitar para que tenha que mudar o diretorio em todas as variaveis, podendo ocasionar até erro de digitação
   ❓ Validar se o que escrevi faz sentindo uma vez que vou salvar a imagem em uma unica pasta
   
    Dito isto o que consegui fazer aqui:
    ✔️ Preservei o caminho no local onde estou salvando os aquivos para serme convertidos para o display >>> note_caminho_imagem
    ✔️ Consegui digitar o nome da nova imagem que eu quero sem alterar em todas as variaveis
    ✔️ Consegui concatenar para que uma unica variavel mostre onde a nova imagem desse ser procurada ou criada
    ✔️ A logica agora vai me permitir criar e procurar qualquer imagem para ser usada no display
    
    """
