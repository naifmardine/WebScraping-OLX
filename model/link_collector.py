import re
import time
import html
from pathlib import Path

import pandas as pd


BASE_URL = "https://www.olx.com.br/imoveis/comercio-e-industria/aluguel/estado-rj?o={page}"


class LinkCollector:
    def __init__(self, driver, output_csv: Path) -> None:
        self.driver = driver
        self.output_csv = Path(output_csv)

    def _normalize_url(self, url: str) -> str:
        url = html.unescape(url)
        url = url.replace("\\/", "/")
        url = url.replace("\\u002F", "/")
        url = url.split("?")[0].strip()
        return url

    def _is_listing_url(self, url: str) -> bool:
        if not url:
            return False

        url = url.lower()

        if "olx.com.br" not in url:
            return False

        if "/imoveis/comercio-e-industria/aluguel/estado-rj" in url:
            return False

        blocked_fragments = [
            "/login",
            "/conta",
            "/notificacoes",
            "/anunciar",
            "/item/saved-search",
            "/autos",
            "/servicos",
            "/moda-e-beleza",
            "/para-a-sua-casa",
            "/eletronicos",
            "/agro-e-industria",
            "/moveis",
            "/celulares",
        ]

        if any(fragment in url for fragment in blocked_fragments):
            return False

        # anúncios da OLX geralmente terminam com um ID numérico grande no slug
        if re.search(r"-\d{8,}$", url):
            return True

        return False

    def _extract_listing_id(self, url: str) -> str | None:
        match = re.search(r"-(\d{8,})$", url)
        return match.group(1) if match else None

    def _extract_links_from_dom(self) -> set[str]:
        urls = set()

        anchors = self.driver.get_elements_by_xpath("//a[@href]")

        for anchor in anchors:
            try:
                href = anchor.get_attribute("href")
                if not href:
                    continue

                href = self._normalize_url(href)

                if self._is_listing_url(href):
                    urls.add(href)

            except Exception:
                continue

        return urls

    def _extract_links_from_source(self) -> set[str]:
        urls = set()
        source = self.driver.driver.page_source

        patterns = [
            r'https?://[^"\s<>]+olx\.com\.br/[^"\s<>]+-\d{8,}',
            r'https:\\/\\/[^"\s<>]+olx\.com\.br\\/[^"\s<>]+-\d{8,}',
            r'"url":"(https?:\\\\/\\\\/[^"]+olx\.com\.br\\\\/[^"]+-\d{8,})"',
        ]

        for pattern in patterns:
            for match in re.findall(pattern, source, flags=re.IGNORECASE):
                url = self._normalize_url(match)
                if self._is_listing_url(url):
                    urls.add(url)

        return urls

    def _get_page_links(self) -> set[str]:
        dom_links = self._extract_links_from_dom()
        source_links = self._extract_links_from_source()
        return dom_links.union(source_links)

    def collect(self) -> pd.DataFrame:
        all_links: set[str] = set()
        rows: list[dict] = []

        page = 1
        max_pages = 200
        pages_without_growth = 0
        max_pages_without_growth = 3

        while page <= max_pages:
            url = BASE_URL.format(page=page)
            print(f"Abrindo página {page}: {url}")

            self.driver.enter_page(url)
            time.sleep(6)

            page_links = self._get_page_links()
            before = len(all_links)
            all_links.update(page_links)
            after = len(all_links)

            print(f"Links de anúncio encontrados nesta página: {len(page_links)}")
            print(f"Links únicos acumulados: {after}")

            if after == before:
                pages_without_growth += 1
            else:
                pages_without_growth = 0

            if page_links:
                rows = [
                    {
                        "listing_id": self._extract_listing_id(link),
                        "url": link,
                    }
                    for link in sorted(all_links)
                ]

                df_partial = pd.DataFrame(rows)
                df_partial.to_csv(self.output_csv, index=False, encoding="utf-8-sig")

            if pages_without_growth >= max_pages_without_growth:
                print("Sem crescimento por várias páginas. Encerrando coleta de links.")
                break

            page += 1

        df = pd.DataFrame(
            [
                {
                    "listing_id": self._extract_listing_id(link),
                    "url": link,
                }
                for link in sorted(all_links)
            ]
        )

        df = df.drop_duplicates(subset=["listing_id", "url"]).reset_index(drop=True)
        df.to_csv(self.output_csv, index=False, encoding="utf-8-sig")

        return df