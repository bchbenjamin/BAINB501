import json, urllib.request
URL = "http://127.0.0.1:18282/v1/chat/completions"
MODEL = "qwen2.5-0.5b"
def ask(messages, temp=0, limit=32):
    payload = dict(model=MODEL, messages=messages,
                   temperature=temp, max_tokens=limit)
    req = urllib.request.Request(URL, json.dumps(payload).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    return data["choices"][0]["message"]["content"].strip(), data["usage"]["total_tokens"]

def user(text):
    return {"role": "user", "content": text}
def system(text):
    return {"role": "system", "content": text}
def assistant(text):
    return {"role": "assistant", "content": text}
