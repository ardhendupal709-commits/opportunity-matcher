import os
os.environ.setdefault("GROQ_API_KEY", "test")
import extract_poc

PAGE = "PG Scheme\nLast date to apply is 15-03-2027."
GOOD = {"deadline": "2027-03-15", "deadline_quote": "Last date to apply is 15-03-2027"}

def run(replies, page=PAGE, names=("PG Scheme",)):
    calls = []
    def fake(prompt, text, extra=0):
        calls.append(extra)
        return dict(replies[len(calls) - 1])
    extract_poc.ask_model = fake
    row = extract_poc.extract_details("PG Scheme", page, None, list(names))
    return row["deadline"], calls

assert run([{"deadline": None}, GOOD]) == ("2027-03-15", [0, 3])
assert run([GOOD]) == ("2027-03-15", [0])
assert run([{"deadline": None}, {"deadline": None}]) == (None, [0, 3])
assert run([{"deadline": None}], page="PG Scheme") == (None, [0])
assert run([{"deadline": None}], names=("PG Scheme", "Other")) == (None, [0])
print("OK: empty deadline tests passed")
