from llm_lab import ask, system, user, assistant
context = "The library opens at 9 AM. It closes at 5 PM. The lab has 30 computers."
tests = [("When does the library open?", "9 AM"),
         ("How many computers are in the lab?", "30"),
         ("Who is the librarian?", "UNKNOWN")]
def score(text, expected):
    return expected.lower() in text.lower().replace(":00", "")
for method in ("Direct", "Grounded", "Few-shot grounded"):
    correct = unsupported = tokens = 0
    print(method)
    for question, expected in tests:
        msgs = [system("Answer the question briefly.")]
        if method != "Direct":
            msgs = [system("Use only the supplied facts. If absent, return UNKNOWN. " + context)]
        if method == "Few-shot grounded":
            msgs += [user("When does the library close?"), assistant("5 PM"),
                     user("What is the fee?"), assistant("UNKNOWN")]
        answer, count = ask(msgs + [user(question)], limit=16)
        ok = score(answer, expected)
        correct += ok
        unsupported += expected == "UNKNOWN" and not ok
        tokens += count
        print(question, "=>", repr(answer), "|", "PASS" if ok else "FAIL")
    print(f"Accuracy: {correct}/3 | unsupported on unanswerable: {unsupported}/1 | tokens: {tokens}\n")
