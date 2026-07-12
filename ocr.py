import io
import re

import pytesseract
from PIL import Image
from dateutil import parser as dateparser

DATE_PATTERNS = [
    r"\b(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})\b",
    r"\b(\d{4}[\/\-\.]\d{1,2}[\/\-\.]\d{1,2})\b",
]

PRICE_RE = re.compile(r"\$?\s?(\d{1,3}(?:[.,]\d{3})*[.,]\d{2})\s*$")

IGNORE_KEYWORDS = [
    "total", "subtotal", "iva", "cambio", "efectivo", "tarjeta", "propina",
    "gracias", "ticket", "fecha", "hora", "caja", "atendido", "folio", "rfc",
]


def extraer_texto(imagen: Image.Image, lang: str = "spa") -> str:
    buffer = io.BytesIO()
    imagen.convert("RGB").save(buffer, format="PNG")
    buffer.seek(0)
    imagen_normalizada = Image.open(buffer)
    return pytesseract.image_to_string(imagen_normalizada, lang=lang)


def detectar_fecha(texto: str):
    for patron in DATE_PATTERNS:
        match = re.search(patron, texto)
        if match:
            try:
                return dateparser.parse(match.group(1), dayfirst=True).date()
            except (ValueError, OverflowError):
                continue
    return None


def _limpiar_precio(valor: str) -> float:
    valor = valor.strip()
    if "," in valor and "." in valor:
        if valor.rfind(",") > valor.rfind("."):
            valor = valor.replace(".", "").replace(",", ".")
        else:
            valor = valor.replace(",", "")
    else:
        valor = valor.replace(",", ".")
    return float(valor)


def detectar_items(texto: str):
    items = []
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea or len(linea) < 3:
            continue
        if any(kw in linea.lower() for kw in IGNORE_KEYWORDS):
            continue
        match = PRICE_RE.search(linea)
        if not match:
            continue
        try:
            precio = _limpiar_precio(match.group(1))
        except ValueError:
            continue
        descripcion = linea[: match.start()].strip(" .-:*")
        if not descripcion:
            continue
        items.append({"descripcion": descripcion, "monto": precio})
    return items
