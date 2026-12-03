
from pathlib import Path

from google.genai import types

from src.config import (
    MODEL,
    CUSTOMERS_FILE,
    get_gemini_client
)

from src.utils import (
    read_rfq_source,
    load_csv,
    parse_json_response
)


EXTRACTION_PROMPT = """
You are an industrial RFQ extraction assistant.

Extract requested products from the supplied RFQ.

Return ONLY valid JSON using this structure:

{
  "customer_id": null,
  "lines": [
    {
      "line": 1,
      "as_written": "Original text",
      "description": "Product description",
      "quantity": null,
      "unit": null,
      "ridgeline_part_number": null,
      "competitor_part_number": null,
      "flags": []
    }
  ]
}

RULES:

1. Preserve original line order.
2. Never invent quantities.
3. If the RFQ says "the usual", quantity MUST be null.
4. Missing or ambiguous quantities must be null.
5. Missing or ambiguous units must be null.
6. Preserve original descriptions and part numbers.
7. Never invent product numbers.
8. Never invent prices or inventory.
9. Ignore email signatures and historical quoted messages
   unless they contain a new order.
10. Flag ambiguous or unparseable lines.
11. Identify customers only with reliable evidence.
12. Return all identifiable requested line items.
13. Do not include explanations outside the JSON.

Customer reference data:

{customers}
"""


def get_customer_reference():

    customers = load_csv(CUSTOMERS_FILE)

    if customers.empty:
        return "No customer reference data available."

    return customers.to_csv(index=False)


def extract_rfq(path):

    client = get_gemini_client()

    source = read_rfq_source(path)

    customer_data = get_customer_reference()

    prompt = EXTRACTION_PROMPT.replace(
        "{customers}",
        customer_data
    )

    if source["type"] == "image":

        image_part = types.Part.from_bytes(
            data=source["content"],
            mime_type=source["mime_type"]
        )

        contents = [prompt, image_part]

    else:

        contents = [
            prompt,
            "RFQ SOURCE CONTENT:\n" + source["content"]
        ]

    response = client.models.generate_content(
        model=MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json"
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    result = parse_json_response(response.text)

    if not isinstance(result, dict):
        raise ValueError("Gemini response is not a JSON object")

    return result
