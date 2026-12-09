#!/usr/bin/env python3
"""Publish NusaEdu-Bench (Parquet + JSONL + audit + dataset card) to Hugging Face Hub."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from huggingface_hub import HfApi

REPO_ID = "ridloabelian/nusaedu-bench"


def build_dataset_card(audit: dict) -> str:
    sc = audit["split_counts"]
    return f"""---
language:
  - id
license: apache-2.0
task_categories:
  - text-generation
  - question-answering
tags:
  - nusaedu
  - nusastack
  - indonesian
  - reasoning
  - utbk-snbt
  - cpns
  - kurikulum-merdeka
  - osn
  - sympy-verified
  - abstention
configs:
  - config_name: default
    data_files:
      - split: train
        path: data/train-*.parquet
      - split: validation
        path: data/validation-*.parquet
      - split: test
        path: data/test-*.parquet
---

# NusaEdu-Bench (`{REPO_ID}`)

**NusaEdu-Bench** adalah korpus dan tolok ukur (*benchmark*) penalaran edukatif berbahasa Indonesia yang **100% diverifikasi secara programatik (`sympy` + solver eksak Python)** di atas 6 domain pendidikan & seleksi nasional:

1. `utbk_penalaran_matematika` — Penalaran kuantitatif UTBK-SNBT (`sympy` aljabar, deret, laju, inklusi-eksklusi, geometri).
2. `utbk_literasi_penalaran_umum` — Deduksi proposisional (`modus ponens/tollens`, silogisme disjungtif, bikondisional), tabel perbandingan, & kritik perancu kausal.
3. `cpns_tiu_twk_tkp` — TIU (deret bertingkat, prima, permutasi duduk linier/melingkar), TWK (UUD 1945, Pancasila, UU No. 12 Tahun 2011), & TKP (*BerAKHLAK* rubrik skor 1–5).
4. `sains_kurikulum_merdeka` — Fisika (GLBB, kWh PLN), Kimia (molaritas, stoikiometri pembatas), Biologi (genetika Mendel, terpaut X), serta Ekonomi & Pajak UMKM Indonesia (`PP 55/2022` PPh Final 0,5% batas omzet Rp500 jt & `PMK 131/2024` PPN 11% vs 12%).
5. `olimpiade_osn_logika` — Teori bilangan modular, KPK/FPB, Teorema Sisa Cina (`CRT`), *stars & bars*, pemrograman dinamis grid, dan telusur algoritma.
6. `pedagogi_abstention` — Penjelasan pedagogis langkah demi langkah + **abstention ketat (`TIDAK DAPAT DITENTUKAN`)** pada premis kurang (*underdetermined*), matriks singular, kontradiksi himpunan/anggaran, atau sesat pikir menegaskan konsekuen.

## Statistik & Audit Nol-Kebocoran (`Zero Leakage`)

- **Total Sampel Terverifikasi Solver:** `{audit['total_samples']:,}` (`100%` lulus verifikasi `sympy`/eksak)
- **Split Disjoint:** `train = {sc['train']:,}` (`300 × 6`), `validation = {sc['validation']:,}` (`30 × 6`), `test = {sc['test']:,}` (`60 × 6`)
- **Cross-Split Prompt Hash Overlap:** `{audit['cross_split_prompt_hash_overlap']}`
- **Cross-Split Archetype Overlap:** `{audit['cross_split_archetype_overlap']}`
- **Cross-Split Entity Overlap:** `{audit['cross_split_entity_overlap']}`
- **Cross-Split Word 6-Gram Overlap:** `{audit['cross_split_word_6gram_overlap']}`

Setiap respons memakai blok `<think>...</think>` Bahasa Indonesia murni, bagian `Pembahasan:`, dan tag standar `Jawaban Akhir: <jawaban>`.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage & publish NusaEdu-Bench to Hugging Face Hub")
    parser.add_argument("--bench-dir", type=Path, default=Path("artifacts/out_nusaedu_bench"))
    parser.add_argument("--stage-dir", type=Path, default=Path("artifacts/hf_dataset_stage"))
    args = parser.parse_args()

    bench_dir = args.bench_dir.resolve()
    stage_dir = args.stage_dir.resolve()
    if not (bench_dir / "dataset_audit.json").is_file():
        raise FileNotFoundError(f"Missing dataset_audit.json in {bench_dir}")

    audit = json.loads((bench_dir / "dataset_audit.json").read_text(encoding="utf-8"))
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    (stage_dir / "data").mkdir(parents=True, exist_ok=True)

    for pq_file in (bench_dir / "data").glob("*.parquet"):
        shutil.copy2(pq_file, stage_dir / "data" / pq_file.name)
    for fn in ("dataset_audit.json", "showcase_manifest.json", "train.jsonl", "validation.jsonl", "test.jsonl"):
        src = bench_dir / fn
        if src.is_file():
            shutil.copy2(src, stage_dir / fn)

    (stage_dir / "README.md").write_text(build_dataset_card(audit), encoding="utf-8")

    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_HUB_TOKEN")
    if not token:
        # Read via huggingface_hub stored token if logged in
        from huggingface_hub import get_token

        token = get_token()
    if not token:
        raise RuntimeError("HF token missing; run inside /usr/local/bin/mcp-vault-run or login via bin/hf")

    api = HfApi(token=token)
    api.create_repo(repo_id=REPO_ID, repo_type="dataset", private=False, exist_ok=True)
    api.upload_folder(
        folder_path=str(stage_dir),
        repo_id=REPO_ID,
        repo_type="dataset",
        commit_message="Upload clean-room SymPy-verified NusaEdu-Bench (train 1800, val 180, test 360)",
    )
    print(f"[publish_dataset_hf] Uploaded https://huggingface.co/datasets/{REPO_ID}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
