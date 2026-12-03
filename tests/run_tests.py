"""Jalankan skenario uji dan cetak tabel Markdown.

Pemakaian (dari root proyek): python -m tests.run_tests
"""
import json
import sys
from pathlib import Path

from engine.inference_engine import InferenceEngine
from engine.knowledge_base import load_knowledge_base

CASES_PATH = Path(__file__).resolve().parent / "test_cases.json"


def main() -> int:
    kb = load_knowledge_base()
    engine = InferenceEngine(kb)
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))

    print("| ID | Skenario | Input (gejala: CF) | Diharapkan | Keluaran Aplikasi | Status |")
    print("|----|----------|--------------------|------------|-------------------|--------|")
    failed = 0
    for case in cases:
        result = engine.infer(case["input"])
        top = result.diagnoses[0] if result.diagnoses else None
        actual_id = top.diagnosis_id if top else None
        ok = actual_id == case["expected"]
        failed += not ok

        inp = ", ".join(f"{k}: {v}" for k, v in case["input"].items()) or "(kosong)"
        exp = case["expected"] or "Tidak ada diagnosis"
        act = f"{actual_id} (CF {top.cf:.4f})" if top else "Tidak ada diagnosis"
        print(f"| {case['id']} | {case['name']} | {inp} | {exp} | {act} | {'Sesuai' if ok else 'TIDAK SESUAI'} |")

    print(f"\n{len(cases) - failed}/{len(cases)} kasus uji sesuai.", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
