import httpx
import groq
import extract_poc


class Obj:
    def __init__(self, **kw):
        self.__dict__.update(kw)


class FakeClient:
    # Pretend Groq: each call returns the next step (an error is raised, text is returned as the reply)
    def __init__(self, steps):
        self.steps = list(steps)
        self.calls = 0
        self.chat = Obj(completions=Obj(create=self.create))

    def create(self, **kwargs):
        self.calls += 1
        step = self.steps.pop(0)
        if isinstance(step, Exception):
            raise step
        return Obj(choices=[Obj(message=Obj(content=step))])


def bad(text):
    response = httpx.Response(400, request=httpx.Request("POST", "https://api.groq.com"))
    return groq.BadRequestError(text, response=response, body=None)


# 1. broken JSON once, then fine -> works, 2 calls
extract_poc.client = FakeClient([bad("json_validate_failed"), '{"a": 1}'])
assert extract_poc.ask_model("s", "u") == {"a": 1}
assert extract_poc.client.calls == 2

# 2. broken JSON twice -> error, exactly 2 calls
extract_poc.client = FakeClient([bad("json_validate_failed"), bad("json_validate_failed")])
try:
    extract_poc.ask_model("s", "u")
    raise SystemExit("FAIL: expected an error")
except groq.BadRequestError:
    assert extract_poc.client.calls == 2

# 3. a different 400 -> no retry, 1 call
extract_poc.client = FakeClient([bad("model not found")])
try:
    extract_poc.ask_model("s", "u")
    raise SystemExit("FAIL: expected an error")
except groq.BadRequestError:
    assert extract_poc.client.calls == 1

# 4. new date styles
for quote in ("Last date 31-Dec-2026", "Last date 31 December 2026"):
    assert extract_poc.verified_deadline("X", "2026-12-31", quote, quote, ["X"]) == "2026-12-31", quote
q = "Last date December 05, 2026"
assert extract_poc.verified_deadline("X", "2026-12-05", q, q, ["X"]) == "2026-12-05"
q = "Last date for online submission 15 th March, 2027"
assert extract_poc.verified_deadline("X", "2027-03-15", q, q, ["X"]) == "2027-03-15"
q = "Last date 1st April, 2027"
assert extract_poc.verified_deadline("X", "2027-04-01", q, q, ["X"]) == "2027-04-01"

print("OK: all API error and date tests passed")