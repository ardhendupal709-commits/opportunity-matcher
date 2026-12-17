import types
import extract_poc

seen = {}

def fake_create(**kwargs):
    seen.update(kwargs)
    message = types.SimpleNamespace(content='{"ok": true}')
    return types.SimpleNamespace(choices=[types.SimpleNamespace(message=message)])

# Replace the Groq client with a fake that only records what it was asked
extract_poc.client = types.SimpleNamespace(
    chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=fake_create))
)
assert extract_poc.ask_model("system", "user") == {"ok": True}
assert seen["temperature"] == 0
assert seen["seed"] == 0
print("ALL PASSED")