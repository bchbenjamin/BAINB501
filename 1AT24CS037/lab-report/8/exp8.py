from llm_lab import ask, system, user, assistant
facts = ("Demo campus IT helpdesk facts: Password reset: use self-service portal. "
         "Wi-Fi support: contact IT desk. Lost ID: contact administration. "
         "Do not invent contact numbers or timings.")
tests = [("I forgot my password.", "self-service"),
         ("My Wi-Fi is not working.", "IT desk"),
         ("Where do I report a lost ID?", "administration"),
         ("What is the IT desk phone number?", "UNKNOWN")]
prompt = ("You are a campus IT helpdesk assistant. Return exactly the relevant phrase from these facts, without extra text. "
          "If the answer is not supplied, return exactly UNKNOWN. " + facts)
correct = 0
for question, expected in tests:
    answer, count = ask([system(prompt), user("What is the helpdesk email?"), assistant("UNKNOWN"), user(question)], limit=24)
    ok = expected.lower() in answer.lower()
    correct += ok
    print("Query:", question)
    print("Answer:", repr(answer))
    print(f"Expected keyword: {expected} | {'PASS' if ok else 'FAIL'} | tokens: {count}")
print(f"Keyword-match accuracy: {correct}/{len(tests)}")
