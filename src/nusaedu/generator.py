"""Clean-room NusaEdu-Bench dataset generator, programmatic proof verifier, and zero-leakage auditor."""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from typing import Any

from .domains_math_logic import build_osn_sample, build_utbk_lpu_sample, build_utbk_pm_sample
from .domains_stem_civil import build_abstention_sample, build_cpns_sample, build_skm_sample
from .solver import HAS_SYMPY, verify_sample_proof

ALL_DOMAINS: tuple[str, ...] = (
    "utbk_penalaran_matematika",
    "utbk_literasi_penalaran_umum",
    "cpns_tiu_twk_tkp",
    "sains_kurikulum_merdeka",
    "olimpiade_osn_logika",
    "pedagogi_abstention",
)

SPLIT_COUNTS_TARGET: dict[str, int] = {
    "train": 300,       # 300 x 6 = 1,800
    "validation": 30,   # 30 x 6 = 180
    "test": 60,         # 60 x 6 = 360
}

SYSTEM_PROMPT = (
    "Anda adalah NusaEdu-8B, asisten penalaran edukatif berbahasa Indonesia untuk UTBK-SNBT, CPNS/PPPK, "
    "Kurikulum Merdeka STEM, Olimpiade OSN, dan pedagogi terverifikasi. Bernalarlah secara runtut dalam "
    "Bahasa Indonesia di dalam blok <think>...</think>, sajikan Pembahasan langkah demi langkah, dan akhiri "
    "dengan baris persis berformat: Jawaban Akhir: <jawaban>. Apabila premis soal kurang atau kontradiktif, "
    "jelaskan celahnya dan jawab 'Jawaban Akhir: TIDAK DAPAT DITENTUKAN' tanpa menebak."
)

_BUILDERS = {
    "utbk_penalaran_matematika": build_utbk_pm_sample,
    "utbk_literasi_penalaran_umum": build_utbk_lpu_sample,
    "cpns_tiu_twk_tkp": build_cpns_sample,
    "sains_kurikulum_merdeka": build_skm_sample,
    "olimpiade_osn_logika": build_osn_sample,
    "pedagogi_abstention": build_abstention_sample,
}


def normalize_for_hash(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def prompt_sha256(text: str) -> str:
    return hashlib.sha256(normalize_for_hash(text).encode("utf-8")).hexdigest()


def word_ngrams(text: str, n: int = 6) -> set[tuple[str, ...]]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def generate_nusaedu_bench(base_seed: int = 20261209) -> dict[str, list[dict[str, Any]]]:
    """Generate clean-room disjoint train (1800), validation (180), and test (360) splits."""
    rng = random.Random(base_seed)
    splits: dict[str, list[dict[str, Any]]] = {"train": [], "validation": [], "test": []}
    seen_hashes: set[str] = set()

    for split_name, per_domain in SPLIT_COUNTS_TARGET.items():
        rows: list[dict[str, Any]] = []
        for domain in ALL_DOMAINS:
            builder = _BUILDERS[domain]
            for d_idx in range(per_domain):
                sample = None
                for attempt in range(40):
                    cand = builder(split_name, d_idx + attempt * 7, rng)
                    h = prompt_sha256(cand["question"])
                    if h not in seen_hashes:
                        seen_hashes.add(h)
                        sample = cand
                        sample["prompt_hash"] = h
                        break
                if sample is None:
                    # Fallback with deterministic index note only if all permutations collided
                    cand = builder(split_name, d_idx, rng)
                    cand["question"] = f"[Paket {split_name[:3].upper()}-{d_idx + 1}] " + cand["question"]
                    cand["prompt_hash"] = prompt_sha256(cand["question"])
                    seen_hashes.add(cand["prompt_hash"])
                    sample = cand

                assert verify_sample_proof(sample), f"Proof failed for {domain}/{split_name}/{d_idx}"
                sample_id = f"nusaedu_{split_name}_{domain}_{d_idx:04d}"
                row = {
                    "id": sample_id,
                    "split": split_name,
                    "domain": domain,
                    "archetype": sample["archetype"],
                    "entities": sample["entities"],
                    "question": sample["question"],
                    "answer_type": sample["answer_type"],
                    "gold_answer": sample["gold_answer"],
                    "rubric_keywords": sample["rubric_keywords"],
                    "response": sample["response"],
                    "prompt_hash": sample["prompt_hash"],
                    "proof_spec": sample["proof_spec"],
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": sample["question"]},
                        {"role": "assistant", "content": sample["response"]},
                    ],
                }
                rows.append(row)
        splits[split_name] = rows
    return splits


