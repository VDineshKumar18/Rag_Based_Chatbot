"""Runs test_questions.csv and writes test_report.md.  Usage: python evaluate.py [groq|ollama]"""
import re
import sys
import pandas as pd
from rag_core import load_dataset, RAGIndex, answer_question, REFUSAL

provider = sys.argv[1] if len(sys.argv) > 1 else "groq"
rag = RAGIndex(load_dataset("data/college_faq.csv"))
tests = pd.read_csv("test_questions.csv").fillna("")

rows, passed = [], 0
for _, t in tests.iterrows():
    res = answer_question(t["question"], rag, provider=provider)
    ans = res["answer"].replace("\n", " ")
    if t["expected_answer"] == "REFUSAL":
        ok = REFUSAL in ans
    else:
        # ignore all whitespace (the model sometimes writes "75 %" or uses non-breaking spaces)
        norm = lambda x: re.sub(r"\s+", "", str(x)).lower()
        ok = norm(t["expected_keywords"]) in norm(ans) and REFUSAL not in ans
    passed += ok
    top = f"{res['sources'][0]['score']:.2f}" if res["sources"] else "-"
    rows.append(f"| {t['type']} | {t['question']} | {t['expected_answer']} | {ans} | {top} | {'✅' if ok else '❌'} |")

report = ["# Test Report", "",
          f"Provider: `{provider}` · Passed {passed}/{len(tests)} (automatic keyword check - review manually)", "",
          "| Type | Question | Expected | Actual | Top score | Grounded & correct |",
          "|---|---|---|---|---|---|", *rows]
open("test_report.md", "w", encoding="utf-8").write("\n".join(report))
print("\n".join(report))