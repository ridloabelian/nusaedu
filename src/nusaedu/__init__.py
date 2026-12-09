"""NusaEdu-8B v1.0: Frontier Indonesian Verifiable Reasoning LLM & NusaEdu-Bench."""

from .evaluator import (
    aggregate_evaluation_metrics,
    assess_indonesian_reasoning_purity,
    canonicalize_answer,
    extract_final_answer,
    extract_think_block,
    score_prediction,
)
from .generator import (
    ALL_DOMAINS,
    SPLIT_COUNTS_TARGET,
    audit_dataset_splits,
    build_showcase_manifest,
    generate_nusaedu_bench,
)
from .solver import (
    HAS_SYMPY,
    solve_and_verify_linear_system,
    solve_crt_congruences,
    solve_propositional_entailment,
    verify_sample_proof,
)

__version__ = "1.0.0"

__all__ = [
    "ALL_DOMAINS",
    "HAS_SYMPY",
    "SPLIT_COUNTS_TARGET",
    "__version__",
    "aggregate_evaluation_metrics",
    "assess_indonesian_reasoning_purity",
    "audit_dataset_splits",
    "build_showcase_manifest",
    "canonicalize_answer",
    "extract_final_answer",
    "extract_think_block",
    "generate_nusaedu_bench",
    "score_prediction",
    "solve_and_verify_linear_system",
    "solve_crt_congruences",
    "solve_propositional_entailment",
    "verify_sample_proof",
]
