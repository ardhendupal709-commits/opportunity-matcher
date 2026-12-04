import json
import os

from dotenv import load_dotenv
from groq import Groq

# Read GROQ_API_KEY from the .env file
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# A made-up scholarship page, just for testing
SAMPLE_TEXT = """
National Merit Scholarship 2027
Open to Indian students currently in their final year of engineering.
Minimum 75% marks in the last semester and family income below 6 lakh per year.
Last date to apply: 15 March 2027.
Apply here: https://example.org/national-merit-2027
"""

SYSTEM_PROMPT = (
    "You extract scholarship details from page text. "
    "Reply ONLY with JSON containing exactly these keys: "
    "title, deadline, eligibility, link. "
    "If something is missing, use null."
)


def extract_opportunity(page_text):
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        response_format={"type": "json_object"},
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": page_text},
        ],
    )
    return json.loads(response.choices[0].message.content)


if __name__ == "__main__":
    result = extract_opportunity(SAMPLE_TEXT)
    print(json.dumps(result, indent=2))