import os
os.environ.setdefault("GROQ_API_KEY", "test")
import extract_poc as ep

def run(replies):
    calls = []
    def fake(prompt, text, extra=0):
        calls.append(extra)
        return replies.pop(0)
    ep.ask_model = fake
    return ep.find_scheme_names("A Scheme"), calls

assert run([{"names": ["A Scheme"]}]) == (["A Scheme"], [0])
assert run([{"names": []}, {"names": ["A Scheme"]}]) == (["A Scheme"], [0, 3])
assert run([{"names": []}, {"names": []}]) == ([], [0, 3])
print("empty names OK")