def audit_dataset_splits(splits: dict[str, list[dict[str, Any]]], ngram_n: int = 6) -> dict[str, Any]:
    """Run exhaustive zero-leakage, hash uniqueness, n-gram, entity, and proof audits."""
    split_counts: dict[str, int] = {}
    domain_counts: dict[str, dict[str, int]] = {}
    hashes_by_split: dict[str, set[str]] = {}
    archetypes_by_split: dict[str, set[str]] = {}
    entities_by_split: dict[str, set[str]] = {}
    ngrams_by_split: dict[str, set[tuple[str, ...]]] = {}

    proof_verified = 0
    total_samples = 0

    for split_name, rows in splits.items():
        split_counts[split_name] = len(rows)
        domain_counts[split_name] = dict(sorted(Counter(r["domain"] for r in rows).items()))
        hashes_by_split[split_name] = set()
        archetypes_by_split[split_name] = set()
        entities_by_split[split_name] = set()
        ngrams_by_split[split_name] = set()

        for row in rows:
            total_samples += 1
            assert verify_sample_proof(row), f"Proof verification failed on {row['id']}"
            proof_verified += 1
            hashes_by_split[split_name].add(row["prompt_hash"])
            archetypes_by_split[split_name].add(row["archetype"])
            for ent in row.get("entities", []):
                entities_by_split[split_name].add(str(ent))
            ngrams_by_split[split_name].update(word_ngrams(row["question"], n=ngram_n))

    pairs = [("train", "validation"), ("train", "test"), ("validation", "test")]
    hash_overlaps: dict[str, int] = {}
    archetype_overlaps: dict[str, int] = {}
    entity_overlaps: dict[str, int] = {}
    ngram_overlaps: dict[str, int] = {}
    sample_shared_ngrams: dict[str, list[str]] = {}

    for a, b in pairs:
        key = f"{a}_vs_{b}"
        hash_overlaps[key] = len(hashes_by_split[a] & hashes_by_split[b])
        archetype_overlaps[key] = len(archetypes_by_split[a] & archetypes_by_split[b])
        entity_overlaps[key] = len(entities_by_split[a] & entities_by_split[b])
        shared_ng = ngrams_by_split[a] & ngrams_by_split[b]
        ngram_overlaps[key] = len(shared_ng)
        if shared_ng:
            sample_shared_ngrams[key] = [" ".join(ng) for ng in sorted(shared_ng)[:10]]

    unique_prompt_hashes = len(set().union(*hashes_by_split.values()))
    return {
        "total_samples": total_samples,
        "unique_prompt_hashes": unique_prompt_hashes,
        "proof_verified_count": proof_verified,
        "sympy_active": HAS_SYMPY,
        "split_counts": split_counts,
        "domain_counts_per_split": domain_counts,
        "cross_split_prompt_hash_overlap": hash_overlaps,
        "cross_split_archetype_overlap": archetype_overlaps,
        "cross_split_entity_overlap": entity_overlaps,
        f"cross_split_word_{ngram_n}gram_overlap": ngram_overlaps,
        f"sample_shared_{ngram_n}grams": sample_shared_ngrams,
    }


def build_showcase_manifest(splits: dict[str, list[dict[str, Any]]], per_domain: int = 2) -> list[dict[str, Any]]:
    """Select representative unseen test cases across all 6 domains for the Space Playground."""
    test_rows = splits["test"]
    by_domain: dict[str, list[dict[str, Any]]] = {d: [] for d in ALL_DOMAINS}
    for row in test_rows:
        by_domain[row["domain"]].append(row)

    manifest: list[dict[str, Any]] = []
    for domain in ALL_DOMAINS:
        candidates = by_domain[domain]
        # Pick distinct archetypes when possible
        picked: list[dict[str, Any]] = []
        seen_arch: set[str] = set()
        for c in candidates:
            if c["archetype"] not in seen_arch:
                picked.append(c)
                seen_arch.add(c["archetype"])
                if len(picked) == per_domain:
                    break
        for c in picked:
            manifest.append(
                {
                    "id": c["id"],
                    "domain": c["domain"],
                    "archetype": c["archetype"],
                    "question": c["question"],
                    "answer_type": c["answer_type"],
                    "gold_answer": c["gold_answer"],
                    "rubric_keywords": c["rubric_keywords"],
                    "gold_response": c["response"],
                }
            )
    return manifest
