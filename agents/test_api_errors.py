import httpx
import groq
import extract_poc

# no real waiting in this test
waits = []
extract_poc.time.sleep = lambda s: waits.append(s)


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

# 2. broken JSON three times -> error, exactly 3 calls
extract_poc.client = FakeClient([bad("json_validate_failed"), bad("json_validate_failed"), bad("json_validate_failed")])
try:
    extract_poc.ask_model("s", "u")
    raise SystemExit("FAIL: expected an error")
except groq.BadRequestError:
    assert extract_poc.client.calls == 3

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
page = "Last date for online submission of application by the student\n15\nth\nMarch, 2027\nLast date for verification by the Institutes\n31\nst\nMarch, 2027"
q = "Last date for online submission of application by the student 15 th March, 2027"
assert extract_poc.verified_deadline("PG", "2027-03-15", q, page, ["PG"]) == "2027-03-15"   # one scheme: split lines are fine
assert extract_poc.verified_deadline("PG", "2027-03-15", q, page, ["PG", "Other"]) is None  # two schemes: must be one line
q2 = "Last date for verification by the Institutes 31 st March, 2027"
assert extract_poc.verified_deadline("PG", "2027-03-31", q2, page, ["PG"]) is None          # institute date still refused
page2 = "Last date by the student 15th March, 2027"
q3 = "Last date by the student 15 th March, 2027"
assert extract_poc.verified_deadline("PG", "2027-03-15", q3, page2, ["PG"]) == "2027-03-15"  # 15th vs 15 th

print("OK: all API error and date tests passed")


# 5. each retry uses a new seed and waits first: seeds 0, 1, 2 and waits 3 s, then 6 s
seeds = []
temps = []
waits.clear()
steps = [bad("json_validate_failed"), bad("json_validate_failed"), '{"a": 1}']
def create_recording(**kwargs):
    seeds.append(kwargs["seed"])
    temps.append(kwargs["temperature"])
    step = steps.pop(0)
    if isinstance(step, Exception):
        raise step
    return Obj(choices=[Obj(message=Obj(content=step))])
extract_poc.client = Obj(chat=Obj(completions=Obj(create=create_recording)))
assert extract_poc.ask_model("s", "u") == {"a": 1}
assert seeds == [0, 1, 2], seeds
assert temps == [0, 0.3, 0.6], temps
assert waits == [3, 6], waits
print("retry OK")
