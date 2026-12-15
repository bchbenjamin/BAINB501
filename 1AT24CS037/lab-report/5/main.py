"""Manual-aligned sentiment classification. Local OpenAI-compatible API."""
from pathlib import Path
import json, time, urllib.request
import pandas as pd

URL = "http://127.0.0.1:18282/v1/chat/completions"
MODEL = "qwen2.5-0.5b"
dataset = [
    ("This movie was fantastic! Loved every moment.", "Positive"),
    ("Absolutely terrible experience, waste of money.", "Negative"),
    ("The food was decent, but the service was slow.", "Negative"),
    ("What a wonderful day, the sun is shining.", "Positive"),
    ("I have no strong feelings about this product.", "Neutral"),
    ("This is the best product I've ever bought!", "Positive"),
    ("My order arrived broken and late.", "Negative"),
    ("Such an inspiring story, highly recommend.", "Positive"),
]
df = pd.DataFrame(dataset, columns=["text", "true_label"])
one_example = ("This product is amazing!", "Positive")
few_examples = [dataset[i] for i in (0, 1, 3)]

def classify(text, examples=(), one=False):
    prompt = ("Classify the sentiment of the following text as either "
              "'Positive' or 'Negative'.\n")
    if examples:
        prompt += "\n"
        if one:
            prompt += "Example:\n"
        prompt += "".join(f"Text: {t}\nSentiment: {l}\n\n"
                          for t, l in examples)
    prompt += f"Text: {text}\nSentiment:"
    payload = {"model": MODEL, "messages": [{"role": "user",
               "content": prompt}], "temperature": 0.3, "max_tokens": 12}
    req = urllib.request.Request(URL, json.dumps(payload).encode(),
                                  {"Content-Type": "application/json"})
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=60) as response:
        data = json.load(response)
    elapsed = time.perf_counter() - start
    prediction = data["choices"][0]["message"]["content"].strip()
    u = data["usage"]
    return prediction, elapsed, u["prompt_tokens"], u["completion_tokens"]

def zero_shot_classify(text):
    return classify(text)

def one_shot_classify(text):
    return classify(text, [one_example], one=True)

def few_shot_classify(text):
    return classify(text, few_examples)

def evaluate():
    results, summaries = [], []
    for name, fn in [("Zero-shot", zero_shot_classify),
                     ("One-shot", one_shot_classify),
                     ("Few-shot", few_shot_classify)]:
        for i, row in df.iterrows():
            for repeat in (1, 2):
                pred, elapsed, inp, out = fn(row.text)
                results.append(dict(strategy=name, case=i+1, repeat=repeat,
                    text=row.text, true_label=row.true_label,
                    predicted_label=pred, seconds=round(elapsed, 3),
                    input_tokens=inp, output_tokens=out,
                    correct=pred.casefold()==row.true_label.casefold()))
        table = pd.DataFrame(results)
        t = table[table.strategy == name]
        consistent = t.groupby("case").predicted_label.apply(
            lambda x: x.str.casefold().nunique() == 1).mean()
        summaries.append(dict(strategy=name, accuracy=t.correct.mean(),
            consistency=consistent, input_tokens=int(t.input_tokens.sum()),
            output_tokens=int(t.output_tokens.sum()),
            mean_seconds=round(t.seconds.mean(), 3)))
    return pd.DataFrame(results), pd.DataFrame(summaries)

if __name__ == "__main__":
    results, summary = evaluate()
    out = Path(__file__).resolve().parent
    results.to_csv(out/"predictions.csv", index=False)
    summary.to_csv(out/"summary.csv", index=False)
    print("Model:", MODEL, "| manual dataset, 8 cases x 2 repetitions")
    print("Dataset:", df.to_string(index=False), sep="\n")
    for name, table in results.groupby("strategy", sort=False):
        print("\n", name)
        print(table[["case","repeat","true_label","predicted_label",
                     "seconds","input_tokens","output_tokens"]].to_string(index=False))
    print("\nSummary (accuracy and consistency are fractions):")
    print(summary.to_string(index=False))
    print("\nManual uses binary prompts although case 5 is Neutral.")
    print("Few-shot examples overlap cases 1, 2 and 4; not a held-out evaluation.")
