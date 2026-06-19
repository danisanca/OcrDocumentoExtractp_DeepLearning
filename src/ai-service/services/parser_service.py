import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ParserService:
    FIELD_PATTERNS = {
        "cpf": [
            re.compile(r'(\d{3})[.\s]?(\d{3})[.\s]?(\d{3})[-\s]?(\d{2})'),
        ],
        "cnpj": [
            re.compile(r'(\d{2})[.\s]?(\d{3})[.\s]?(\d{3})[/\s]?(\d{4})[-\s]?(\d{2})'),
        ],
        "rg": [
            re.compile(r'(\d{1,2})[.\s]?(\d{3})[.\s]?(\d{3})[-\s]?(\d{1})'),
            re.compile(r'(\d{9,10})'),
        ],
        "data_nascimento": [
            re.compile(r'(\d{2})[/\-.](\d{2})[/\-.](\d{4})'),
        ],
        "data_emissao": [
            re.compile(r'(\d{2})[/\-.](\d{2})[/\-.](\d{4})'),
        ],
        "valor": [
            re.compile(r'R?\$?\s*(\d{1,3}(?:[.]\d{3})*(?:[,]\d{2})?)'),
            re.compile(r'(\d+[,\.]\d{2})'),
        ],
        "cep": [
            re.compile(r'(\d{5})[-\s]?(\d{3})'),
        ],
    }

    FIELD_KEYWORDS = {
        "nome": ["nome", "nome completo", "razao social"],
        "cpf": ["cpf", "cadastro de pessoa fisica", "c.p.f"],
        "rg": ["rg", "registro geral", "identidade", "orgao emissor"],
        "cnpj": ["cnpj", "c.n.p.j"],
        "data_nascimento": ["nascimento", "data de nascimento", "nascido em"],
        "data_emissao": ["emissao", "data de emissao", "expedicao"],
        "nome_mae": ["filho de", "nome da mae", "mae"],
        "nome_pai": ["nome do pai", "pai"],
        "nacionalidade": ["nacionalidade"],
        "naturalidade": ["naturalidade", "natural de"],
        "valor": ["valor", "total", "valor total", "subtotal", "preco"],
        "cep": ["cep"],
        "endereco": ["endereco", "rua", "av.", "avenida", "logradouro"],
        "numero": ["numero", "nº", "n°"],
        "bairro": ["bairro"],
        "cidade": ["cidade", "municipio"],
        "uf": ["uf", "estado"],
    }

    def parse(self, regions: List[Dict[str, Any]]) -> Dict[str, Any]:
        fields = {}
        raw_lines = [r["text"] for r in regions if r.get("text")]

        for i, region in enumerate(regions):
            text = region.get("text", "").strip()
            if not text:
                continue

            # Detectar por palavras-chave vizinhas
            prev_text = regions[i-1]["text"] if i > 0 else ""
            field_type = self._detect_field_type(text, prev_text)

            if field_type == "cpf":
                fields["cpf"] = self._extract_cpf(text)
            elif field_type == "cnpj":
                fields["cnpj"] = self._extract_cnpj(text)
            elif field_type == "rg":
                fields["rg"] = self._extract_rg(text)
            elif field_type == "data_nascimento":
                fields["data_nascimento"] = self._extract_date(text)
            elif field_type == "data_emissao":
                fields["data_emissao"] = self._extract_date(text)
            elif field_type == "valor":
                fields["valor"] = self._extract_value(text)
            elif field_type == "cep":
                fields["cep"] = self._extract_cep(text)
            elif field_type == "nome":
                fields["nome"] = self._clean_name(text)
            elif field_type == "nome_mae":
                fields["nome_mae"] = self._clean_name(text)
            elif field_type in ["nacionalidade", "naturalidade", "nome_pai", "endereco", "bairro", "cidade", "uf"]:
                fields[field_type] = text
            elif field_type is None:
                # Fallback: tentar regex genericos
                if self.FIELD_PATTERNS["cpf"][0].search(text):
                    fields.setdefault("cpf", self._extract_cpf(text))
                elif self.FIELD_PATTERNS["cnpj"][0].search(text):
                    fields.setdefault("cnpj", self._extract_cnpj(text))
                elif self.FIELD_PATTERNS["data_nascimento"][0].search(text):
                    fields.setdefault("data_nascimento", self._extract_date(text))
                elif self.FIELD_PATTERNS["valor"][0].search(text):
                    fields.setdefault("valor", self._extract_value(text))
                elif len(text.split()) >= 2 and not fields.get("nome"):
                    # Possivel nome
                    if not any(c.isdigit() for c in text):
                        fields.setdefault("nome", self._clean_name(text))

        # Remover entradas vazias
        return {k: v for k, v in fields.items() if v}

    def _detect_field_type(self, text: str, prev_text: str) -> str | None:
        text_lower = text.lower()
        prev_lower = prev_text.lower()

        for field_type, keywords in self.FIELD_KEYWORDS.items():
            for kw in keywords:
                if kw in text_lower or kw in prev_lower:
                    return field_type
        return None

    def _extract_cpf(self, text: str) -> str | None:
        m = self.FIELD_PATTERNS["cpf"][0].search(text)
        if m:
            return f"{m.group(1)}.{m.group(2)}.{m.group(3)}-{m.group(4)}"
        return None

    def _extract_cnpj(self, text: str) -> str | None:
        m = self.FIELD_PATTERNS["cnpj"][0].search(text)
        if m:
            return f"{m.group(1)}.{m.group(2)}.{m.group(3)}/{m.group(4)}-{m.group(5)}"
        return None

    def _extract_rg(self, text: str) -> str | None:
        for p in self.FIELD_PATTERNS["rg"]:
            m = p.search(text)
            if m:
                groups = m.groups()
                if len(groups) == 4:
                    return f"{groups[0]}.{groups[1]}.{groups[2]}-{groups[3]}"
                return groups[0]
        return None

    def _extract_date(self, text: str) -> str | None:
        m = self.FIELD_PATTERNS["data_nascimento"][0].search(text)
        if m:
            return f"{m.group(1)}/{m.group(2)}/{m.group(3)}"
        return None

    def _extract_value(self, text: str) -> float | None:
        m = self.FIELD_PATTERNS["valor"][0].search(text)
        if m:
            val_str = m.group(1).replace(".", "").replace(",", ".")
            return float(val_str)
        return None

    def _extract_cep(self, text: str) -> str | None:
        m = self.FIELD_PATTERNS["cep"][0].search(text)
        if m:
            return f"{m.group(1)}-{m.group(2)}"
        return None

    def _clean_name(self, text: str) -> str:
        # Remove rotulos como "Nome:" ou "Nome Completo:"
        cleaned = re.sub(r'^(nome\s*(completo)?\s*:?\s*)', '', text, flags=re.IGNORECASE)
        return cleaned.strip().upper()
