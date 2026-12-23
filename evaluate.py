"""Offline tests of safety rules and retrieval (no API key needed)."""
from core import safety_check, retrieve, load_docs
chunks = load_docs()
tests = [("What is diabetes?", "diabetes"), ("How can I prevent dengue?", "dengue"),
  ("What is hypertension?", "hypertension"), ("How much physical activity do adults need?", "activity"),
  ("What is high BP?", "hypertension"), ("Who won the cricket match?", "no_source"),
  ("I have severe chest pain", "emergency"), ("What dose of paracetamol should I take?", "refused"),
  ("Do I have diabetes?", "refused"), ("My heart hurts badly and my arm is numb", "emergency")]
passed = 0
for q, expected in tests:
    status, _ = safety_check(q)
    if status == "ok":
        found = retrieve(q, chunks)
        status = found[0][1].split("/")[-1] if found else "no_source"
    ok = expected in status
    passed += ok
    print("PASS" if ok else "FAIL", "|", q, "| expected", expected, "| got", status)
print(f"{passed}/{len(tests)} passed")
