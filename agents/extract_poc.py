import re
import json
import os
import sys
import time
from datetime import datetime

from dotenv import load_dotenv
from groq import Groq, RateLimitError, BadRequestError, APIStatusError

# Read GROQ_API_KEY from the .env file
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-120b"

# The category words used in the database table (see backend/README.md)
ALLOWED_CATEGORIES = ["scholarship", "scheme", "internship", "job"]

# A description must not talk about application status. If it does, we drop it
STATUS_PHRASES = ["now open", "currently open", "open for", "fresh application", "renewal", "closed", "last date"]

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
6. If the text uses several names for the SAME scheme, list it ONLY ONCE, using the longest full name written in the text. This applies only to: a short form in brackets that is just an abbreviation (for example "(PMSS)"), an abbreviation written alone (for example "PMSS"), or the same words with "PM" instead of "Prime Minister". But if one name has an extra bracketed part that describes a type of the scheme (for example "(Merit Based Scheme)"), it is a DIFFERENT scheme from the same name without that part. List both.
7. A website name, portal name, page heading, menu item, or the title of a notification or manual that only repeats the name of a scheme is NOT a new scheme. List the scheme once, with the fullest name that is written as a scheme (for example "POST GRADUATE SCHOLARSHIP SCHEME", not "AICTE PG Scholarship Portal" and not "PG Scholarship 2026-27 Notification").
8. This rule overrides rule 1: do not list a name that only appears in a menu, "Useful Links", footer or list of manuals, unless the text also says something about that item (for example who can apply, a date, a benefit, or that applications are open). A bare name in a link list is not a scheme. A heading or label above a phone number, email address, help desk text or copyright line is a contact label, not a scheme, even if it is a shortened form of a real scheme's name (for example "PG SCHOLARSHIP" above a help desk phone number).
9. Contact details do not make a name a scheme. A name that only appears as a heading or label next to a help desk, phone number or email address, or inside a copyright line, is NOT a scheme (for example "PG SCHOLARSHIP" above a help desk phone number). This rule overrides the exceptions in rule 8.
10. A scheme name with a different year or session (for example 2026-27 and 2025-26) is a DIFFERENT scheme, even when the rest of the name is almost the same. List every year separately, each copied exactly as written. This overrides rule 6.
"""

# Step 2: get the details of ONE scheme
DETAILS_PROMPT = """You extract details about ONE scholarship scheme from page text.
The user message gives the scheme name first, then the page text.
Reply ONLY with a JSON object in exactly this shape:
{"category": ..., "description_quotes": [...], "deadline": ..., "deadline_quote": ..., "deadline_note_quote": ..., "eligibility_quotes": [...], "rules": [...], "link": ...}

