
from pathlib import Path

from src.config import (
    RFQ_DIR,
    OUTPUT_DIR,
    CONFIDENCE_THRESHOLD
)

from src.extractor import extract_rfq
from src.validator import validate_extraction
from src.matcher import match_line
from src.utils import save_json


def create_stub(rfq_id, reason):

    return {
        "rfq_id": rfq_id,
        "customer_id": None,
        "lines": [
            {
                "line": 1,
                "as_written": "entire RFQ",
                "quantity": None,
                "unit": None,
                "ridgeline_part_number": None,
                "match_method": None,
                "confidence": 0.0,
                "needs_review": True,
                "flags": ["stub"],
                "note": reason
            }
        ]
    }


def process_rfq(path):

    rfq_id = Path(path).stem

    print(f"\nProcessing: {rfq_id}")

    try:

        # Stage 1: Extraction
        extracted = extract_rfq(path)

        # Stage 2: Validation
        validated = validate_extraction(extracted)

        final_lines = []

        # Stage 3: Matching
        for line in validated["lines"]:

            match = match_line(line)

            line["ridgeline_part_number"] = (
                match["ridgeline_part_number"]
            )

            line["match_method"] = match["match_method"]
            line["confidence"] = match["confidence"]

            needs_review = (
                line["quantity"] is None
                or line["unit"] is None
                or match["ridgeline_part_number"] is None
                or match["confidence"] < CONFIDENCE_THRESHOLD
                or len(line["flags"]) > 0
            )

            line["needs_review"] = needs_review

            final_lines.append(line)

        if not final_lines:

            return create_stub(
                rfq_id,
                "No identifiable line items extracted."
            )

        result = {
            "rfq_id": rfq_id,
            "customer_id": validated["customer_id"],
            "lines": final_lines
        }

        return result

    except Exception as error:

        print(f"ERROR processing {rfq_id}: {error}")

        return create_stub(
            rfq_id,
            f"Processing failed: {type(error).__name__}: {error}"
        )


def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    supported_extensions = {
        ".txt",
        ".pdf",
        ".xlsx",
        ".png",
        ".jpg",
        ".jpeg"
    }

    rfq_files = sorted(
        path for path in RFQ_DIR.iterdir()
        if path.is_file()
        and path.suffix.lower() in supported_extensions
    )

    print("=" * 50)
    print("RIDGELINE QUOTE DESK")
    print("=" * 50)

    for path in rfq_files:

        result = process_rfq(path)

        output_path = OUTPUT_DIR / f"{path.stem}.json"

        save_json(result, output_path)

        print(f"Saved: {output_path.name}")

        reviewed = sum(
            line["needs_review"]
            for line in result["lines"]
        )

        print(
            f"Lines: {len(result['lines'])} | "
            f"Needs review: {reviewed}"
        )

    print("\nPipeline completed.")
    print(f"Total RFQs processed: {len(rfq_files)}")


if __name__ == "__main__":
    main()
