import time
import re
from datetime import datetime


class PropertyDetails:
    def __init__(self, driver):
        self.driver = driver

    def extract(self, url):
        self.driver.enter_page(url)
        time.sleep(4)

        body = self.driver.get_element_by_xpath("//body")
        text = body.text if body else ""

        bairro = self._bairro(text)
        cidade = self._cidade(text)

        record = {
            "listing_id": self._listing_id(url),
            "url": url,
            "title": self._title(text),
            "category": self._category(text),
            "price": self._price(text),
            "area_m2": self._area(text),
            "bathrooms": self._bathrooms(text),
            "garage_spots": self._garage(text),
            "condo_fee": self._condo(text),
            "iptu": self._iptu(text),
            "bairro": bairro,
            "cidade": cidade,
            "location_line": self._location_line(text, bairro, cidade),
            "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        return record

    # ---------------------------
    # helpers básicos
    # ---------------------------

    def _lines(self, text):
        return [line.strip() for line in text.split("\n") if line.strip()]

    def _to_int_money(self, value):
        if value is None:
            return None
        digits = re.sub(r"[^\d]", "", value)
        return int(digits) if digits else None

    def _listing_id(self, url):
        match = re.search(r"-(\d+)$", url)
        return match.group(1) if match else None

    # ---------------------------
    # campos principais
    # ---------------------------

    def _price(self, text):
        lines = self._lines(text)

        # melhor alvo: linha logo após "Detalhes" ou linha com "Aluguel"
        for i, line in enumerate(lines):
            lower = line.lower()

            if lower == "detalhes":
                for j in range(i + 1, min(i + 12, len(lines))):
                    candidate = lines[j]
                    if "R$" in candidate and "cond" not in candidate.lower() and "iptu" not in candidate.lower():
                        m = re.search(r"R\$\s*([\d\.\,]+)", candidate, re.I)
                        if m:
                            return self._to_int_money(m.group(1))

            if lower == "aluguel" and i + 1 < len(lines):
                m = re.search(r"R\$\s*([\d\.\,]+)", lines[i + 1], re.I)
                if m:
                    return self._to_int_money(m.group(1))

        # fallback geral
        for line in lines:
            if "R$" in line and "cond" not in line.lower() and "iptu" not in line.lower():
                m = re.search(r"R\$\s*([\d\.\,]+)", line, re.I)
                if m:
                    return self._to_int_money(m.group(1))

        return None

    def _area(self, text):
        lines = self._lines(text)

        for i, line in enumerate(lines):
            if line.lower() == "tamanho" and i + 1 < len(lines):
                m = re.search(r"(\d+)\s*m²", lines[i + 1], re.I)
                if m:
                    return int(m.group(1))

            if "tamanho do imóvel" in line.lower() and i + 1 < len(lines):
                m = re.search(r"(\d+)\s*m²", lines[i + 1], re.I)
                if m:
                    return int(m.group(1))

        m = re.search(r"(\d+)\s*m²", text, re.I)
        return int(m.group(1)) if m else None

    def _bathrooms(self, text):
        lines = self._lines(text)

        for i, line in enumerate(lines):
            if "quantidade de banheiros" in line.lower() and i + 1 < len(lines):
                m = re.search(r"(\d+)", lines[i + 1])
                if m:
                    return int(m.group(1))

        m = re.search(r"(\d+)\s*banheiros?", text, re.I)
        return int(m.group(1)) if m else None

    def _garage(self, text):
        lines = self._lines(text)

        for i, line in enumerate(lines):
            if "quantidade de vagas" in line.lower() and i + 1 < len(lines):
                m = re.search(r"(\d+)", lines[i + 1])
                if m:
                    return int(m.group(1))

        m = re.search(r"(\d+)\s*vagas?", text, re.I)
        return int(m.group(1)) if m else None

    def _condo(self, text):
        lines = self._lines(text)

        # caso mais comum: "Cond. R$ 745 • IPTU R$ 358"
        for line in lines:
            m = re.search(r"cond(?:\.|om[ií]nio)?\s*R\$\s*([\d\.\,]+)", line, re.I)
            if m:
                return self._to_int_money(m.group(1))

        # bloco detalhes: "Condomínio" na linha e valor na próxima
        for i, line in enumerate(lines):
            if line.lower() in {"condomínio", "condominio"} and i + 1 < len(lines):
                m = re.search(r"R\$\s*([\d\.\,]+)", lines[i + 1], re.I)
                if m:
                    return self._to_int_money(m.group(1))

        # linha única mais solta
        m = re.search(r"cond(?:\.|om[ií]nio)?[^\n]{0,40}?R\$\s*([\d\.\,]+)", text, re.I)
        if m:
            return self._to_int_money(m.group(1))

        return None

    def _iptu(self, text):
        lines = self._lines(text)

        # caso mais comum: "Cond. R$ 745 • IPTU R$ 358"
        for line in lines:
            m = re.search(r"iptu\s*R\$\s*([\d\.\,]+)", line, re.I)
            if m:
                return self._to_int_money(m.group(1))

        # bloco detalhes: "IPTU" na linha e valor na próxima
        for i, line in enumerate(lines):
            if line.lower() == "iptu" and i + 1 < len(lines):
                m = re.search(r"R\$\s*([\d\.\,]+)", lines[i + 1], re.I)
                if m:
                    return self._to_int_money(m.group(1))

        # fallback geral
        m = re.search(r"iptu[^\n]{0,40}?R\$\s*([\d\.\,]+)", text, re.I)
        if m:
            return self._to_int_money(m.group(1))

        return None

    # ---------------------------
    # localização
    # ---------------------------

    def _bairro(self, text):
        lines = self._lines(text)

        for i, line in enumerate(lines):
            if line.lower() == "localização":
                if i + 1 < len(lines):
                    candidate = lines[i + 1]
                    blocked = {"Exibir no mapa", "Detalhes", "Descrição", "publicidade"}
                    if candidate not in blocked and "R$" not in candidate:
                        return candidate

        # fallback: linha anterior à cidade/UF
        for i, line in enumerate(lines):
            if re.search(r"\bRJ\b", line) or "Rio de Janeiro" in line:
                if i - 1 >= 0:
                    prev = lines[i - 1]
                    if prev.lower() not in {"localização", "exibir no mapa"}:
                        return prev

        return None

    def _cidade(self, text):
        lines = self._lines(text)

        for i, line in enumerate(lines):
            if line.lower() == "localização":
                if i + 2 < len(lines):
                    return lines[i + 2]

        for line in lines:
            if re.search(r"\bRJ\b", line) or "Rio de Janeiro" in line:
                return line

        return None

    def _location_line(self, text, bairro, cidade):
        if bairro and cidade:
            return f"{bairro} | {cidade}"
        if cidade:
            return cidade
        return None

    # ---------------------------
    # título / categoria
    # ---------------------------

    def _title(self, text):
        lines = self._lines(text)

        blocked = {
            "Ir para o menu principal",
            "Ir para o conteúdo da página",
            "Ir para o rodapé",
            "Página inicial",
            "Buscar",
            "Entrar",
            "Chat",
            "Notificações",
            "Anunciar grátis",
            "Localização",
            "Detalhes",
            "Descrição",
            "publicidade",
        }

        for line in lines:
            if line in blocked:
                continue
            if "R$" in line:
                continue
            if len(line) < 8:
                continue
            if re.fullmatch(r"\d{2}/\d{2} às \d{2}:\d{2}", line):
                continue
            if line.lower().startswith("código do anúncio"):
                continue
            if line.lower() in {"rio de janeiro", "comércio e indústria", "comercio e industria"}:
                continue
            return line

        return None

    def _category(self, text):
        t = text.lower()

        if "galp" in t or "armaz" in t or "depósito" in t or "deposito" in t:
            return "Galpão / Depósito / Armazém"
        if "sala" in t or "conjunto comercial" in t:
            return "Conjunto Comercial / Sala"
        if "loja" in t or "salão" in t or "salao" in t or "ponto comercial" in t:
            return "Loja / Salão / Ponto Comercial"
        if "prédio" in t or "predio" in t:
            return "Prédio Inteiro"
        if "terreno" in t or "lote" in t:
            return "Terrenos / Lotes Comerciais"
        if "garagem" in t:
            return "Garagem"
        if "hotel" in t or "motel" in t or "pousada" in t:
            return "Hotel / Motel / Pousada"
        if "andar corporativo" in t or "laje corporativa" in t:
            return "Andar / Laje Corporativa"
        if "casa comercial" in t:
            return "Casa Comercial"

        return "Comercial"