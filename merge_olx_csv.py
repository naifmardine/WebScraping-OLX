from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
CSV_DIR = ROOT / "csv"

OUTPUT_FILE = CSV_DIR / "olx_comercial_rj_details_final.csv"

def main():

    files = list(CSV_DIR.glob("olx_details_*.csv"))

    if not files:
        print("Nenhum CSV encontrado.")
        return

    print("Arquivos encontrados:", len(files))

    dfs = []

    for f in files:
        try:
            print("Lendo:", f.name)
            df = pd.read_csv(f)
            dfs.append(df)
        except Exception as e:
            print("Erro ao ler", f.name, e)

    if not dfs:
        print("Nenhum dado carregado.")
        return

    df = pd.concat(dfs, ignore_index=True)

    before = len(df)

    if "url" in df.columns:
        df = df.drop_duplicates(subset=["url"])
    else:
        df = df.drop_duplicates()

    after = len(df)

    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    print("\nMerge concluído")
    print("Linhas antes:", before)
    print("Linhas depois:", after)
    print("Arquivo final:", OUTPUT_FILE)


if __name__ == "__main__":
    main()