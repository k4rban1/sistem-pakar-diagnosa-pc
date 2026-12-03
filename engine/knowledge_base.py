"""Pemuat & validator basis pengetahuan (knowledge base) dari file JSON."""
import json
from dataclasses import dataclass
from pathlib import Path

DEFAULT_KB_PATH = Path(__file__).resolve().parent.parent / "knowledge_base" / "rules.json"


class KnowledgeBaseError(Exception):
    """Dilempar jika file basis pengetahuan tidak ada atau tidak konsisten."""


@dataclass(frozen=True)
class Rule:
    id: str
    premises: tuple   # daftar ID gejala (dihubungkan dengan AND)
    conclusion: str   # ID diagnosis
    cf: float         # Certainty Factor dari pakar (0 < cf <= 1)


@dataclass
class KnowledgeBase:
    title: str
    sources: list
    levels: dict      # pilihan tingkat keyakinan pengguna {"0": {"label","cf"}}
    symptoms: dict    # {"G01": "deskripsi"}
    diagnoses: dict   # {"K01": {"name","solution"}}
    rules: list       # list[Rule]


def load_knowledge_base(path=DEFAULT_KB_PATH) -> KnowledgeBase:
    """Baca file JSON lalu validasi konsistensinya."""
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
    except FileNotFoundError:
        raise KnowledgeBaseError(f"File basis pengetahuan tidak ditemukan: {path}")
    except json.JSONDecodeError as err:
        raise KnowledgeBaseError(f"Format JSON tidak valid: {err}")

    try:
        rules = [Rule(r["id"], tuple(r["if"]), r["then"], float(r["cf"])) for r in raw["rules"]]
        kb = KnowledgeBase(raw["title"], raw.get("sources", []), raw["confidence_levels"],
                           raw["symptoms"], raw["diagnoses"], rules)
    except KeyError as err:
        raise KnowledgeBaseError(f"Field wajib hilang pada basis pengetahuan: {err}")

    _validate(kb)
    return kb


def _validate(kb: KnowledgeBase) -> None:
    """Cek ID unik, referensi valid, nilai CF valid, dan tidak ada aturan duplikat."""
    seen_ids, seen_signatures = set(), set()
    for rule in kb.rules:
        if rule.id in seen_ids:
            raise KnowledgeBaseError(f"ID aturan duplikat: {rule.id}")
        seen_ids.add(rule.id)

        if not rule.premises:
            raise KnowledgeBaseError(f"{rule.id}: bagian IF tidak boleh kosong")
        for symptom_id in rule.premises:
            if symptom_id not in kb.symptoms:
                raise KnowledgeBaseError(f"{rule.id}: gejala tidak dikenal '{symptom_id}'")
        if rule.conclusion not in kb.diagnoses:
            raise KnowledgeBaseError(f"{rule.id}: diagnosis tidak dikenal '{rule.conclusion}'")
        if not 0 < rule.cf <= 1:
            raise KnowledgeBaseError(f"{rule.id}: CF harus di antara 0 (eksklusif) dan 1")

        signature = (frozenset(rule.premises), rule.conclusion)
        if signature in seen_signatures:
            raise KnowledgeBaseError(f"{rule.id}: duplikat dengan aturan lain (IF & THEN sama)")
        seen_signatures.add(signature)
