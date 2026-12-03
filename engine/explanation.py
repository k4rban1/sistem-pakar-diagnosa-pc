"""Fasilitas penjelasan: ubah hasil inferensi menjadi teks yang mudah dibaca."""
from .knowledge_base import KnowledgeBase
from .inference_engine import InferenceResult


def certainty_label(cf: float) -> str:
    """Terjemahkan nilai CF ke kata (interpretasi tingkat kepastian)."""
    if cf >= 0.8:
        return "Sangat tinggi"
    if cf >= 0.6:
        return "Tinggi"
    if cf >= 0.4:
        return "Sedang"
    return "Rendah"


def format_explanation(result: InferenceResult, kb: KnowledgeBase) -> str:
    """Susun laporan: ranking diagnosis, fakta, aturan aktif, dan perhitungan CF."""
    if not result.diagnoses:
        return ("Tidak ada aturan yang cocok dengan gejala yang dipilih.\n"
                "Coba pilih gejala lain atau konsultasikan ke teknisi.")

    lines = ["=== HASIL DIAGNOSIS (urut tingkat kepastian) ==="]
    for rank, diag in enumerate(result.diagnoses, start=1):
        name = kb.diagnoses[diag.diagnosis_id]["name"]
        lines.append(f"{rank}. {name} ({diag.diagnosis_id}) - CF {diag.cf:.4f} "
                     f"= {diag.cf * 100:.2f}% [{certainty_label(diag.cf)}]")

    top = result.diagnoses[0]
    info = kb.diagnoses[top.diagnosis_id]
    lines += ["", f"=== PENJELASAN DIAGNOSIS UTAMA: {info['name']} ===",
              "Fakta yang terpenuhi:"]
    used = sorted({p for r in top.fired_rules for p in r.premises})
    for symptom_id in used:
        lines.append(f"  - {symptom_id}: {kb.symptoms[symptom_id]} (CF user {result.facts[symptom_id]})")

    lines.append("Aturan yang aktif (fired rules):")
    for r in top.fired_rules:
        lines.append(f"  - {r.rule_id}: IF {' AND '.join(r.premises)} THEN {r.conclusion}")
        lines.append(f"      CF premis = min -> {r.premise_cf}; CF = {r.premise_cf} x {r.rule_cf} = {r.result_cf}")

    if top.combine_steps:
        lines.append("Penggabungan CF:")
        for old, new, combined in top.combine_steps:
            lines.append(f"  - {old} + {new} x (1 - {old}) = {combined}")

    lines += ["", f"Saran penanganan: {info['solution']}"]
    return "\n".join(lines)
