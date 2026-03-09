from pathlib import Path
import shutil

from model.driver import Driver
from model.link_collector import LinkCollector


ROOT_DIR = Path(__file__).resolve().parent
CSV_DIR = ROOT_DIR / "csv"
LINKS_CSV = CSV_DIR / "olx_links.csv"
WEBDRIVER_PATH = ROOT_DIR / "WebDriver" / "msedgedriver.exe"


def clear_csv_folder(csv_dir: Path):
    if csv_dir.exists():
        shutil.rmtree(csv_dir)

    csv_dir.mkdir(parents=True, exist_ok=True)


def main():

    print("Limpando pasta CSV...")
    clear_csv_folder(CSV_DIR)

    driver = Driver(
        driver_path=str(WEBDRIVER_PATH)
    )

    try:

        print("Iniciando navegador...")
        driver.start()

        print("Coletando links da OLX...")

        collector = LinkCollector(
            driver=driver,
            output_csv=LINKS_CSV
        )

        links_df = collector.collect()

        print("Links coletados:", len(links_df))
        print("Arquivo salvo em:", LINKS_CSV)

    except Exception as e:
        print("Erro fatal:", e)

    finally:
        driver.quit()


if __name__ == "__main__":
    main()