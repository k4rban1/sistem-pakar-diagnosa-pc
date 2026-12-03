"""Antarmuka CLI sistem pakar diagnosis kerusakan PC.

Jalankan dari folder root proyek:
    python -m app.main                       # mode interaktif
    python -m app.main --facts contoh.json   # mode berkas ({"G01": 0..1})
    python -m app.main --list                # tampilkan daftar gejala
"""
import argparse
import json
import sys

from engine.explanation import format_explanation
from engine.inference_engine import InferenceEngine
from engine.knowledge_base import DEFAULT_KB_PATH, KnowledgeBaseError, load_knowledge_base


def ask_user(kb) -> dict:
    """Tanyakan tiap gejala; input kosong dianggap 0 (Tidak); input salah diulang."""
    print("\nPilih tingkat keyakinan untuk tiap gejala:")
    for key, level in kb.levels.items():
        print(f"  {key} = {level['label']}")
    print("(Tekan Enter untuk melewati = 0)\n")

    facts = {}
    for symptom_id, text in kb.symptoms.items():
        while True:
            answer = input(f"[{symptom_id}] {text}\n  Keyakinan (0-{len(kb.levels) - 1}): ").strip()
            if answer == "":
                answer = "0"
            if answer in kb.levels:
                facts[symptom_id] = kb.levels[answer]["cf"]
                break
            print("  ! Pilihan tidak valid, coba lagi.")
    return facts


def main() -> int:
    parser = argparse.ArgumentParser(description="Sistem Pakar Diagnosis Kerusakan PC")
    parser.add_argument("--kb", default=str(DEFAULT_KB_PATH), help="path file basis pengetahuan")
    parser.add_argument("--facts", help="file JSON berisi {id_gejala: cf_user}")
    parser.add_argument("--list", action="store_true", help="tampilkan daftar gejala lalu keluar")
    args = parser.parse_args()

    try:
        kb = load_knowledge_base(args.kb)
    except KnowledgeBaseError as err:
        print(f"Gagal memuat basis pengetahuan: {err}")
        return 1

    if args.list:
        for symptom_id, text in kb.symptoms.items():
            print(f"{symptom_id}: {text}")
        return 0

    print(f"=== {kb.title} ===")
    try:
        if args.facts:
            with open(args.facts, encoding="utf-8") as f:
                facts = json.load(f)
        else:
            facts = ask_user(kb)
        result = InferenceEngine(kb).infer(facts)
    except (OSError, json.JSONDecodeError, ValueError) as err:
        print(f"Input tidak dapat diproses: {err}")
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan oleh pengguna.")
        return 130

    print("\n" + format_explanation(result, kb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
