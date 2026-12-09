"""Unit and integration tests for NusaEdu-8B solvers, dataset zero-leakage, evaluator, and deploy files."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nusaedu.contexts import SPLIT_CITIES, SPLIT_NAMES, SPLIT_ORGS, TKP_SCENARIOS, TWK_RULES  # noqa: E402
from nusaedu.evaluator import (  # noqa: E402
    aggregate_evaluation_metrics,
    assess_indonesian_reasoning_purity,
    canonicalize_answer,
    extract_final_answer,
    score_prediction,
)
from nusaedu.generator import (  # noqa: E402
    ALL_DOMAINS,
    audit_dataset_splits,
    build_showcase_manifest,
    generate_nusaedu_bench,
)
from nusaedu.solver import (  # noqa: E402
    compute_pmk131_ppn,
    compute_umkm_pph_final,
    solve_and_verify_linear_system,
    solve_crt_congruences,
    solve_permutation_constraints,
    solve_propositional_entailment,
    solve_quadratic_integer,
)


class TestNusaEduSolvers(unittest.TestCase):
    def test_linear_system_unique_underdetermined_inconsistent(self) -> None:
        u = solve_and_verify_linear_system([[2, 1], [1, 3]], [13_000, 14_000])
        self.assertEqual(u["status"], "unique")
        self.assertEqual(u["solution"], [Fraction(5000), Fraction(3000)])

        s = solve_and_verify_linear_system([[2, 3], [4, 6]], [20_000, 40_000], target_idx=0)
        self.assertEqual(s["status"], "underdetermined")
        self.assertFalse(s["target_unique"])

        inc = solve_and_verify_linear_system([[1, 1], [1, 1]], [10, 15])
        self.assertEqual(inc["status"], "inconsistent")

    def test_quadratic_crt_logic_and_permutations(self) -> None:
        self.assertEqual(solve_quadratic_integer(1, 5, -84), [7])
        x, mod = solve_crt_congruences([3, 5, 7], [2, 3, 2])
        self.assertEqual((x, mod), (23, 105))

        ent = solve_propositional_entailment(
            ["P", "Q", "R"],
            [lambda e: e["P"] or e["Q"], lambda e: (not e["Q"]) or e["R"], lambda e: not e["R"]],
            lambda e: e["P"],
        )
        self.assertEqual(ent["status"], "entailed_true")

        fallacy = solve_propositional_entailment(
            ["A", "B"],
            [lambda e: (not e["A"]) or e["B"], lambda e: e["B"]],
            lambda e: e["A"],
        )
        self.assertEqual(fallacy["status"], "underdetermined")

        perms = solve_permutation_constraints(
            ["P0", "P1", "P2", "P3", "P4"],
            [
                lambda p: p[1] == "P1",
                lambda p: p[4] == "P4",
                lambda p: abs(p.index("P3") - p.index("P1")) not in (1, 4),
            ],
            circular=True,
        )
        self.assertEqual(perms, [("P0", "P1", "P2", "P3", "P4")])

    def test_umkm_pph_and_pmk131_ppn(self) -> None:
        # 180jt + 200jt + 180jt + 140jt = 700jt -> taxable = 200jt -> 0.5% = 1jt
        pph = compute_umkm_pph_final([180_000_000, 200_000_000, 180_000_000, 140_000_000], is_orang_pribadi=True)
        self.assertEqual(pph["total_omzet"], 700_000_000)
        self.assertEqual(pph["taxable_omzet"], 200_000_000)
        self.assertEqual(pph["total_tax"], 1_000_000)

        ppn = compute_pmk131_ppn([20_000_000], [50_000_000], [10_000_000])
        self.assertEqual(ppn["ppn_non_mewah"], 2_200_000)
        self.assertEqual(ppn["ppn_mewah"], 6_000_000)
        self.assertEqual(ppn["total_ppn"], 8_200_000)
        self.assertEqual(ppn["total_tagihan"], 88_200_000)


class TestContextAndDatasetZeroLeakage(unittest.TestCase):
    def test_context_pools_disjoint(self) -> None:
        for pool in (SPLIT_NAMES, SPLIT_CITIES, SPLIT_ORGS):
            trn, val, tst = set(pool["train"]), set(pool["validation"]), set(pool["test"])
            self.assertEqual(trn & val, set())
            self.assertEqual(trn & tst, set())
            self.assertEqual(val & tst, set())

        twk_ids = {k: {str(r["rule_id"]) for r in v} for k, v in TWK_RULES.items()}
        self.assertEqual(twk_ids["train"] & twk_ids["test"], set())
        self.assertEqual(twk_ids["validation"] & twk_ids["test"], set())

        tkp_asp = {k: {str(r["aspect"]) for r in v} for k, v in TKP_SCENARIOS.items()}
        self.assertEqual(tkp_asp["train"] & tkp_asp["test"], set())

    def test_nusaedu_bench_full_audit_and_gold_self_score(self) -> None:
        splits = generate_nusaedu_bench(base_seed=20261209)
        audit = audit_dataset_splits(splits, ngram_n=6)

        self.assertEqual(audit["split_counts"], {"train": 1800, "validation": 180, "test": 360})
        self.assertEqual(audit["total_samples"], 2340)
        self.assertEqual(audit["unique_prompt_hashes"], 2340)
        self.assertEqual(audit["proof_verified_count"], 2340)

        for dom in ALL_DOMAINS:
            self.assertEqual(audit["domain_counts_per_split"]["train"][dom], 300)
            self.assertEqual(audit["domain_counts_per_split"]["validation"][dom], 30)
            self.assertEqual(audit["domain_counts_per_split"]["test"][dom], 60)

        for pair, val in audit["cross_split_prompt_hash_overlap"].items():
            self.assertEqual(val, 0, msg=f"Prompt hash overlap on {pair}")
        for pair, val in audit["cross_split_archetype_overlap"].items():
            self.assertEqual(val, 0, msg=f"Archetype overlap on {pair}")
        for pair, val in audit["cross_split_entity_overlap"].items():
            self.assertEqual(val, 0, msg=f"Entity overlap on {pair}")
        for pair, val in audit["cross_split_word_6gram_overlap"].items():
            self.assertEqual(val, 0, msg=f"6-gram overlap on {pair}: {audit['sample_shared_6grams'].get(pair)}")

        showcase = build_showcase_manifest(splits, per_domain=2)
        self.assertEqual(len(showcase), 12)

        # Verify 100% of gold responses score 1.0 across all evaluator metrics
        for split_name, rows in splits.items():
            recs = [score_prediction(r["response"], r) for r in rows]
            summary = aggregate_evaluation_metrics(recs)["overall"]
            self.assertEqual(summary["exact_answer_acc"], 1.0, msg=split_name)
            self.assertEqual(summary["indonesian_purity_rate"], 1.0, msg=split_name)
            self.assertEqual(summary["non_english_drift_rate"], 0.0, msg=split_name)
            self.assertEqual(summary["rubric_step_completeness"], 1.0, msg=split_name)
            self.assertEqual(summary["abstention_acc"], 1.0, msg=split_name)
            self.assertEqual(summary["false_abstention_rate"], 0.0, msg=split_name)


class TestEvaluatorAndDeploy(unittest.TestCase):
    def test_answer_canonicalization_and_purity(self) -> None:
        self.assertEqual(canonicalize_answer("Rp 1.250.000,-", "idr"), "NUM:1250000/1")
        self.assertEqual(canonicalize_answer("0,375", "number"), canonicalize_answer("3/8", "number"))
        self.assertEqual(canonicalize_answer("B. Mahkamah Konstitusi", "option"), "B")
        self.assertEqual(canonicalize_answer("Informasi tidak cukup untuk menentukan x", "abstention"), "TIDAK DAPAT DITENTUKAN")

        raw_ok = "<think>\nMisalkan x = 10, diketahui total 50 sehingga diperoleh hasil 40.\n</think>\n\nPembahasan:\n1. Hitung 50 - 10 = 40.\n\nJawaban Akhir: 40"
        ans, has_tag = extract_final_answer(raw_ok)
        self.assertEqual(ans, "40")
        self.assertTrue(has_tag)
        self.assertTrue(assess_indonesian_reasoning_purity(raw_ok)["is_pure_indonesian"])

        raw_en = "<think>\nOkay, let's solve this problem. First, we have x = 10. Therefore the answer is 40.\n</think>\n\nJawaban Akhir: 40"
        purity_en = assess_indonesian_reasoning_purity(raw_en)
        self.assertFalse(purity_en["is_pure_indonesian"])
        self.assertTrue(purity_en["has_language_drift"])

        raw_cjk = "<think>\n让我们计算这个问题。\n</think>\n\nJawaban Akhir: 40"
        self.assertGreater(assess_indonesian_reasoning_purity(raw_cjk)["cjk_char_count"], 0)
        self.assertFalse(assess_indonesian_reasoning_purity(raw_cjk)["is_pure_indonesian"])

        raw_unclosed = "<think>\nMisalkan x = 5 lalu..."
        ans_u, has_tag_u = extract_final_answer(raw_unclosed)
        self.assertIsNone(ans_u)
        self.assertFalse(has_tag_u)

    def test_modelfile_and_parquet_build(self) -> None:
        modelfile = (ROOT / "deploy" / "Modelfile.nusaedu").read_text(encoding="utf-8")
        self.assertIn("nusaedu-qwen3-8b-v1-Q4_K_M.gguf", modelfile)
        self.assertIn("Jawaban Akhir:", modelfile)
        self.assertIn("TIDAK DAPAT DITENTUKAN", modelfile)

        # Smoke test build_all to temp dir
        sys.path.insert(0, str(ROOT / "scripts"))
        import build_dataset  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "bench"
            audit = build_dataset.build_all(out_dir, seed=20261209, skip_parquet=True)
            self.assertEqual(audit["total_samples"], 2340)
            self.assertTrue((out_dir / "dataset_audit.json").is_file())
            self.assertTrue((out_dir / "showcase_manifest.json").is_file())
            self.assertTrue((out_dir / "test.jsonl").is_file())
            self.assertEqual(len((out_dir / "test.jsonl").read_text(encoding="utf-8").splitlines()), 360)

    def test_space_playground_data_and_eval_metrics(self) -> None:
        space_dir = ROOT / "space_playground"
        metrics_path = space_dir / "data" / "eval_metrics.json"
        showcase_path = space_dir / "data" / "showcase_samples.json"
        self.assertTrue(metrics_path.is_file())
        self.assertTrue(showcase_path.is_file())

        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        self.assertEqual(metrics["base"]["overall"]["count"], 360)
        self.assertEqual(metrics["finetuned"]["overall"]["count"], 360)
        self.assertEqual(set(metrics["finetuned"]["per_domain"].keys()), set(ALL_DOMAINS))
        for dom in ALL_DOMAINS:
            self.assertEqual(metrics["finetuned"]["per_domain"][dom]["count"], 60)

        showcase = json.loads(showcase_path.read_text(encoding="utf-8"))
        self.assertEqual(len(showcase), 12)


if __name__ == "__main__":
    unittest.main()
