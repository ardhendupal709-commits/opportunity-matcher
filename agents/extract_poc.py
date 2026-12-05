import json
import os
import sys

from dotenv import load_dotenv
from groq import Groq

# Read GROQ_API_KEY from the .env file
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-120b"

# Used only when no file path is given (a made-up scholarship page)
SAMPLE_TEXT = """
National Merit Scholarship 2027
Open to Indian students currently in their final year of engineering.
Minimum 75% marks in the last semester and family income below 6 lakh per year.
Last date to apply: 15 March 2027.
Apply here: https://example.org/national-merit-2027
"""

# Step 1: only find the scheme names
NAMES_PROMPT = """You find scholarship schemes in page text.
Reply ONLY with a JSON object in exactly this shape:
{"names": ["scheme name 1", "scheme name 2"]}

Rules:
1. List every distinct scholarship scheme named anywhere in the text, including schemes that are only mentioned in sentences about renewal applications.
2. Each name must be copied exactly as written in the text. Do not add words that are not part of the name, such as "scheme is now open".
3. If a name is written inside quotation marks in the text, leave the quotation marks out.
4. If there is no scheme, reply {"names": []}.
5. Never invent a scheme.
"""

# Step 2: get the details of ONE scheme
DETAILS_PROMPT = """You extract details about ONE scholarship scheme from page text.
The user message gives the scheme name first, then the page text.
Reply ONLY with a JSON object in exactly this shape:
{"deadline": ..., "eligibility": ..., "link": ...}

Rules:
1. Use only information about this exact scheme. Other schemes can have similar names (for example the same name with "(Merit Based Scheme)" added). They are different schemes, so do not use their information.
2. deadline: the last date for STUDENTS to apply (fresh or renewal), written as YYYY-MM-DD. If one sentence gives the student closing date for several schemes, use that date for each of them. Never use institute or verification dates. If the text gives no student date for this scheme, use null.
3. eligibility: everything the text says about who can apply for this scheme, such as student category and state restrictions. Stay close to the wording of the text and do not swap words for similar ones (for example, do not change "belong to" into "residing in"). Do not put application status (for example "open", "closed" or "renewal") in eligibility. Keep names (such as state names) spelled exactly as written. If the text does not say, use null. Do not use general portal rules.
4. 4. link: a full web address (starting with http) written in the text that is specifically for applying to or reading about this scheme. Do not use general links of the portal, such as links to find a service centre or help page, or links that are not about this scheme. If there is none, use null.
5. Never guess or invent anything. If you are unsure, use null.
"""


def ask_model(system_prompt, user_text):
    response = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text},
        ],
    )
    return json.loads(response.choices[0].message.content)


def normalize(text):
    # Lowercase and collapse extra spaces, so names can be compared with the page text
    return " ".join(text.split()).lower()


def find_scheme_names(page_text):
    data = ask_model(NAMES_PROMPT, page_text)
    names = data.get("names", []) if isinstance(data, dict) else []
    clean_page = normalize(page_text)
    result = []
    for name in names:
        if not isinstance(name, str) or not name.strip():
            continue
        # Safety check: the name must really be in the page text
        if normalize(name) not in clean_page:
            print(f"Warning: skipped a name that is not in the text: {name}", file=sys.stderr)
            continue
        if name not in result:
            result.append(name)
    return result


def extract_details(name, page_text):
    user_text = f"Scheme name: {name}\n\nPage text:\n{page_text}"
    data = ask_model(DETAILS_PROMPT, user_text)
    if not isinstance(data, dict):
        data = {}
    return {
        "title": name,
        "deadline": data.get("deadline"),
        "eligibility": data.get("eligibility"),
        "link": data.get("link"),
    }


def extract_opportunities(page_text):
    names = find_scheme_names(page_text)
    results = [extract_details(name, page_text) for name in names]
    # A link shared by several schemes is a general portal link, not a scheme's own link
    links = [r["link"] for r in results if r["link"]]
    for r in results:
        if r["link"] and links.count(r["link"]) > 1:
            r["link"] = None
    return results


def read_text_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


if __name__ == "__main__":
    # sys.argv is the list of words typed after "python". Index 1 is the first extra word.
    from_file = len(sys.argv) > 1
    if from_file:
        file_path = sys.argv[1]
        try:
            page_text = read_text_file(file_path)
        except FileNotFoundError:
            print(f"Error: file not found: {file_path}")
            sys.exit(1)
    else:
        page_text = SAMPLE_TEXT

    try:
        result = extract_opportunities(page_text)
    except json.JSONDecodeError:
        print("Error: the model did not return valid JSON. Try running again.")
        sys.exit(1)

    # ensure_ascii=False prints characters like the dash "–" normally instead of \u2013
    text = json.dumps(result, indent=2, ensure_ascii=False)
    print(text)

    # When a real file was given, also save the result so teammates can use the same data
    if from_file:
        output_path = os.path.join(os.path.dirname(__file__), "sample_output.json")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"\nSaved to {output_path}")