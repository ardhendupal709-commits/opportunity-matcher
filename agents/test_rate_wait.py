import types
import httpx
import extract_poc
from groq import RateLimitError
from extract_poc import wait_seconds

TPM = "Error code: 429 - Rate limit reached on tokens per minute (TPM): Limit 8000, Used 2915, Requested 5330. Please try again in 1.8375s."
TPM_MIN = "Error code: 429 - Rate limit reached on tokens per minute (TPM): Please try again in 1m2.5s."
TPD = "Error code: 429 - Rate limit reached on tokens per day (TPD): Limit 200000, Used 199900. Please try again in 20m10s."
NO_TIME = "Error code: 429 - Rate limit reached."


def make_error(message):
    response = httpx.Response(429, request=httpx.Request("POST", "https://api.groq.com/x"))
    return RateLimitError(message, response=response, body=None)


# 1. How long to wait
assert abs(wait_seconds(make_error(TPM)) - 2.8375) < 0.001
assert abs(wait_seconds(make_error(TPM_MIN)) - 63.5) < 0.001
assert wait_seconds(make_error(TPD)) is None
assert wait_seconds(make_error(NO_TIME)) == 10

# 2. A fake client that raises the given errors first, then answers. sleep is replaced: no real waiting
waits = []
extract_poc.time.sleep = lambda s: waits.append(s)


def install_fake(errors):
    calls = []

    def fake_create(**kwargs):
        calls.append(1)
        if errors:
            raise errors.pop(0)
        message = types.SimpleNamespace(content='{"ok": true}')
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=message)])

    extract_poc.client = types.SimpleNamespace(
        chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=fake_create)))
    return calls


def gives_up():
    try:
        extract_poc.ask_model("system", "user")
    except RateLimitError:
        return True
    return False


# Two per-minute errors, then success: waits twice, returns the answer
waits.clear()
calls = install_fake([make_error(TPM), make_error(TPM)])
assert extract_poc.ask_model("system", "user") == {"ok": True}
assert len(calls) == 3 and len(waits) == 2

# Daily limit: gives up at once, no waiting
waits.clear()
calls = install_fake([make_error(TPD) for _ in range(10)])
assert gives_up() and len(calls) == 1 and waits == []

# Per-minute limit that never clears: 4 tries, 3 waits, then gives up
waits.clear()
calls = install_fake([make_error(TPM) for _ in range(10)])
assert gives_up() and len(calls) == 4 and len(waits) == 3
print("ALL PASSED")