# NusaEdu-8B v1.0 (`ridloabelian/nusaedu-qwen3-8b-lora`)

[![Dataset](https://img.shields.io/badge/HF%20Dataset-ridloabelian%2Fnusaedu--bench-blue)](https://huggingface.co/datasets/ridloabelian/nusaedu-bench)
[![Model LoRA](https://img.shields.io/badge/HF%20LoRA-ridloabelian%2Fnusaedu--qwen3--8b--lora-green)](https://huggingface.co/ridloabelian/nusaedu-qwen3-8b-lora)
[![Model GGUF](https://img.shields.io/badge/HF%20GGUF-ridloabelian%2Fnusaedu--qwen3--8b--gguf-teal)](https://huggingface.co/ridloabelian/nusaedu-qwen3-8b-gguf)
[![Space](https://img.shields.io/badge/HF%20Space-nusaedu--playground-orange)](https://huggingface.co/spaces/ridloabelian/nusaedu-playground)
[![License](https://img.shields.io/badge/License-Apache--2.0-lightgrey)](./LICENSE)

**NusaEdu-8B v1.0** adalah model penalaran edukatif berbahasa Indonesia di atas **`Qwen/Qwen3-8B` (`Apache-2.0`)** untuk **UTBK-SNBT, CPNS/PPPK (TIU/TWK/TKP), Kurikulum Merdeka STEM & Pajak UMKM, Olimpiade OSN, dan Pedagogi Abstention** dengan rantai `<think>...</think>` Bahasa Indonesia murni dan format terstandar `Jawaban Akhir: <jawaban>`.

## Komponen Utama

1. **Verifiable Solver & Clean-Room Corpus (`src/nusaedu/`)**
   - `2,340` soal lintas **6 domain** (`train = 1,800`, `validation = 180`, `test = 360` dengan `60` soal per domain) yang **100% diverifikasi secara programatik (`sympy` + solver eksak Python)**.
   - **Zero-Leakage Guarantee:** `0` tumpang tindih *prompt hash*, *archetype*, *entity*, dan *word 6-gram* lintas `train` / `validation` / `test`.
2. **Evaluasi Unseen Head-to-Head (`n = 360`)**
   - Membandingkan **Untuned `Qwen/Qwen3-8B`** vs **NusaEdu-8B v1.0 (`LoRA r=32, alpha=64, bf16`)** pada akurasi jawaban eksak, kemurnian penalaran Bahasa Indonesia (*non-English/CJK drift*), kelengkapan rubrik langkah demi langkah, dan akurasi *abstention* pada premis kurang/kontradiktif.
3. **Standalone GGUF & 1-Click Ollama (`deploy/Modelfile.nusaedu`)**
   - Konversi `llama.cpp` `b13097` menghasilkan bobot tergabung `nusaedu-qwen3-8b-v1-Q4_K_M.gguf` dan adapter `nusaedu-qwen3-8b-v1-lora-f16.gguf`.

## Quickstart Lokal (Ollama 1-Click)

```bash
ollama run hf.co/ridloabelian/nusaedu-qwen3-8b-gguf:Q4_K_M
```

Atau buat model lokal memakai `deploy/Modelfile.nusaedu`:

```bash
huggingface-cli download ridloabelian/nusaedu-qwen3-8b-gguf nusaedu-qwen3-8b-v1-Q4_K_M.gguf --local-dir ./deploy
ollama create nusaedu-8b -f deploy/Modelfile.nusaedu
ollama run nusaedu-8b
```

## Pengujian Lokal

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 scripts/build_dataset.py --audit-only
```