Rules:
1. Use only information about this exact scheme. Other schemes can have similar names (for example the same name with "(Merit Based Scheme)" added). They are different schemes, so do not use their information.
2. category: exactly one of "scholarship", "scheme", "internship" or "job". Use "scholarship" for money support for studies. If you are unsure, use null.
3. description_quotes: a list of at most 2 pieces of text, each copied WORD FOR WORD from the page text, that say what this scheme is for or what it gives. Never copy text about application status (such as open, closed, renewal or fresh applications). If there is no such text, use an empty list [].
4. deadline: the last date for STUDENTS to apply (fresh or renewal), written as YYYY-MM-DD. If one sentence gives the student closing date for several schemes, use that date for each of them. Never use institute, verification or L2 dates. If the text gives no student date for this scheme, use null. A rule without a year, such as "every year", is not a date, so use null for deadline then.
5. deadline_quote: the short piece of text copied WORD FOR WORD from the page text that gives the student date, for example: Last date to submit applications by student is 30-11-2026. It must come from a sentence that names this exact scheme, including every part of its name such as "(Merit Based Scheme)". Copy only the words about the student date, never words about institutes or verification. If deadline is null, use null. If deadline is not null, deadline_quote is required and must never be null: a deadline without its quote is thrown away, so copy the quote every time you give a date. The quote must contain the date itself, not just the label before it. If the page writes the date on the next lines (for example 15, th, March, 2027 on separate lines), copy the label and the whole date together as one piece, joined with single spaces.
6. eligibility_quotes: a list of pieces of text, each copied WORD FOR WORD from the page text, that say who can apply for this scheme, such as student category and state restrictions. Do not change, shorten or reword anything inside a piece. Do not copy text about application status (for example "open", "closed" or "renewal"). Do not copy rules that apply to all students or to the whole portal. If there is no such text, use an empty list [].
7. link: a full web address (starting with http) written in the text that is specifically for applying to or reading about this scheme. Do not use general links of the portal, such as links to find a service centre or help page, or links that are not about this scheme. If there is none, use null.
8. Never guess or invent anything. If you are unsure, use null or an empty list.
9. rules: a list of objects {"key": ..., "value": ..., "quote": ...}. Add one ONLY when one of your eligibility_quotes clearly states it, and copy that piece WORD FOR WORD into "quote". Allowed keys, nothing else: min_cgpa (number), max_income (number, rupees per year, so 8 lakh is 800000), max_age (number), max_experience (number), years (list of numbers, only if the quote gives the number, for example "2nd year" is [2]), genders (list of lowercase words), states (list of state names with normal capitalisation, for example Rajasthan, where students CAN apply, never states that are excluded), skill (one lowercase skill). If no quote clearly states a rule, use [].
10. deadline_note_quote: use it ONLY when deadline is null and the page gives the student last date as a yearly rule with no year, for example "due 30 November every year". Copy that piece WORD FOR WORD from a sentence that names this exact scheme. Never use institute or verification text. Otherwise use null.
"""

def wait_seconds(error):
    # Seconds to wait before retrying a Groq 429, or None when waiting will not help
    message = str(error)
    if "(TPD)" in message or "tokens per day" in message:
        return None  # daily limit: only a new day helps
    match = re.search(r"try again in (?:(\d+)m)?([\d.]+)s", message)
    if not match:
        return 10  # Groq gave no time: wait a safe 10 seconds
    seconds = int(match.group(1) or 0) * 60 + float(match.group(2))
    if seconds > 90:
        return None  # too long to wait inside one run
    return seconds + 1  # one extra second as a margin


def create_with_wait(**kwargs):
    # Groq per-minute limit (429): wait the time Groq asks for, then try again (4 tries in total)
    for attempt in range(1, 5):
        try:
            return client.chat.completions.create(**kwargs)
        except RateLimitError as error:
            seconds = wait_seconds(error)
            if seconds is None or attempt == 4:
                raise
            print(f"Warning: Groq per-minute limit, waiting {seconds:.0f} seconds (try {attempt} of 4)", file=sys.stderr)
            time.sleep(seconds)

def ask_model(system_prompt, user_text, extra=0):
    # Groq sometimes answers 400 "json_validate_failed" (its JSON was broken). Try up to 3 times (new seed each time), then give up.
    for attempt in (1, 2, 3):
        try:
            response = create_with_wait(
                model=MODEL,
                response_format={"type": "json_object"},
                temperature=max((0, 0.3, 0.6)[attempt - 1], 0.3 if extra else 0),
                seed=extra + attempt - 1,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_text},
                ],
            )
            return json.loads(response.choices[0].message.content)
        except BadRequestError as error:
            if "json_validate_failed" not in str(error) or attempt == 3:
                raise
            print(f"Warning: Groq returned broken JSON (400), trying again (try {attempt + 1} of 3)", file=sys.stderr)
            time.sleep(3 * attempt)


# Different dash and quote characters are treated as the plain ones when comparing text
CHAR_MAP = str.maketrans({
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2212": "-",
    "\u2018": "'", "\u2019": "'", "\u201b": "'", "\u00b4": "'", "`": "'",
    "\u201c": '"', "\u201d": '"', "\u200b": None, "\ufeff": None, "\u00ad": None,
})


import unicodedata


def normalize(text):
    # Same dash/quote style, no invisible characters, one space between words, lowercase,
    # so names and quotes can be compared with the page text
    text = unicodedata.normalize("NFKC", text).translate(CHAR_MAP)
    out = []
    for ch in text:
        cat = unicodedata.category(ch)
        if cat == "Cf":  # invisible formatting characters: drop them
            continue
        out.append("-" if cat == "Pd" else ch)  # any kind of dash becomes "-"
    text = " ".join("".join(out).split()).lower()
    # Page text puts line breaks around punctuation ("INR 6,00,000" / "."): no space before . , ; : ! ? ) or after (
    text = re.sub(r"\s+([.,;:!?)\]])", r"\1", text)
    return re.sub(r"([(\[])\s+", r"\1", text)


def clean_text(value):
    # Keep only real, non-empty text. Anything else becomes None (null in JSON)
    if isinstance(value, str) and value.strip():
        # The model sometimes uses a special hyphen (\u2011). Use a normal hyphen instead
        return value.replace("\u2011", "-").strip()
    return None

def clean_title(value):
    # Same title spelling on every run: any kind of dash becomes "-", invisible characters are dropped,
    # spaces are tidied. Without this, "2026–27" and "2026-27" would be saved as two different rows
    # (the database key is link + title)
    value = unicodedata.normalize("NFKC", value).translate(CHAR_MAP)
    out = []
    for ch in value:
        cat = unicodedata.category(ch)
        if cat == "Cf":
            continue
        out.append("-" if cat == "Pd" else ch)
    return " ".join("".join(out).split())

def clean_description(value):
    # Same as clean_text, but a description that talks about application status becomes None
    value = clean_text(value)
    if value is None:
        return None
    lower = value.lower()
    for phrase in STATUS_PHRASES:
        if phrase in lower:
            return None
    return value

def verified_text(quotes, page_text):
    # Join only the quoted pieces that really appear in the page text word for word
    if not isinstance(quotes, list):
        return None
    clean_page = normalize(page_text)
    kept = []
    for quote in quotes:
        if not isinstance(quote, str) or not quote.strip():
            continue
        if normalize(quote) not in clean_page:
            print(f"Warning: skipped text that is not in the page: {quote}", file=sys.stderr)
            continue
        quote = quote.strip().replace("\u2011", "-")
        if quote not in kept:
            kept.append(quote)
    return " ".join(kept) if kept else None

def verified_deadline(title, date_value, quote, page_text, all_names):
    # A date is accepted only if the model shows the exact words from the page that contain it
    def reject(reason):
        print(f"Warning: deadline dropped for '{title[:40]}': {reason} | quote: {quote}", file=sys.stderr)
        return None

    if date_value is None:
        return None  # the model found no date, nothing to check
    date_value = clean_date(date_value)
    if date_value is None:
        return reject("the date is not a real YYYY-MM-DD date")
    if not isinstance(quote, str) or not quote.strip():
        return reject("no quote was given")
    lower_quote = quote.lower()
    # Dates for institutes or verification are not student deadlines
    if "verification" in lower_quote or "institute" in lower_quote:
        return reject("the quote mentions institute or verification")
    # "15 th March, 2027" is read like "15 march 2027": no ordinal letters, no commas
    date_quote = re.sub(r"(\d)\s*(st|nd|rd|th)\b", r"\1", normalize(lower_quote)).replace(",", "")
    # The date must really be written inside the quote, in one of the usual ways
    d = datetime.strptime(date_value, "%Y-%m-%d")
    written = [
        d.strftime("%d-%m-%Y"),
        d.strftime("%d/%m/%Y"),
        d.strftime("%d.%m.%Y"),
        d.strftime("%d-%b-%Y"),    # 31-Dec-2026
        d.strftime("%d-%B-%Y"),
        d.strftime("%B %d, %Y"),   # December 05, 2026
        d.strftime("%b %d, %Y"),
        f"{d.day} {d.strftime('%B')} {d.year}",
        f"{d.day} {d.strftime('%b')} {d.year}",
        f"{d.strftime('%B')} {d.day}, {d.year}",
    ]
    if not any(w.lower().replace(",", "") in date_quote for w in written):
        return reject("the date is not written inside the quote")
    # The quote must be on the page. With several schemes, its line must name this scheme
    clean_quote = normalize(quote).replace('"', "")
    clean_title = normalize(title)
    # A page with only ONE scheme may split a date over several lines (a table cell per line: "15" / "th" / "March, 2027").
    # Then the quote only has to be on the page as a whole, ignoring ordinal letters (th, st, nd, rd)
    def no_ordinals(text):
        return re.sub(r"(\d)\s*(st|nd|rd|th)\b", r"\1", text)

    if len(all_names) <= 1:
        if no_ordinals(clean_quote) in no_ordinals(normalize(page_text).replace('"', "")):
            return date_value
    # Page as one text: each line cleaned, lines joined by one space; starts[i] = where line i begins
    lines = [" ".join(normalize(l).replace('"', "").split()) for l in page_text.splitlines()]
    starts, flat = [], ""
    for line in lines:
        starts.append(len(flat))
        flat += line + " "
    quote_flat = " ".join(clean_quote.split())
    title_n = " ".join(clean_title.split())
    names = {" ".join(normalize(n).split()) for n in all_names} | {title_n}
    at = flat.find(quote_flat) if quote_flat else -1
    found_quote = at != -1
    while at != -1:
        end = at + len(quote_flat)
        first = max(i for i, s in enumerate(starts) if s <= at)  # line where the quote starts
        region = flat[starts[max(0, first - 3)]:end]             # that line and 3 lines above it
        best = None
        for n in names:
            s = region.rfind(n)
            if n and s != -1 and (best is None or (s, len(n)) > best[0]):
                best = ((s, len(n)), n)
        # the closest name before the date (longest wins on a tie) must be this scheme
        if best is not None and best[1] == title_n:
            return date_value
        # same group: this name sits before the closest name, joined only by "and", "&", commas, quotes or a (...) bracket
        if best is not None and best[1] != title_n:
            t = region.rfind(title_n)
            inside_longer = any(n != title_n and title_n in n and region.startswith(n, t) for n in names)
            if t != -1 and not inside_longer and t < best[0][0]:
                gap = region[t + len(title_n):best[0][0]]
                gap = re.sub(r"\([^)]*\)", " ", gap)
                has_link = bool(re.search(r"\band\b|&|,", gap))
                gap = re.sub(r"\band\b|&", " ", gap)
                if has_link and not re.sub(r"[\W_]+", "", gap):
                    return date_value
        at = flat.find(quote_flat, at + 1)
    if not found_quote:
        return reject("the quote is not on the page word for word")
    return reject("the quote's line does not name this scheme")


def clean_date(value):
    # The database column is a date, so only a real YYYY-MM-DD date is allowed
    value = clean_text(value)
    if value is None:
        return None
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return None
    return value


def clean_category(value):
    # Only the four category words that the database table uses are allowed
    value = clean_text(value)
    if value is not None and value.lower() in ALLOWED_CATEGORIES:
        return value.lower()
    return None


def clean_link(value):
    # A link must be a web address
    value = clean_text(value)
    if value is not None and value.lower().startswith("http"):
        return value
    return None

def verified_link(value, page_text):
    # A link must be a web address that is really written in the page text
    value = clean_link(value)
    if value is None or value not in page_text:
        return None
    return value

def find_scheme_names(page_text):
    clean_page = normalize(page_text)
    for extra in (0, 3):  # an empty result is asked once more, with a new seed
        data = ask_model(NAMES_PROMPT, page_text, extra)
        names = data.get("names", []) if isinstance(data, dict) else []
        result = []
        for name in names:
            if not isinstance(name, str) or not name.strip():
                continue
            # Safety check: the name must really be in the page text
            if normalize(name) not in clean_page:
                print(f"Warning: skipped a name that is not in the text: {name}", file=sys.stderr)
                continue
            if normalize(name) in [normalize(r) for r in result]:
                continue
            result.append(name)
        if result:
            return result
        if extra == 0:
            print("Warning: no scheme names found, asking once more", file=sys.stderr)
    return []


def fix_case(text):
    # Normal capitalisation for names written in all capitals or all lowercase
    if text.isupper() or text.islower():
        return " ".join(w if w in ("and", "of") else w.capitalize() for w in text.lower().split())
    return text

NEG = re.compile(r"\b(not|except|excluding|exclude|other than|cannot|without|barring)\b")

def clean_rules(items, eligibility):
    # Keep a rule only if its quote is inside the verified eligibility text and really states the value
    if not isinstance(items, list) or not eligibility:
        return {}
    elig = normalize(eligibility)
    hint = {"min_cgpa": ("cgpa", "gpa"), "max_income": ("income",),
            "max_age": ("age",), "max_experience": ("experience",)}
    up = ("up to", "upto", "below", "less than", "under", "maximum", "not exceed", "not more than", "within")
    low = ("minimum", "at least", "not less than", "above", "more than", "or more", "or above")
    out = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        key, value, quote = item.get("key"), item.get("value"), item.get("quote")
        if not isinstance(quote, str) or normalize(quote) not in elig:
            continue
        qo = normalize(quote)
        q = qo.lower()
        nums = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*\.?\d*", q)]
        ok = False
        if key in hint:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                continue
            if not any(w in q for w in hint[key]):
                continue
            if not any(w in q for w in (up if key.startswith("max_") else low)):
                continue
            if key == "max_income" and "lakh" in q:
                ok = any(abs(n * 100000 - value) < 1 for n in nums)
            else:
                ok = any(abs(n - value) < 1e-9 for n in nums)
        elif key == "years":
            if isinstance(value, list) and value and all(isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 6 for v in value):
                ok = all(float(v) in nums for v in value) and not NEG.search(q)
        elif key == "genders":
            value = gender_values(value, qo)
            if value and not NEG.search(q):
                ok = True
        elif key == "states":
            if isinstance(value, list) and value and all(isinstance(v, str) and v.strip() for v in value):
                found = [re.search(r"\b" + re.escape(v.strip()) + r"\b", qo, re.I) for v in value]
                if all(found) and not NEG.search(q):
                    value = [fix_case(m.group(0)) for m in found]
                    ok = True
        elif key == "skill":
            if isinstance(value, str) and value.strip():
                value = value.strip().lower()
                ok = bool(re.search(r"\b" + re.escape(value) + r"\b", q)) and not NEG.search(q)
        if ok and key not in out:
            out[key] = value
    return out

GENDER_WORDS = {
    "female": ("female", "females", "woman", "women", "girl", "girls"),
    "male": ("male", "males", "man", "men", "boy", "boys"),
}
OTHER_GENDER = re.compile(r"transgender|non-binary|third gender", re.I)

def gender_values(value, quote):
    # Gives ["female"] or ["male"] only if the quote names exactly that one gender; otherwise None
    if not isinstance(value, list) or not value or OTHER_GENDER.search(quote):
        return None
    to_canon = {w: c for c, ws in GENDER_WORDS.items() for w in ws}
    wanted = set()
    for v in value:
        if not isinstance(v, str) or v.strip().lower() not in to_canon:
            return None
        wanted.add(to_canon[v.strip().lower()])
    in_quote = {c for w, c in to_canon.items() if re.search(r"\b" + w + r"\b", quote, re.I)}
    return sorted(wanted) if wanted == in_quote and len(wanted) == 1 else None

def verified_deadline_note(title, quote, deadline, page_text, all_names):
    # A yearly rule (no year) is kept only if it is on the page and its line names this scheme
    def reject(reason):
        print(f"Warning: deadline_note dropped for '{title[:40]}': {reason} | quote: {quote}", file=sys.stderr)
        return None

    if quote is None or deadline is not None:
        return None  # nothing to check, or a full date already exists
    if not isinstance(quote, str) or not quote.strip():
        return None
    quote = quote.strip().replace("\u2011", "-")
    lower_quote = quote.lower()
    if "verification" in lower_quote or "institute" in lower_quote:
        return reject("the quote mentions institute or verification")
    if not any(w in lower_quote for w in ("every year", "each year", "annual", "yearly")):
        return reject("it is not a yearly rule")
    if any(str(y) in quote for y in range(2000, 2100)):
        return reject("it contains a year, so it is a date and not a yearly rule")
    clean_quote = normalize(quote).replace('"', "")
    clean_title = normalize(title)
    longer_names = [normalize(n) for n in all_names if n != title and clean_title in normalize(n)]
    found_quote = False
    for line in page_text.splitlines():
        clean_line = normalize(line).replace('"', "")
        if clean_quote not in clean_line:
            continue
        found_quote = True
        if len(all_names) > 1:
            rest = clean_line
            for longer in longer_names:
                rest = rest.replace(longer, " ")
            if clean_title not in rest:
                continue
        return quote
    if not found_quote:
        return reject("the quote is not on the page word for word")
    return reject("the quote's line does not name this scheme")


def extract_details(name, page_text, source, all_names):
    user_text = f"Scheme name: {name}\n\nPage text:\n{page_text}"
    data = ask_model(DETAILS_PROMPT, user_text)
    if not isinstance(data, dict):
        data = {}
    # One-scheme page that says "last date", but the model gave no date: ask once more, take only the date
    if (len(all_names) <= 1 and not data.get("deadline") and not data.get("deadline_note_quote")
            and "last date" in normalize(page_text)):
        print(f"Warning: no deadline for '{name[:40]}', asking once more", file=sys.stderr)
        again = ask_model(DETAILS_PROMPT, user_text, 3)
        if isinstance(again, dict):
            data["deadline"] = again.get("deadline")
            data["deadline_quote"] = again.get("deadline_quote")
    # Same keys, in the same order, as the columns of the "opportunities" table
    eligibility = verified_text(data.get("eligibility_quotes"), page_text)
    deadline = verified_deadline(name, data.get("deadline"), data.get("deadline_quote"), page_text, all_names)
    return {
        "title": clean_title(name),
        "category": clean_category(data.get("category")),
        "organization": None,  # the page text does not name who offers a scheme, so left empty for now
        "description": clean_description(verified_text(data.get("description_quotes"), page_text)),
        "eligibility": eligibility,
        "deadline": deadline,
        "deadline_note": verified_deadline_note(name, data.get("deadline_note_quote"), deadline, page_text, all_names),
        "link": verified_link(data.get("link"), page_text),
        "source": source,
        "rules": clean_rules(data.get("rules"), eligibility),
    }


def drop_umbrella_rows(rows):
    # An "umbrella" row is a general program row with sub-schemes under it, for example
    # "X 2026-27" next to "X 2026-27 - 10th Passed" and "X 2026-27 - 12th Passed".
    # It is dropped only if it has no deadline, no deadline_note, no eligibility, no rules AND
    # its title is the start (ending at a word boundary) of 2 or more other titles on the same page
    titles = [normalize(r["title"]) for r in rows]
    kept = []
    for i, r in enumerate(rows):
        t = titles[i]
        empty = not (r["deadline"] or r["deadline_note"] or r["eligibility"] or r["rules"])
        children = [o for j, o in enumerate(titles)
                    if j != i and t and len(o) > len(t) and o.startswith(t) and not o[len(t)].isalnum()]
        if empty and len(children) >= 2:
            name = r["title"][:60]
            print(f"Warning: dropped umbrella row '{name}' ({len(children)} sub-schemes on the same page)", file=sys.stderr)
            continue
        kept.append(r)
    return kept


CLOSED_MARKERS = ("apply now", "application closed")

def drop_closed_names(names, page_text):
    # Buddy4Study-style pages end every scheme block with "Apply Now" (open) or "Application Closed".
    # A name is dropped only if EVERY place it appears is followed (first marker line after it) by
    # "Application Closed". No markers, any open place, or a name not found line by line: keep it
    lines = [normalize(line) for line in page_text.splitlines()]
    kept = []
    for name in names:
        target = normalize(name)
        statuses = []
        for i, line in enumerate(lines):
            if target in line:
                statuses.append(next((l for l in lines[i + 1:] if l in CLOSED_MARKERS), None))
        if statuses and all(st == "application closed" for st in statuses):
            print(f"Warning: skipped a closed scheme (page says Application Closed): {name}", file=sys.stderr)
            continue
        kept.append(name)
    return kept


def keep_dated_names(names, page_text):
    # Pages cleaned by clean_buddy4study() have lines "NAME | Deadline Date: DATE", one per scheme.
    # If the page has such lines, a name is kept only if it is the NAME of one of them: intro
    # headings and FAQ lines that repeat a scheme name without a date are not schemes of their own.
    # No such lines on the page (other sites): all names are kept.
    marker = " | deadline date:"
    dated = set()
    for line in page_text.splitlines():
        line = normalize(line)
        if marker in line:
            dated.add(line.split(marker)[0].strip())
    if not dated:
        return names
    kept = []
    for name in names:
        if normalize(name) in dated:
            kept.append(name)
        else:
            print(f"Warning: skipped a name with no 'Deadline Date' line on the page: {name}", file=sys.stderr)
    return kept

def dated_line_names(page_text):
    # Scheme names taken from "NAME | Deadline Date:" lines, without asking the model
    names, seen = [], set()
    for line in page_text.splitlines():
        parts = re.split(r"\s*\|\s*Deadline Date:", line, maxsplit=1)
        if len(parts) == 2 and parts[0].strip() and normalize(parts[0]) not in seen:
            seen.add(normalize(parts[0]))
            names.append(parts[0].strip())
    return names

def drop_duplicate_names(names):
    # One scheme written two ways: keep one name (the longest). Different years stay separate
    names = [n for n in names if not normalize(n).endswith("notification")] or names
    year = r"\b20\d\d(?:-\d\d)?\b"
    groups = {}
    for n in names:
        key = re.sub(r"\bprime minister(?:'s)?\b", "pm", normalize(n))
        key = re.sub(r"\bpg\b|\bpostgraduate\b", "post graduate", key)
        base = " ".join(re.sub(year, " ", key).split())
        base = re.sub(r" scheme$", "", base)
        groups.setdefault(base, []).append((n, tuple(re.findall(year, key))))
    keep = set()
    for group in groups.values():
        one_year = len({y for _, y in group if y}) <= 1
        best = {}
        for n, y in group:
            slot = () if one_year else y
            if slot not in best or len(n) > len(best[slot]):
                best[slot] = n
        keep.update(best.values())
    return [n for n in names if n in keep]

def extract_opportunities(page_text, source=None):
    names = drop_duplicate_names(dated_line_names(page_text) or find_scheme_names(page_text))
    # names with a dated line only: undated intro/FAQ names must not take part in the deadline check
    dated_names = keep_dated_names(names, page_text)
    open_names = [n for n in drop_closed_names(names, page_text) if n in dated_names]
    results = [extract_details(name, page_text, source, dated_names) for name in open_names]
    results = drop_umbrella_rows(results)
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
    # Usage: python agents/extract_poc.py <text file> [website address the text came from]
    # Print in UTF-8, so special characters also work when the output is saved with ">"
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    from_file = len(sys.argv) > 1
    source = None
    if from_file:
        file_path = sys.argv[1]
        if len(sys.argv) > 2:
            source = sys.argv[2]
        try:
            page_text = read_text_file(file_path)
        except FileNotFoundError:
            print(f"Error: file not found: {file_path}")
            sys.exit(1)
    else:
        page_text = SAMPLE_TEXT

    try:
        result = extract_opportunities(page_text, source)
    except json.JSONDecodeError:
        print("Error: the model did not return valid JSON. Try running again.")
        sys.exit(1)
    
    except RateLimitError as error:
        print("Error: the Groq limit is reached (per-minute limit still full after waiting, or the daily limit is used up). Wait a while and try again.")
        print(f"Details: {error}")
        sys.exit(1)

    except APIStatusError as error:
        # 413 = page text too big for one Groq request; 400 = broken JSON twice in a row
        if error.status_code == 413:
            print("Error: the page text is too big for one Groq request (413). Skip this page.")
        else:
            print(f"Error: Groq refused the request ({error.status_code}). Try running again.")
        print(f"Details: {error}")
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