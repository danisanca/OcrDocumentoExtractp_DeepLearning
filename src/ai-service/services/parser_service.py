import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ParserService:
    FIELD_PATTERNS = {
        "cpf": [
            re.compile(r'\b(\d{3})[.\s]?(\d{3})[.\s]?(\d{3})[-\s]?(\d{2})\b'),
        ],
        "cnpj": [
            re.compile(r'\b(\d{2})[.\s]?(\d{3})[.\s]?(\d{3})[/\s]?(\d{4})[-\s]?(\d{2})\b'),
        ],
        "rg": [
            re.compile(r'\b(\d{1,2})[.\s]?(\d{3})[.\s]?(\d{3})[-\s]?([\dX|x])\b', re.IGNORECASE),
            re.compile(r'\b(\d{9,10})\b'),
        ],
        "data_nascimento": [
            re.compile(r'\b(\d{2})[/\-.](\d{2})[/\-.](\d{4})\b'),
        ],
        "data_emissao": [
            re.compile(r'\b(\d{2})[/\-.](\d{2})[/\-.](\d{4})\b'),
        ],
        "validade": [
            re.compile(r'\b(\d{2})[/\-.](\d{2})[/\-.](\d{4})\b'),
        ],
        "registro_cnh": [
            re.compile(r'\b(\d{11})\b'),
        ],
        "categoria": [
            re.compile(r'\b([A-E]|AB|AC|AD|AE)\b', re.IGNORECASE),
        ],
        "valor": [
            re.compile(r'R?\$?\s*(\d{1,3}(?:[.]\d{3})*(?:[,]\d{2})?)'),
            re.compile(r'(\d+[,\.]\d{2})'),
        ],
        "cep": [
            re.compile(r'\b(\d{5})[-\s]?(\d{3})\b'),
        ],
    }

    FIELD_KEYWORDS = {
        "nome": ["nome", "nome completo", "razao social", "home"],
        "cpf": ["cpf", "cadastro de pessoa fisica", "c.p.f"],
        "rg": ["rg", "registro geral", "identidade", "orgao emissor", "ssp"],
        "cnpj": ["cnpj", "c.n.p.j"],
        "data_nascimento": ["nascimento", "data de nascimento", "nascido em"],
        "data_emissao": ["emissao", "data de emissao", "expedicao"],
        "validade": ["validade", "vencimento", "valida ate"],
        "registro_cnh": ["registro", "numero de registro", "n. registro", "cnh", "humero registro", "chh"],
        "categoria": ["cat", "categoria", "cat."],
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
        lines = [r.get("text", "").strip() for r in regions if r.get("text", "").strip()]

        current_field = None

        for text in lines:
            detected_type = self._detect_field_type(text)
            
            if detected_type:
                current_field = detected_type
                
                cleaned = text
                for kw in self.FIELD_KEYWORDS.get(detected_type, []):
                    pattern = re.compile(r'^' + re.escape(kw) + r'\s*:?\s*', re.IGNORECASE)
                    if pattern.search(cleaned):
                        cleaned = pattern.sub('', cleaned)
                        break
                
                if cleaned:
                    self._assign_field_value(fields, detected_type, cleaned)
                continue
            
            if current_field:
                if current_field in ["nome", "nome_mae", "nome_pai"]:
                    if not any(c.isdigit() for c in text):
                        existing = fields.get(current_field, "")
                        fields[current_field] = f"{existing} {text}".strip()
                    else:
                        current_field = None
                else:
                    if current_field not in fields:
                        self._assign_field_value(fields, current_field, text)
                    current_field = None
            
            if self.FIELD_PATTERNS["cpf"][0].search(text) and "cpf" not in fields:
                fields["cpf"] = self._extract_cpf(text)
            elif self.FIELD_PATTERNS["cnpj"][0].search(text) and "cnpj" not in fields:
                fields["cnpj"] = self._extract_cnpj(text)
            elif self.FIELD_PATTERNS["rg"][0].search(text) and "rg" not in fields:
                fields["rg"] = self._extract_rg(text)
            elif self.FIELD_PATTERNS["data_nascimento"][0].search(text):
                if "data_nascimento" not in fields:
                    fields["data_nascimento"] = self._extract_date(text)
            elif self.FIELD_PATTERNS["valor"][0].search(text):
                if "valor" not in fields:
                    fields["valor"] = self._extract_value(text)

        for k in ["nome", "nome_mae", "nome_pai"]:
            if k in fields and isinstance(fields[k], str):
                fields[k] = fields[k].upper()

        return {k: v for k, v in fields.items() if v}

    def _assign_field_value(self, fields: dict, field_type: str, text: str):
        if field_type == "cpf":
            val = self._extract_cpf(text)
            if val: fields["cpf"] = val
        elif field_type == "cnpj":
            val = self._extract_cnpj(text)
            if val: fields["cnpj"] = val
        elif field_type == "rg":
            val = self._extract_rg(text)
            if val: fields["rg"] = val
        elif field_type in ["data_nascimento", "data_emissao", "validade"]:
            val = self._extract_date(text)
            if val: fields[field_type] = val
        elif field_type == "categoria":
            val = self._extract_categoria(text)
            if val: fields["categoria"] = val
        elif field_type == "registro_cnh":
            val = self._extract_registro(text)
            if val: fields["registro_cnh"] = val
        elif field_type == "valor":
            val = self._extract_value(text)
            if val: fields["valor"] = val
        elif field_type == "cep":
            val = self._extract_cep(text)
            if val: fields["cep"] = val
        else:
            fields[field_type] = text

    def _detect_field_type(self, text: str) -> str | None:
        text_lower = text.lower()
        for field_type, keywords in self.FIELD_KEYWORDS.items():
            for kw in keywords:
                if kw in text_lower:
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
                    return f"{groups[0]}.{groups[1]}.{groups[2]}-{groups[3].upper()}"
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

    def _extract_categoria(self, text: str) -> str | None:
        m = self.FIELD_PATTERNS["categoria"][0].search(text)
        if m: return m.group(1).upper()
        text_clean = re.sub(r'[^A-Za-z]', '', text).upper()
        if text_clean in ["A", "B", "C", "D", "E", "AB", "AC", "AD", "AE"]:
            return text_clean
        return None

    def _extract_registro(self, text: str) -> str | None:
        m = self.FIELD_PATTERNS["registro_cnh"][0].search(text)
        if m: return m.group(1)
        text_clean = re.sub(r'\D', '', text)
        if len(text_clean) >= 9:
            return text_clean
        return None

    def _clean_name(self, text: str) -> str:
        # Remove rotulos como "Nome:" ou "Nome Completo:"
        cleaned = re.sub(r'^(nome\s*(completo)?\s*:?\s*)', '', text, flags=re.IGNORECASE)
        return cleaned.strip().upper()
