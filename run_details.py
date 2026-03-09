from pathlib import Path
import pandas as pd
import random
import time
import sys
import uuid

from model.driver import Driver
from model.property_details import PropertyDetails


ROOT = Path(__file__).resolve().parent

LINKS_FILE = ROOT / "csv" / "olx_links.csv"

PROCESS_ID = uuid.uuid4().hex[:6]

OUTPUT_FILE = ROOT / "csv" / f"olx_details_{PROCESS_ID}.csv"

DRIVER_PATH = ROOT / "WebDriver" / "msedgedriver.exe"

MIN_SLEEP = 1
MAX_SLEEP = 2


def load_links():

    if not LINKS_FILE.exists():
        print("Arquivo de links não encontrado")
        sys.exit()

    df = pd.read_csv(LINKS_FILE)

    links = (
        df["url"]
        .dropna()
        .astype(str)
        .str.strip()
        .drop_duplicates()
        .tolist()
    )

    return links


def save_record(record):

    df_new = pd.DataFrame([record])

    if OUTPUT_FILE.exists():

        df_old = pd.read_csv(OUTPUT_FILE)

        df = pd.concat([df_old, df_new], ignore_index=True)

    else:

        df = df_new

    df = df.drop_duplicates(subset=["url"])

    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")


def main():

    links = load_links()

    random.shuffle(links)

    print("Total links:", len(links))
    print("Process ID:", PROCESS_ID)
    print("Output:", OUTPUT_FILE.name)

    for i, url in enumerate(links):

        print(f"\n[{i+1}/{len(links)}] {url}")

        driver = Driver(driver_path=str(DRIVER_PATH))

        try:

            driver.start()

            scraper = PropertyDetails(driver)

            record = scraper.extract(url)

            save_record(record)

            print(
                "OK | preço:",
                record.get("price"),
                "| área:",
                record.get("area_m2"),
                "| bairro:",
                record.get("bairro")
            )

        except Exception as e:

            print("Erro:", e)

        finally:

            try:
                driver.quit()
            except:
                pass

        sleep_time = random.uniform(MIN_SLEEP, MAX_SLEEP)

        print("Dormindo", round(sleep_time, 2), "segundos")

        time.sleep(sleep_time)


if __name__ == "__main__":
    main()