
import json
import math
from pathlib import Path

import pandas as pd
from pypdf import PdfReader
from openpyxl import load_workbook


def read_txt(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def read_pdf(path):
    reader = PdfReader(str(path))
    pages = []

    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(f"PAGE {index}:\n{text}")

    return "\n\n".join(pages)


def read_excel(path):
    workbook = load_workbook(
        filename=path,
        read_only=True,
        data_only=True
    )

    content = []

    for sheet in workbook.worksheets:
        content.append(f"SHEET: {sheet.title}")

        for row in sheet.iter_rows(values_only=True):
            values = [
                str(value).strip()
                if value is not None else ""
                for value in row
            ]

            if any(values):
                content.append(" | ".join(values))

    workbook.close()

    return "\n".join(content)


def read_rfq_source(path):
    path = Path(path)
    extension = path.suffix.lower()

    if extension == ".txt":
        return {
            "type": "text",
            "content": read_txt(path)
        }

    if extension == ".pdf":
        return {
            "type": "text",
            "content": read_pdf(path)
        }

    if extension == ".xlsx":
        return {
            "type": "text",
            "content": read_excel(path)
        }

    if extension in [".png", ".jpg", ".jpeg"]:
        return {
            "type": "image",
            "content": path.read_bytes(),
            "mime_type": {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg"
            }[extension]
        }

    raise ValueError(f"Unsupported RFQ format: {extension}")


def load_csv(path):
    path = Path(path)

    if not path.exists():
        return pd.DataFrame()

    return pd.read_csv(path, dtype=str).fillna("")


def clean_value(value):
    if value is None:
        return None

    if isinstance(value, float) and math.isnan(value):
        return None

    value = str(value).strip()

    return value if value else None


def parse_json_response(response_text):
    text = response_text.strip()

    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        text = text.rsplit("```", 1)[0]

    return json.loads(text)


def save_json(data, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False
        )


def normalize_text(value):
    import re
    import unicodedata

    if not value:
        return ""

    value = unicodedata.normalize("NFKD", str(value))
    value = value.encode("ascii", "ignore").decode("ascii")
    value = value.lower()

    return re.sub(r"[^a-z0-9]+", " ", value).strip()
