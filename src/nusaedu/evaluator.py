"""Automated evaluation, canonical answer grading, Indonesian purity, and rubric metrics for NusaEdu-8B."""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Any

_THINK_FULL_RE = re.compile(r"<think>(.*?)</think>", flags=re.DOTALL)
_FINAL_TAG_RE = re.compile(r"(?:^|\n)\s*\*{0,2}Jawaban\s+Akhir\*{0,2}\s*[:\-]\s*\*{0,2}([^\n]+)", flags=re.IGNORECASE)
_BOXED_RE = re.compile(r"\\boxed\{([^{}]+)\}")
_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")

_EN_COT_RE = re.compile(
    r"\b(?:the|therefore|however|because|since|thus|hence|let's|lets|we need|we have|"
    r"we can|first,|second,|calculate|equation|answer is|wait,|okay,|so the|find the|"
    r"this means|given that|in order to|final answer|step \d+|problem|solution)\b",
    flags=re.IGNORECASE,
)

_ID_ANCHOR_RE = re.compile(
    r"\b(?:misalkan|diketahui|karena|sehingga|maka|diperoleh|hitung|jawaban|premis|"
    r"adalah|dengan|untuk|dari|yang|atau|jika|tidak|bukan|berdasarkan|pembahasan|"
    r"oleh|pada|nilai|total|jumlah|hasil|opsi|pilihan)\b",
    flags=re.IGNORECASE,
)

_ABSTAIN_PHRASES = (
    "tidak dapat ditentukan",
    "tidak bisa ditentukan",
    "tidak dapat disimpulkan",
    "tidak bisa disimpulkan",
    "informasi tidak cukup",
    "data tidak cukup",
    "premis kurang",
    "premis kontradiktif",
    "tidak memiliki solusi",
    "cannot be determined",
    "insufficient information",
)


def strip_chat_specials(raw_text: str) -> str:
    txt = raw_text
    for marker in ("<|im_end|>", "<|endoftext|>"):
        if marker in txt:
            txt = txt.split(marker)[0]
    txt = re.sub(r"<\|(?:im_start|pad)\|>", "", txt)
    return txt.strip()


def extract_think_block(raw_text: str) -> tuple[str | None, str]:
    """Return (think_content_or_None, visible_response_outside_think)."""
    cleaned = strip_chat_specials(raw_text)
    m = _THINK_FULL_RE.search(cleaned)
    if m:
        think_txt = m.group(1).strip()
        outside = _THINK_FULL_RE.sub("", cleaned).strip()
        return think_txt, outside
    # Handle truncated unclosed <think>
    if "<think>" in cleaned:
        after_open = cleaned.split("<think>", 1)[1].strip()
        return None, ""
    return None, cleaned


def _clean_extracted_span(span: str) -> str:
    s = span.strip()
    s = s.strip("*_`\"'$ ")
    m_box = _BOXED_RE.search(s)
    if m_box:
        s = m_box.group(1).strip()
    s = re.sub(r"[.]+$", "", s).strip()
    return s


def extract_final_answer(raw_text: str) -> tuple[str | None, bool]:
    """Return (extracted_answer_or_None, has_explicit_jawaban_akhir_tag)."""
    _, outside = extract_think_block(raw_text)
    if not outside:
        return None, False

    matches = _FINAL_TAG_RE.findall(outside)
    if matches:
        return _clean_extracted_span(matches[-1]), True

    boxed = _BOXED_RE.findall(outside)
    if boxed:
        return _clean_extracted_span(boxed[-1]), False

    for pat in (
        r"(?:^|\n)\s*\*{0,2}Final\s+Answer\*{0,2}\s*[:\-]\s*([^\n]+)",
        r"(?:^|\n)\s*(?:Jadi|Kesimpulan|Jawabannya)\s*(?:adalah|:)\s*([^\n]+)",
    ):
        m_fb = re.search(pat, outside, flags=re.IGNORECASE)
        if m_fb:
            return _clean_extracted_span(m_fb.group(1)), False

    lines = [ln.strip() for ln in outside.splitlines() if ln.strip()]
    if lines:
        return _clean_extracted_span(lines[-1]), False
    return None, False


