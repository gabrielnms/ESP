import csv
import re
from openpyxl import load_workbook

arquivos = [
    r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\NF\Ultima\planilha de NF.xlsx",
    r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\H2\NF\Ultima\Ultimo Reembolso 2\Reembolso.xlsx",
]
saida = r"C:\Users\Projeto CEP\OneDrive\Área de Trabalho\unico.csv"


def fmt(v):
    return "" if v is None else v


def norm(cab):
    """Versão do cabeçalho só para comparar: sem espaços extras, sem
    diferença de maiúscula/minúscula e sem colunas vazias no final."""
    out = []
    for c in cab:
        t = "" if c is None else str(c)
        t = t.replace("\xa0", " ")
        t = re.sub(r"\s+", " ", t).strip().casefold()
        out.append(t)
    while out and out[-1] == "":
        out.pop()
    return out


cab_ref = None
n_col = 0
total = 0
ignoradas = []

with open(saida, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")

    for arq in arquivos:
        wb = load_workbook(arq, read_only=True, data_only=True)

        for ws in wb.worksheets:
            if ws.sheet_state != "visible":
                continue  # pula abas ocultas

            linhas = ws.iter_rows(values_only=True)
            cab = next(linhas, None)
            if cab is None or all(c is None for c in cab):
                print(f"{arq} [{ws.title}]: vazia, ignorada")
                continue

            cab_n = norm(cab)

            if cab_ref is None:
                # primeira aba: define o cabeçalho que vai para o CSV (uma única vez)
                cab_ref = cab_n
                n_col = len(cab_ref)
                w.writerow([fmt(c) for c in cab][:n_col])
            elif cab_n != cab_ref:
                ignoradas.append((arq, ws.title))
                print(f"ATENÇÃO {arq} [{ws.title}]: cabeçalho diferente, aba IGNORADA")
                print(f"   colunas na referência: {len(cab_ref)} | nesta aba: {len(cab_n)}")
                for i in range(max(len(cab_ref), len(cab_n))):
                    a = cab_ref[i] if i < len(cab_ref) else "(não existe)"
                    b = cab_n[i] if i < len(cab_n) else "(não existe)"
                    if a != b:
                        print(f"   coluna {i + 1}: referência={a!r}  desta aba={b!r}")
                continue

            n = 0
            for lin in linhas:
                if all(c is None for c in lin):
                    continue  # pula linhas totalmente em branco
                lin = list(lin[:n_col]) + [None] * (n_col - len(lin))
                w.writerow([fmt(c) for c in lin])
                n += 1

            total += n
            print(f"{arq} [{ws.title}]: {n:,} linhas")

        wb.close()

print(f"\nTOTAL: {total:,} linhas em {saida}")
if ignoradas:
    print("\nAbas ignoradas por cabeçalho diferente (confira):")
    for arq, aba in ignoradas:
        print(f"  {arq} [{aba}]")
else:
    print("Nenhuma aba ignorada.")