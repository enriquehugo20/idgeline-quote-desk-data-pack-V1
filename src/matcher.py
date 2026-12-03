
from difflib import SequenceMatcher

from src.config import (
    PRODUCTS_FILE,
    CROSS_REFERENCE_FILE,
    CONFIDENCE_THRESHOLD
)

from src.utils import (
    load_csv,
    normalize_text
)


def find_column(df, aliases):

    columns = {
        str(column).lower().replace(" ", "_"): column
        for column in df.columns
    }

    for alias in aliases:
        if alias in columns:
            return columns[alias]

    return None


def get_catalogs():

    products = load_csv(PRODUCTS_FILE)
    cross_ref = load_csv(CROSS_REFERENCE_FILE)

    product_pn_col = find_column(
        products,
        [
            "ridgeline_part_number",
            "part_number",
            "sku",
            "item_number",
            "product_number"
        ]
    )

    product_desc_col = find_column(
        products,
        [
            "description",
            "product_description",
            "product_name",
            "name"
        ]
    )

    cross_competitor_col = find_column(
        cross_ref,
        [
            "competitor_part_number",
            "competitor_pn",
            "competitor_part",
            "competitor_number",
            "manufacturer_part_number"
        ]
    )

    cross_ridgeline_col = find_column(
        cross_ref,
        [
            "ridgeline_part_number",
            "ridgeline_pn",
            "ridgeline_part",
            "our_part_number"
        ]
    )

    return (
        products,
        cross_ref,
        product_pn_col,
        product_desc_col,
        cross_competitor_col,
        cross_ridgeline_col
    )


def match_line(line):

    (
        products,
        cross_ref,
        product_pn_col,
        product_desc_col,
        cross_competitor_col,
        cross_ridgeline_col
    ) = get_catalogs()

    competitor_pn = line.get("competitor_part_number")
    ridgeline_pn = line.get("ridgeline_part_number")

    # 1. Competitor cross-reference matching

    if competitor_pn and cross_competitor_col and cross_ridgeline_col:

        matches = cross_ref[
            cross_ref[cross_competitor_col].str.strip().str.lower()
            == str(competitor_pn).strip().lower()
        ]

        if not matches.empty:

            matched_pn = matches.iloc[0][cross_ridgeline_col]

            if matched_pn:

                return {
                    "ridgeline_part_number": matched_pn,
                    "match_method": "cross_reference",
                    "confidence": 0.99
                }

    # 2. Exact Ridgeline part number

    if ridgeline_pn and product_pn_col:

        matches = products[
            products[product_pn_col].str.strip().str.lower()
            == str(ridgeline_pn).strip().lower()
        ]

        if not matches.empty:

            return {
                "ridgeline_part_number": matches.iloc[0][product_pn_col],
                "match_method": "ridgeline_part_number",
                "confidence": 1.0
            }

    # 3. Description matching

    description = normalize_text(
        line.get("description") or line.get("as_written")
    )

    if description and product_desc_col and product_pn_col:

        best_score = 0.0
        best_product = None

        for _, product in products.iterrows():

            candidate = normalize_text(
                product[product_desc_col]
            )

            if not candidate:
                continue

            score = SequenceMatcher(
                None,
                description,
                candidate
            ).ratio()

            if score > best_score:
                best_score = score
                best_product = product

        if best_product is not None and best_score >= CONFIDENCE_THRESHOLD:

            return {
                "ridgeline_part_number": best_product[product_pn_col],
                "match_method": "description",
                "confidence": round(best_score, 4)
            }

    # No reliable match

    return {
        "ridgeline_part_number": None,
        "match_method": None,
        "confidence": 0.0
    }
