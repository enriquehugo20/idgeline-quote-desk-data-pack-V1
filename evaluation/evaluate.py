
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from src.config import CONFIDENCE_THRESHOLD
from src.utils import save_json
import json


ANSWER_DIR = ROOT_DIR / "answer_key"
OUTPUT_DIR = ROOT_DIR / "outputs"
RESULTS_FILE = ROOT_DIR / "evaluation" / "results.json"


def load_json(path):

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize(value):

    if value is None:
        return None

    if isinstance(value, str):
        return value.strip().upper()

    return value


def expected_part(line):

    return (
        line.get("expected_part_number")
        or line.get("ridgeline_part_number")
    )


def evaluate():

    extraction_correct = 0
    extraction_total = 0

    true_positives = 0
    predicted_matches = 0
    expected_matches = 0

    evaluated_lines = 0

    for answer_file in sorted(ANSWER_DIR.glob("*.json")):

        output_file = OUTPUT_DIR / answer_file.name

        if not output_file.exists():
            print(f"Missing output: {output_file.name}")
            continue

        expected = load_json(answer_file)
        actual = load_json(output_file)

        expected_lines = expected.get("lines", [])
        actual_lines = actual.get("lines", [])

        actual_by_line = {
            line.get("line", index): line
            for index, line in enumerate(actual_lines, start=1)
        }

        for index, expected_line in enumerate(
            expected_lines, start=1
        ):

            line_number = expected_line.get("line", index)

            actual_line = actual_by_line.get(line_number)

            if actual_line is None:
                continue

            evaluated_lines += 1

            # Extraction metrics
            extraction_fields = [
                "as_written",
                "quantity",
                "unit",
                "description"
            ]

            for field in extraction_fields:

                if field not in expected_line:
                    continue

                extraction_total += 1

                if normalize(expected_line.get(field)) == normalize(
                    actual_line.get(field)
                ):
                    extraction_correct += 1

            # Matching metrics
            expected_pn = expected_part(expected_line)

            actual_pn = actual_line.get(
                "ridgeline_part_number"
            )

            if expected_pn:
                expected_matches += 1

            if actual_pn:
                predicted_matches += 1

                if normalize(actual_pn) == normalize(expected_pn):
                    true_positives += 1

    extraction_accuracy = (
        extraction_correct / extraction_total
        if extraction_total else 0.0
    )

    match_precision = (
        true_positives / predicted_matches
        if predicted_matches else 0.0
    )

    match_recall = (
        true_positives / expected_matches
        if expected_matches else 0.0
    )

    results = {
        "threshold": CONFIDENCE_THRESHOLD,
        "extraction_accuracy": round(extraction_accuracy, 4),
        "match_precision": round(match_precision, 4),
        "match_recall": round(match_recall, 4),
        "additional_metrics": {
            "extraction_correct_fields": extraction_correct,
            "extraction_total_fields": extraction_total,
            "true_positives": true_positives,
            "predicted_matches": predicted_matches,
            "expected_matches": expected_matches,
            "evaluated_lines": evaluated_lines
        }
    }

    save_json(results, RESULTS_FILE)

    print("\n===== EVALUATION RESULTS =====")
    print(json.dumps(results, indent=2))
    print(f"\nSaved: {RESULTS_FILE}")


if __name__ == "__main__":
    evaluate()