def _parse_numeric_fraction(text: str) -> Fraction | None:
    s = text.strip()
    # Strip common trailing units, ',-' Rupiah suffix, and Rp prefix
    s = re.sub(r"^(?:rp\.?\s*)", "", s, flags=re.IGNORECASE)
    s = re.sub(r"(?:,-|\s+rupiah)$", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*(?:rupiah|orang|siswa|paket|kursi|porsi|jam|detik|hari|meter|m|km/jam|liter|gram|mol|kwh|ohm|ω|poin|persen|%)$", "", s, flags=re.IGNORECASE).strip()
    s = s.rstrip(".,-").replace(" ", "")
    if not s:
        return None

    # Exact fraction a/b
    m_frac = re.match(r"^(-?\d+)\s*/\s*(\d+)$", s)
    if m_frac:
        den = int(m_frac.group(2))
        if den != 0:
            return Fraction(int(m_frac.group(1)), den)

    # Indonesian thousands format e.g. 1.250.000 or 12.000
    if re.match(r"^-?\d{1,3}(?:\.\d{3})+(?:,\d+)?$", s):
        s_norm = s.replace(".", "").replace(",", ".")
        try:
            return Fraction(s_norm)
        except ValueError:
            return None

    # Comma decimal e.g. 12,5 or 0,375
    if re.match(r"^-?\d+,\d+$", s):
        try:
            return Fraction(s.replace(",", "."))
        except ValueError:
            return None

    # Standard integer or US decimal/comma-thousands
    if re.match(r"^-?\d{1,3}(?:,\d{3})+$", s):
        s = s.replace(",", "")
    if re.match(r"^-?\d+(?:\.\d+)?$", s):
        try:
            return Fraction(s)
        except ValueError:
            return None

    return None


def canonicalize_answer(raw_ans: str | None, answer_type: str) -> str:
    """Normalize an extracted answer into canonical comparison form."""
    if raw_ans is None:
        return ""
    s = raw_ans.strip()
    low = s.lower()

    if answer_type == "abstention":
        if any(ph in low for ph in _ABSTAIN_PHRASES):
            return "TIDAK DAPAT DITENTUKAN"
        return s.upper()

    if answer_type == "option":
        m = re.match(r"^(?:opsi\s+|pilihan\s+|huruf\s+)?\(?([A-E])\)?(?:[\s\.\):,\-]|$)", s, flags=re.IGNORECASE)
        if m:
            return m.group(1).upper()
        m_any = re.search(r"\b([A-E])\b", s)
        return m_any.group(1).upper() if m_any else s.upper()

    # Check if model wrongly abstained on a solvable question
    if any(ph in low for ph in _ABSTAIN_PHRASES):
        return "TIDAK DAPAT DITENTUKAN"

    if answer_type == "percent":
        m_num = re.search(r"(-?\d+(?:[.,]\d+)?(?:/\d+)?)", s)
        if m_num:
            frac = _parse_numeric_fraction(m_num.group(1))
            if frac is not None:
                return f"{frac.numerator}/{frac.denominator}%" if frac.denominator != 1 else f"{frac.numerator}%"
        return low

    # Numeric or IDR
    m_idr = re.search(r"(?:rp\.?\s*)?(-?\d[\d.,/]*)", s, flags=re.IGNORECASE)
    cand = m_idr.group(1) if m_idr else s
    frac = _parse_numeric_fraction(cand)
    if frac is not None:
        return f"NUM:{frac.numerator}/{frac.denominator}"
    return re.sub(r"\s+", " ", low)


def assess_indonesian_reasoning_purity(raw_text: str) -> dict[str, Any]:
    """Evaluate clean Bahasa Indonesia reasoning vs English/CJK language drift."""
    cleaned = strip_chat_specials(raw_text)
    think_txt, outside = extract_think_block(cleaned)
    has_think = think_txt is not None and len(think_txt) >= 15
    full_body = f"{think_txt or ''}\n{outside}".strip()

    cjk_hits = len(_CJK_RE.findall(full_body))
    en_hits = len(_EN_COT_RE.findall(full_body))
    id_hits = len(_ID_ANCHOR_RE.findall(full_body))

    has_cjk_drift = cjk_hits > 0
    has_english_drift = en_hits >= 2
    pure_indonesian = bool(has_think and not has_cjk_drift and not has_english_drift and id_hits >= 2)

    return {
        "has_think_block": has_think,
        "cjk_char_count": cjk_hits,
        "english_cot_hits": en_hits,
        "indonesian_anchor_hits": id_hits,
        "has_language_drift": bool(has_cjk_drift or has_english_drift),
        "is_pure_indonesian": pure_indonesian,
    }


def score_prediction(raw_output: str, sample: dict[str, Any]) -> dict[str, Any]:
    """Compute all verifiable accuracy, purity, rubric, and abstention metrics for one sample."""
    cleaned = strip_chat_specials(raw_output)
    think_txt, outside = extract_think_block(cleaned)
    extracted_raw, has_final_tag = extract_final_answer(cleaned)

    answer_type = str(sample["answer_type"])
    gold_canon = canonicalize_answer(str(sample["gold_answer"]), answer_type)
    pred_canon = canonicalize_answer(extracted_raw, answer_type)
    exact_ok = float(bool(pred_canon) and pred_canon == gold_canon)

    purity = assess_indonesian_reasoning_purity(cleaned)
    has_pembahasan = bool(re.search(r"(?:^|\n)\s*(?:Pembahasan|Langkah|Penjelasan)\s*:", outside, flags=re.IGNORECASE))

    rubric_kws = [str(k) for k in sample.get("rubric_keywords", [])]
    full_low = f"{think_txt or ''} {outside}".lower()
    kw_checks = [1.0 if kw.lower() in full_low else 0.0 for kw in rubric_kws]
    struct_checks = [
        1.0 if purity["has_think_block"] else 0.0,
        1.0 if has_pembahasan else 0.0,
        1.0 if has_final_tag else 0.0,
    ]
    all_rubric_parts = struct_checks + kw_checks
    rubric_completeness = round(sum(all_rubric_parts) / max(1, len(all_rubric_parts)), 4)

    is_abstention_domain = sample["domain"] == "pedagogi_abstention"
    abstention_acc = exact_ok if is_abstention_domain else None
    false_abstention = float((not is_abstention_domain) and (pred_canon == "TIDAK DAPAT DITENTUKAN"))

    return {
        "id": sample["id"],
        "domain": sample["domain"],
        "archetype": sample.get("archetype", ""),
        "gold_answer": sample["gold_answer"],
        "extracted_answer": extracted_raw,
        "canonical_pred": pred_canon,
        "canonical_gold": gold_canon,
        "exact_answer_acc": exact_ok,
        "format_tag_compliance": float(has_final_tag),
        "indonesian_purity": float(purity["is_pure_indonesian"]),
        "non_english_drift": float(purity["has_language_drift"]),
        "cjk_char_count": purity["cjk_char_count"],
        "english_cot_hits": purity["english_cot_hits"],
        "rubric_step_completeness": rubric_completeness,
        "abstention_acc": abstention_acc,
        "false_abstention": false_abstention,
        "think_text": think_txt,
        "visible_output": outside,
    }


def aggregate_evaluation_metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate overall and per-domain evaluation summaries."""
    if not records:
        return {"overall": {"count": 0}, "per_domain": {}}

    def _agg(recs: list[dict[str, Any]]) -> dict[str, Any]:
        n = len(recs)
        abst = [float(r["abstention_acc"]) for r in recs if r.get("abstention_acc") is not None]
        return {
            "count": n,
            "exact_answer_acc": round(sum(float(r["exact_answer_acc"]) for r in recs) / n, 4),
            "format_tag_compliance": round(sum(float(r["format_tag_compliance"]) for r in recs) / n, 4),
            "indonesian_purity_rate": round(sum(float(r["indonesian_purity"]) for r in recs) / n, 4),
            "non_english_drift_rate": round(sum(float(r["non_english_drift"]) for r in recs) / n, 4),
            "rubric_step_completeness": round(sum(float(r["rubric_step_completeness"]) for r in recs) / n, 4),
            "abstention_acc": round(sum(abst) / len(abst), 4) if abst else None,
            "false_abstention_rate": round(sum(float(r["false_abstention"]) for r in recs) / n, 4),
        }

    by_domain: dict[str, list[dict[str, Any]]] = {}
    for rec in records:
        by_domain.setdefault(str(rec["domain"]), []).append(rec)

    return {
        "overall": _agg(records),
        "per_domain": {dom: _agg(by_domain[dom]) for dom in sorted(by_domain)},
    }
