# Implement Zero-shot, One-shot, and Few-shot prompting for a text classification task. Compare response accuracy, token usage, and consistency.This implementation uses sentiment classification through any compatible OpenAI Chat Completions API, including your AI gateway, with a graphical interface.

import tkinter as tk
from tkinter import ttk
import json
import urllib.request
import urllib.error
import threading
import queue
from urllib.parse import urlsplit


# Training examples for prompting
examples = [
    ("I loved this movie.", "positive"),
    ("Terrible service.", "negative"),
    ("The store opens at nine.", "neutral")
]

# Test dataset
tests = [
    ("What a wonderful experience!", "positive"),
    ("I regret buying this.", "negative"),
    ("The package arrived on Monday.", "neutral")
]


# Automatically correct API endpoint
def normalize_url(url):
    url = url.strip().rstrip("/")
    parts = urlsplit(url)

    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError("Enter a valid HTTP or HTTPS API URL.")

    if parts.hostname == "ai.bchbenjamin.in" and parts.path in (
        "", "/v1", "/v1/chat/completions"
    ):
        url = "http://127.0.0.1:18282/v1"

    if url.endswith("/chat/completions"):
        return url

    if url.endswith("/v1"):
        return url + "/chat/completions"

    return url + "/v1/chat/completions"


# Perform sentiment classification using an LLM
def classify(url, model, key, sentence, shots):
    messages = [{
        "role": "system",
        "content": "Classify sentiment as positive, negative "
                   "or neutral. Return only the label."
    }]

    # Add examples depending on prompting technique
    for text, label in examples[:shots]:
        messages += [
            {"role": "user", "content": text},
            {"role": "assistant", "content": label}
        ]

    messages.append({
        "role": "user",
        "content": sentence
    })

    data = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": 0.3, "max_tokens": 12
    }).encode()

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "AI-Lab5/1.0"
    }

    if key:
        headers["Authorization"] = "Bearer " + key

    req = urllib.request.Request(
        normalize_url(url),
        data=data,
        headers=headers
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.load(response)

    except urllib.error.HTTPError as error:
        detail = error.read().decode(
            "utf-8", errors="replace"
        )[:400]

        raise RuntimeError(
            f"HTTP {error.code}: {detail}"
        ) from error

    label = result["choices"][0]["message"]["content"].strip().lower()

    return label, (result.get("usage") or {}).get("total_tokens")


# Compare prompting techniques
def evaluate(url, model, key):
    report = []

    for name, shots in [
        ("Zero-shot", 0),
        ("One-shot", 1),
        ("Few-shot", 3)
    ]:
        correct = consistent = tokens = 0
        known = True

        report.append(name)

        for sentence, actual in tests:
            predictions = []

            # Repeat classification to measure consistency
            for _ in range(2):
                label, count = classify(
                    url, model, key, sentence, shots
                )

                predictions.append(label)
                correct += label == actual

                if count is None:
                    known = False
                else:
                    tokens += count

            consistent += (
                predictions[0] == predictions[1]
                and predictions[0] in
                ("positive", "negative", "neutral")
            )

            report.append(
                f"{sentence} | {actual} -> "
                f"{', '.join(predictions)}"
            )

        # Calculate evaluation metrics
        report.append(
            f"Accuracy: {correct / (2 * len(tests)):.1%}"
        )

        report.append(
            f"Consistency: {consistent / len(tests):.1%}"
        )

        report.append(
            f"Total tokens: {tokens if known else 'Unavailable'}\n"
        )

    return "\n".join(report)


# Graphical user interface
def build():
    root = tk.Tk()
    root.title("AI Lab 5 - Prompt Engineering")
    root.geometry("780x550")

    fields = []

    for label in [
        "Chat completions URL",
        "Model ID",
        "API key (optional)"
    ]:
        ttk.Label(root, text=label).pack(
            anchor="w", padx=10
        )

        entry = ttk.Entry(
            root, show="*" if "key" in label else ""
        )

        # Default API configuration
        if label == "Chat completions URL":
            entry.insert(
                0, "http://127.0.0.1:18282/v1"
            )

        elif label == "Model ID":
            entry.insert(0, "qwen2.5-0.5b")

        entry.pack(fill="x", padx=10, pady=3)
        fields.append(entry)

    output = tk.Text(root, wrap="word")
    results = queue.Queue()

    # Display results without freezing the GUI
    def poll():
        try:
            result = results.get_nowait()

        except queue.Empty:
            root.after(100, poll)
            return

        output.delete("1.0", "end")
        output.insert("end", result)
        button.config(state="normal")

    def run():
        url, model, key = [
            entry.get().strip() for entry in fields
        ]

        if not url or not model:
            output.delete("1.0", "end")
            output.insert(
                "end", "Enter the API URL and model ID."
            )
            return

        button.config(state="disabled")
        output.delete("1.0", "end")
        output.insert("end", "Evaluating 18 API requests...")

        def worker():
            try:
                results.put(evaluate(url, model, key))

            except Exception as error:
                results.put("Error: " + str(error))

        threading.Thread(
            target=worker, daemon=True
        ).start()

        root.after(100, poll)

    button = ttk.Button(
        root,
        text="Compare prompting techniques",
        command=run
    )

    button.pack(pady=8)

    output.pack(
        fill="both", expand=True, padx=10, pady=10
    )

    return root, fields, button, output


# Main program
if __name__ == "__main__":
    build()[0].mainloop()