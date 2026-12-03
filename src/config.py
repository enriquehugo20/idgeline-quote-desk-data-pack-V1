
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

ROOT_DIR = Path(__file__).resolve().parents[1]

load_dotenv(ROOT_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.5-flash-lite"

RFQ_DIR = ROOT_DIR / "rfqs"
OUTPUT_DIR = ROOT_DIR / "outputs"

PRODUCTS_FILE = ROOT_DIR / "products.csv"
CROSS_REFERENCE_FILE = ROOT_DIR / "cross_reference.csv"
CUSTOMERS_FILE = ROOT_DIR / "customers.csv"

CONFIDENCE_THRESHOLD = 0.80

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")


def get_gemini_client():
    return genai.Client(api_key=API_KEY)
