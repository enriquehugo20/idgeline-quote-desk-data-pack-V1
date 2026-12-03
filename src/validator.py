
from src.utils import clean_value


def normalize_quantity(value):
    if value is None:
        return None

    if isinstance(value, bool):
        return None

    if isinstance(value, (int, float)):
        return value if value > 0 else None

    text = str(value).strip().lower()

    if not text or text in {
        "null", "none", "unknown", "n/a",
        "the usual", "usual"
    }:
        return None

    try:
        number = float(text.replace(",", ""))

        if number <= 0:
            return None

        return int(number) if number.is_integer() else number

    except ValueError:
        return None


def validate_extraction(data):

    customer_id = clean_value(
        data.get("customer_id")
    )

    raw_lines = data.get("lines", [])

    if not isinstance(raw_lines, list):
        raw_lines = []

    validated_lines = []

    for index, raw in enumerate(raw_lines, start=1):

        if not isinstance(raw, dict):
            continue

        as_written = clean_value(
            raw.get("as_written")
        )

        description = clean_value(
            raw.get("description")
        )

        quantity = normalize_quantity(
            raw.get("quantity")
        )

        unit = clean_value(
            raw.get("unit")
        )

        ridgeline_pn = clean_value(
            raw.get("ridgeline_part_number")
        )

        competitor_pn = clean_value(
            raw.get("competitor_part_number")
        )

        flags = raw.get("flags", [])

        if not isinstance(flags, list):
            flags = []

        flags = list(dict.fromkeys(
            str(flag) for flag in flags
        ))

        if not as_written:
            flags.append("missing_original_text")

        if quantity is None:
            flags.append("quantity_unknown")

        if unit is None:
            flags.append("unit_unknown")

        validated_lines.append({
            "line": index,
            "as_written": as_written,
            "description": description,
            "quantity": quantity,
            "unit": unit.upper() if unit else None,
            "ridgeline_part_number": ridgeline_pn,
            "competitor_part_number": competitor_pn,
            "match_method": None,
            "confidence": 0.0,
            "needs_review": True,
            "flags": list(dict.fromkeys(flags))
        })

    return {
        "customer_id": customer_id,
        "lines": validated_lines
    }
