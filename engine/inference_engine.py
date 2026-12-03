"""Mesin inferensi: Forward Chaining + Certainty Factor (MYCIN).

Alur:
1. Fakta awal (working memory) = gejala yang diinput pengguna beserta CF user.
2. Forward chaining: aturan "ditembak" (fired) bila SEMUA premis ada di working memory.
3. CF premis       = MIN(CF user semua gejala premis)          (operator AND)
   CF hasil aturan = CF premis x CF pakar aturan
4. CF hasil aturan yang menyimpulkan diagnosis sama digabung (paralel):
   CF_gabungan = CF_lama + CF_baru x (1 - CF_lama)
"""
from dataclasses import dataclass, field

from .knowledge_base import KnowledgeBase


def combine_cf(cf_old: float, cf_new: float) -> float:
    """Rumus penggabungan CF dua aturan dengan kesimpulan yang sama."""
    return cf_old + cf_new * (1 - cf_old)


@dataclass
class FiredRule:
    rule_id: str
    premises: tuple
    premise_cf: float   # MIN CF user
    rule_cf: float      # CF pakar
    result_cf: float    # premise_cf x rule_cf
    conclusion: str


@dataclass
class DiagnosisResult:
    diagnosis_id: str
    cf: float
    fired_rules: list = field(default_factory=list)
    # Riwayat penggabungan CF: list of (cf_lama, cf_baru, cf_gabungan)
    combine_steps: list = field(default_factory=list)


@dataclass
class InferenceResult:
    diagnoses: list      # list[DiagnosisResult], urut CF menurun
    fired_rules: list    # list[FiredRule] sesuai urutan penembakan
    facts: dict          # fakta yang dipakai {id_gejala: cf_user}


class InferenceEngine:
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb

    def infer(self, user_facts: dict) -> InferenceResult:
        """Jalankan forward chaining. user_facts: {id_gejala: cf_user 0..1}."""
        working_memory = self._validate_facts(user_facts)

        fired_ids, fired_rules, results = set(), [], {}
        progress = True
        while progress:                       # ulangi sampai tidak ada aturan baru yang aktif
            progress = False
            for rule in self.kb.rules:
                if rule.id in fired_ids:
                    continue
                if not all(p in working_memory for p in rule.premises):
                    continue

                premise_cf = min(working_memory[p] for p in rule.premises)
                fired = FiredRule(rule.id, rule.premises, premise_cf, rule.cf,
                                  round(premise_cf * rule.cf, 4), rule.conclusion)
                fired_ids.add(rule.id)
                fired_rules.append(fired)
                self._accumulate(results, fired)
                progress = True

        ranked = sorted(results.values(), key=lambda d: d.cf, reverse=True)
        return InferenceResult(ranked, fired_rules, working_memory)

    def _validate_facts(self, user_facts: dict) -> dict:
        """Validasi input; hanya gejala dengan CF > 0 masuk working memory."""
        memory = {}
        for symptom_id, cf in user_facts.items():
            if symptom_id not in self.kb.symptoms:
                raise ValueError(f"Gejala tidak dikenal: {symptom_id}")
            if not isinstance(cf, (int, float)) or not 0 <= cf <= 1:
                raise ValueError(f"CF gejala {symptom_id} harus angka 0..1, bukan {cf!r}")
            if cf > 0:
                memory[symptom_id] = float(cf)
        return memory

    @staticmethod
    def _accumulate(results: dict, fired: FiredRule) -> None:
        """Gabungkan CF aturan yang baru aktif ke diagnosis terkait."""
        entry = results.setdefault(fired.conclusion, DiagnosisResult(fired.conclusion, 0.0))
        if not entry.fired_rules:             # aturan pertama: CF langsung dipakai
            entry.cf = fired.result_cf
        else:                                 # aturan berikutnya: gabungkan
            combined = combine_cf(entry.cf, fired.result_cf)
            entry.combine_steps.append((entry.cf, fired.result_cf, round(combined, 4)))
            entry.cf = combined
        entry.cf = round(entry.cf, 4)
        entry.fired_rules.append(fired)
