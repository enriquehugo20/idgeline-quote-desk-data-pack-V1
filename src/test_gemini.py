
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.5-flash-lite"


def main():
    if not API_KEY:
        raise ValueError("GEMINI_API_KEY not found in .env")

    client = genai.Client(api_key=API_KEY)

    print(f"Testing Gemini API...")
    print(f"Model: {MODEL}")

    response = client.models.generate_content(
        model=MODEL,
        contents="Respond only with: Gemini API connection successful."
    )

    print("\nAPI RESPONSE:")
    print(response.text)

    print("\nConnection test completed.")


if __name__ == "__main__":
    main()
