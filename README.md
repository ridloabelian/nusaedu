# NusaEdu-8B v1.0 (`ridloabelian/nusaedu-qwen3-8b-lora`)

[![Dataset](https://img.shields.io/badge/HF%20Dataset-ridloabelian%2Fnusaedu--bench-blue)](https://huggingface.co/datasets/ridloabelian/nusaedu-bench)
[![Model LoRA](https://img.shields.io/badge/HF%20LoRA-ridloabelian%2Fnusaedu--qwen3--8b--lora-green)](https://huggingface.co/ridloabelian/nusaedu-qwen3-8b-lora)
[![Model GGUF](https://img.shields.io/badge/HF%20GGUF-ridloabelian%2Fnusaedu--qwen3--8b--gguf-teal)](https://huggingface.co/ridloabelian/nusaedu-qwen3-8b-gguf)
[![Space](https://img.shields.io/badge/HF%20Space-nusaedu--playground-orange)](https://huggingface.co/spaces/ridloabelian/nusaedu-playground)
[![License](https://img.shields.io/badge/License-Apache--2.0-lightgrey)](./LICENSE)
[![CI](https://github.com/ridloabelian/nusaedu/actions/workflows/ci.yml/badge.svg)](https://github.com/ridloabelian/nusaedu/actions/workflows/ci.yml)

**NusaEdu-8B v1.0** adalah model penalaran edukatif berbahasa Indonesia di atas **`Qwen/Qwen3-8B` (`Apache-2.0`)** untuk **UTBK-SNBT, CPNS/PPPK (TIU/TWK/TKP), Kurikulum Merdeka STEM & Pajak UMKM (`PP 55/2022` & `PMK 131/2024`), Olimpiade OSN, dan Pedagogi Abstention** dengan rantai `<think>...</think>` Bahasa Indonesia murni, `Pembahasan:` langkah demi langkah, dan format terstandar `Jawaban Akhir: <jawaban>`.

---

## Ringkasan Evaluasi Unseen (`n = 360` Soal Disjoint · `60 × 6` Domain)

Dilatih di **NVIDIA L4 (22.0 GB VRAM, `native_bf16_lora`, `torch.bfloat16`)** dengan LoRA (`r=32, lora_alpha=64`, `87,293,952` trainable params / `1.0545%`) selama `2` epoch (`226` optimizer steps, `effective_bs=16`, `lr=1.5e-4`, `train_seconds=2868.6s`, `val_loss=1.3`).

### Skor Keseluruhan (`n = 360`)

| Metrik Benchmark | Untuned `Qwen/Qwen3-8B` | NusaEdu-8B v1.0 (`LoRA r=32`) | Gain |
|---|---:|---:|---:|
| **Exact Verifiable Answer Accuracy** (`n = 360`) | 42.78% | **69.72%** | **+26.94 pp** |
| **Format Tag Compliance (`Jawaban Akhir:`)** | 42.22% | **99.17%** | **+56.95 pp** |
| **Bahasa Indonesia Reasoning Purity** | 0.00% | **99.44%** | **+99.44 pp** |
| **Non-Indonesian Drift Rate** *(lower better)* | 56.94% | **0.28%** | **-56.66 pp** |
| **Rubric Step Completeness** | 36.69% | **82.85%** | **+46.16 pp** |
| **Abstention Accuracy (`pedagogi_abstention`, `n = 60`)** | 58.33% | **76.67%** | **+18.34 pp** |
| **False Abstention Rate** *(lower better)* | 0.00% | **0.28%** | +0.28 pp |

### Rincian Per Domain (`60` Soal Unseen per Domain · `0` Overlap 6-Gram / Archetype / Entity)

| Domain (`n = 60`) | Base Exact Acc | NusaEdu Exact Acc | Base ID Purity | NusaEdu ID Purity | NusaEdu Rubric |
|---|---:|---:|---:|---:|---:|
| `utbk_penalaran_matematika` | 50.00% | **80.00%** | 0.00% | **100.00%** | 92.44% |
| `utbk_literasi_penalaran_umum` | 68.33% | **88.33%** | 0.00% | **100.00%** | 83.94% |
| `cpns_tiu_twk_tkp` | 68.33% | **88.33%** | 0.00% | **98.33%** | 84.57% |
| `sains_kurikulum_merdeka` | 11.67% | **46.67%** | 0.00% | **100.00%** | 77.70% |
| `olimpiade_osn_logika` | 0.00% | **38.33%** | 0.00% | **98.33%** | 85.67% |
| `pedagogi_abstention` | 58.33% | **76.67%** | 0.00% | **100.00%** | 72.78% |

---

## Artefak & SHA-256 Terverifikasi

- **HF Dataset:** [`ridloabelian/nusaedu-bench`](https://huggingface.co/datasets/ridloabelian/nusaedu-bench) (`2,340` soal terverifikasi `sympy`/eksak: `1,800` train / `180` val / `360` test; `0` overlap *hash*, *archetype*, *entity*, dan *word 6-gram*).
- **HF LoRA Adapter:** [`ridloabelian/nusaedu-qwen3-8b-lora`](https://huggingface.co/ridloabelian/nusaedu-qwen3-8b-lora)
  - `adapter_model.safetensors`: SHA-256 `428653e84702d5184321820f8751c33c2da62507d8a647f4917bc27028ce5a8c`
- **HF GGUF (`llama.cpp` `b13097`):** [`ridloabelian/nusaedu-qwen3-8b-gguf`](https://huggingface.co/ridloabelian/nusaedu-qwen3-8b-gguf)
  - `nusaedu-qwen3-8b-v1-Q4_K_M.gguf` (`5,027,783,680` B / `4,794.87 MB`, `magic=b'GGUF'` v3): SHA-256 `f050728109fb3984065dbaed6721f3a376d9359aa9160d38a5bf93ccfb257d6b`
  - `nusaedu-qwen3-8b-v1-lora-f16.gguf` (`174,623,232` B / `166.53 MB`, `magic=b'GGUF'` v3): SHA-256 `a05c39321702be71b45f567ca2eb1e9225dd3a04efda3b5ec454b38e025527fc`
- **HF Space Explorer & Quiz:** [`spaces/ridloabelian/nusaedu-playground`](https://huggingface.co/spaces/ridloabelian/nusaedu-playground)

---

## Quickstart Lokal (Ollama 1-Click)

```bash
ollama run hf.co/ridloabelian/nusaedu-qwen3-8b-gguf:Q4_K_M
```

Atau buat model lokal memakai [`deploy/Modelfile.nusaedu`](./deploy/Modelfile.nusaedu):

```bash
huggingface-cli download ridloabelian/nusaedu-qwen3-8b-gguf nusaedu-qwen3-8b-v1-Q4_K_M.gguf --local-dir ./deploy
ollama create nusaedu-8b -f deploy/Modelfile.nusaedu
ollama run nusaedu-8b
```

## Pengujian Lokal

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m compileall -q src scripts colab_jobs tests
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m pytest -v
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 scripts/build_dataset.py --audit-only
```

## Ekosistem NusaStack

- **HF Dataset:** https://huggingface.co/datasets/ridloabelian/nusaedu-bench
- **HF LoRA Adapter:** https://huggingface.co/ridloabelian/nusaedu-qwen3-8b-lora
- **HF GGUF (`Q4_K_M` + LoRA `f16`):** https://huggingface.co/ridloabelian/nusaedu-qwen3-8b-gguf
- **HF Playground Space:** https://huggingface.co/spaces/ridloabelian/nusaedu-playground
- **NusaStack Unified Pipeline (`nusastack>=2.1.0`):** https://github.com/ridloabelian/nusastack · [Starter Kit](https://github.com/ridloabelian/nusastack-starter-kit)
