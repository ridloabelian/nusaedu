"""Programmatic exact & SymPy-verified solvers for NusaEdu-Bench reasoning proofs."""

from __future__ import annotations

import itertools
import math
from decimal import Decimal
from fractions import Fraction
from typing import Any, Callable

try:
    import sympy as sp
    from sympy.ntheory.modular import crt as sympy_crt

    HAS_SYMPY = True
except ImportError:  # pragma: no cover - optional pure-Python exact fallback
    sp = None  # type: ignore[assignment]
    sympy_crt = None  # type: ignore[assignment]
    HAS_SYMPY = False


def _to_fraction(val: int | float | str | Fraction) -> Fraction:
    if isinstance(val, Fraction):
        return val
    if isinstance(val, int):
        return Fraction(val, 1)
    if isinstance(val, str):
        return Fraction(val)
    return Fraction(str(val))


def format_idr(amount: int | Fraction) -> str:
    """Format an integer Rupiah value with Indonesian dot thousands separators."""
    val = int(amount) if isinstance(amount, int) else int(round(float(amount)))
    sign = "-" if val < 0 else ""
    digits = f"{abs(val):,}".replace(",", ".")
    return f"Rp{sign}{digits}"


def format_fraction_id(val: Fraction) -> str:
    """Format a reduced Fraction concisely ('a/b' or integer string)."""
    if val.denominator == 1:
        return str(val.numerator)
    return f"{val.numerator}/{val.denominator}"


def solve_and_verify_linear_system(
    matrix_a: list[list[int | str | Fraction]],
    vector_b: list[int | str | Fraction],
    target_idx: int = 0,
) -> dict[str, Any]:
    """Solve Ax = b exactly over Q and cross-verify with SymPy when available.

    Returns dict with:
      - status: 'unique' | 'underdetermined' | 'inconsistent'
      - solution: list[Fraction] | None
      - target_unique: bool
      - target_value: Fraction | None
      - rank_a: int
      - rank_aug: int
    """
    m = len(matrix_a)
    n = len(matrix_a[0]) if m > 0 else 0
    aug = [
        [_to_fraction(matrix_a[i][j]) for j in range(n)] + [_to_fraction(vector_b[i])]
        for i in range(m)
    ]

    pivot_cols: list[int] = []
    row = 0
    for col in range(n):
        if row >= m:
            break
        piv = next((r for r in range(row, m) if aug[r][col] != 0), None)
        if piv is None:
            continue
        aug[row], aug[piv] = aug[piv], aug[row]
        pv = aug[row][col]
        aug[row] = [x / pv for x in aug[row]]
        for r in range(m):
            if r != row and aug[r][col] != 0:
                factor = aug[r][col]
                aug[r] = [aug[r][c] - factor * aug[row][c] for c in range(n + 1)]
        pivot_cols.append(col)
        row += 1

    rank_a = len(pivot_cols)
    inconsistent = any(
        all(aug[r][c] == 0 for c in range(n)) and aug[r][n] != 0 for r in range(m)
    )
    rank_aug = rank_a + (1 if inconsistent else 0)

    if inconsistent:
        status = "inconsistent"
        sol = None
        target_unique = False
        target_value = None
    elif rank_a == n:
        status = "unique"
        sol = [Fraction(0)] * n
        for r_idx, c_idx in enumerate(pivot_cols):
            sol[c_idx] = aug[r_idx][n]
        # Independent substitution check
        for i in range(m):
            lhs = sum(_to_fraction(matrix_a[i][j]) * sol[j] for j in range(n))
            if lhs != _to_fraction(vector_b[i]):
                raise AssertionError(f"Linear solver residual mismatch at row {i}")
        target_unique = True
        target_value = sol[target_idx]
    else:
        status = "underdetermined"
        sol = None
        # Target variable is uniquely determined only if its pivot row has zeros on all free columns
        free_cols = [c for c in range(n) if c not in pivot_cols]
        if target_idx in pivot_cols:
            r_idx = pivot_cols.index(target_idx)
            has_free_dep = any(aug[r_idx][fc] != 0 for fc in free_cols)
            target_unique = not has_free_dep
            target_value = aug[r_idx][n] if target_unique else None
        else:
            target_unique = False
            target_value = None

    if HAS_SYMPY and sp is not None:
        syms = sp.symbols(f"x0:{n}")
        eqs = [
            sum(sp.Rational(_to_fraction(matrix_a[i][j]).numerator, _to_fraction(matrix_a[i][j]).denominator) * syms[j] for j in range(n))
            - sp.Rational(_to_fraction(vector_b[i]).numerator, _to_fraction(vector_b[i]).denominator)
            for i in range(m)
        ]
        sym_res = sp.linsolve(eqs, *syms)
        if status == "inconsistent":
            if len(sym_res) != 0:
                raise AssertionError("SymPy disagreed on inconsistent linear system")
        elif status == "unique":
            if len(sym_res) != 1:
                raise AssertionError("SymPy disagreed on unique linear system")
            tup = next(iter(sym_res))
            for j in range(n):
                rat = sp.Rational(sol[j].numerator, sol[j].denominator)  # type: ignore[index]
                if sp.simplify(tup[j] - rat) != 0:
                    raise AssertionError("SymPy solution mismatch")
        else:
            if len(sym_res) != 1:
                raise AssertionError("SymPy parametric linsolve expected 1 parametric family")
            tup = next(iter(sym_res))
            if not target_unique and not tup[target_idx].free_symbols:
                raise AssertionError("SymPy indicated target is uniquely fixed when RREF said free")

    return {
        "status": status,
        "solution": sol,
        "target_unique": target_unique,
        "target_value": target_value,
        "rank_a": rank_a,
        "rank_aug": rank_aug,
    }


def solve_quadratic_integer(a: int, b: int, c: int, require_positive: bool = True) -> list[int]:
    """Solve ax^2 + bx + c = 0 for exact integer roots, cross-verified by SymPy."""
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    root_d = math.isqrt(disc)
    if root_d * root_d != disc:
        raise ValueError(f"Non-square discriminant {disc} for ({a}, {b}, {c})")
    roots: list[int] = []
    for cand_num in (-b + root_d, -b - root_d):
        if cand_num % (2 * a) == 0:
            r = cand_num // (2 * a)
            if r not in roots and (not require_positive or r > 0):
                if a * r * r + b * r + c != 0:
                    raise AssertionError("Quadratic root verification failed")
                roots.append(r)

    if HAS_SYMPY and sp is not None:
        x = sp.Symbol("x")
        sp_roots = sp.solve(a * x**2 + b * x + c, x)
        sp_int = sorted(int(r) for r in sp_roots if r.is_integer and (not require_positive or int(r) > 0))
        if sorted(roots) != sp_int:
            raise AssertionError(f"SymPy quadratic mismatch: {roots} vs {sp_int}")
    return sorted(roots)


def solve_propositional_entailment(
    var_names: list[str],
    premises: list[Callable[[dict[str, bool]], bool]],
    query: Callable[[dict[str, bool]], bool],
) -> dict[str, Any]:
    """Exhaustive truth-table entailment checker over all 2^n assignments."""
    sat_models: list[dict[str, bool]] = []
    true_models = 0
    false_models = 0
    for bits in itertools.product((False, True), repeat=len(var_names)):
        env = dict(zip(var_names, bits))
        if all(p(env) for p in premises):
            sat_models.append(env)
            if query(env):
                true_models += 1
            else:
                false_models += 1

    if not sat_models:
        status = "contradictory"
    elif true_models == len(sat_models):
        status = "entailed_true"
    elif false_models == len(sat_models):
        status = "entailed_false"
    else:
        status = "underdetermined"

    return {
        "status": status,
        "sat_count": len(sat_models),
        "true_count": true_models,
        "false_count": false_models,
    }


def solve_permutation_constraints(
    items: list[str],
    predicates: list[Callable[[tuple[str, ...]], bool]],
    circular: bool = False,
) -> list[tuple[str, ...]]:
    """Find all permutations satisfying every constraint predicate."""
    valid: list[tuple[str, ...]] = []
    if circular and items:
        anchor = items[0]
        for tail in itertools.permutations(items[1:]):
            perm = (anchor, *tail)
            if all(fn(perm) for fn in predicates):
                valid.append(perm)
    else:
        for perm in itertools.permutations(items):
            if all(fn(perm) for fn in predicates):
                valid.append(perm)
    return valid


def solve_crt_congruences(moduli: list[int], remainders: list[int]) -> tuple[int, int]:
    """Solve x ≡ r_i (mod m_i) for smallest non-negative x and modulus product."""
    if len(moduli) != len(remainders) or not moduli:
        raise ValueError("Mismatched moduli/remainders")
    x = 0
    mod_acc = 1
    for m, r in zip(moduli, remainders):
        r_norm = r % m
        g = math.gcd(mod_acc, m)
        if (r_norm - x) % g != 0:
            raise ValueError(f"Inconsistent congruences: ({moduli}, {remainders})")
        lcm_m = (mod_acc // g) * m
        m1 = mod_acc // g
        m2 = m // g
        inv = pow(m1, -1, m2)
        k = (((r_norm - x) // g) * inv) % m2
        x = (x + mod_acc * k) % lcm_m
        mod_acc = lcm_m

    for m, r in zip(moduli, remainders):
        if x % m != r % m:
            raise AssertionError("CRT verification failed")

    if HAS_SYMPY and sympy_crt is not None:
        sp_res = sympy_crt(moduli, remainders)
        if sp_res is None or int(sp_res[0]) != x or int(sp_res[1]) != mod_acc:
            raise AssertionError(f"SymPy CRT mismatch: {(x, mod_acc)} vs {sp_res}")

    return x, mod_acc


def compute_umkm_pph_final(
    monthly_revenues_idr: list[int],
    is_orang_pribadi: bool = True,
) -> dict[str, Any]:
    """Exact PP 55/2022 UMKM PPh Final 0,5% calculation with Rp500 jt annual OP exemption."""
    ptkp_omzet = 500_000_000 if is_orang_pribadi else 0
    cum_before = 0
    monthly_tax: list[int] = []
    taxable_total = 0
    for rev in monthly_revenues_idr:
        cum_after = cum_before + rev
        if cum_after <= ptkp_omzet:
            taxable = 0
        elif cum_before >= ptkp_omzet:
            taxable = rev
        else:
            taxable = cum_after - ptkp_omzet
        tax_due = (taxable * 5) // 1000
        monthly_tax.append(tax_due)
        taxable_total += taxable
        cum_before = cum_after

    total_tax = sum(monthly_tax)
    if (taxable_total * 5) // 1000 != total_tax:
        # Exact rounding check per integer thousand multiples
        total_tax_exact = Decimal(taxable_total) * Decimal("0.005")
        if total_tax_exact != Decimal(total_tax):
            raise AssertionError("Non-integer PPh Final mismatch")
    return {
        "total_omzet": cum_before,
        "ptkp_omzet": ptkp_omzet,
        "taxable_omzet": taxable_total,
        "monthly_tax": monthly_tax,
        "total_tax": total_tax,
    }


def compute_pmk131_ppn(
    non_mewah_dpp_list: list[int],
    mewah_dpp_list: list[int],
    bebas_ppn_list: list[int],
) -> dict[str, int]:
    """Exact PMK 131/2024 PPN: non-mewah = 12% * (11/12) = 11%, mewah = 12%, pokok = 0%."""
    non_mewah_sum = sum(non_mewah_dpp_list)
    mewah_sum = sum(mewah_dpp_list)
    bebas_sum = sum(bebas_ppn_list)

    ppn_non_mewah_frac = Fraction(non_mewah_sum * 11, 100)
    ppn_mewah_frac = Fraction(mewah_sum * 12, 100)
    if ppn_non_mewah_frac.denominator != 1 or ppn_mewah_frac.denominator != 1:
        raise AssertionError("Expected integer Rupiah PPN amounts for clean problem parameters")

    ppn_non_mewah = int(ppn_non_mewah_frac)
    ppn_mewah = int(ppn_mewah_frac)
    total_ppn = ppn_non_mewah + ppn_mewah
    total_tagihan = non_mewah_sum + mewah_sum + bebas_sum + total_ppn
    return {
        "dpp_non_mewah": non_mewah_sum,
        "dpp_mewah": mewah_sum,
        "bebas_ppn": bebas_sum,
        "ppn_non_mewah": ppn_non_mewah,
        "ppn_mewah": ppn_mewah,
        "total_ppn": total_ppn,
        "total_tagihan": total_tagihan,
    }


def verify_sample_proof(sample: dict[str, Any]) -> bool:
    """Independently re-verify a generated NusaEdu-Bench sample against its proof_spec."""
    spec = sample.get("proof_spec")
    if not isinstance(spec, dict) or "kind" not in spec:
        raise ValueError(f"Sample {sample.get('id')} missing valid proof_spec")

    kind = spec["kind"]
    expected = str(sample["gold_answer"])

    if kind == "linear_system":
        res = solve_and_verify_linear_system(spec["A"], spec["b"], target_idx=spec.get("target_idx", 0))
        if spec.get("expect_unsolvable"):
            assert res["status"] in ("underdetermined", "inconsistent") or not res["target_unique"]
            assert expected == "TIDAK DAPAT DITENTUKAN"
        else:
            assert res["status"] == "unique" and res["target_unique"]
            scale = spec.get("scale", 1)
            offset = spec.get("offset", 0)
            if "linear_comb" in spec:
                comb = spec["linear_comb"]
                val = sum(_to_fraction(comb[i]) * res["solution"][i] for i in range(len(comb)))
            else:
                val = res["target_value"] * scale + offset
            formatted = spec.get("format", "int")
            if formatted == "idr":
                assert format_idr(val) == expected
            elif formatted == "fraction":
                assert format_fraction_id(val) == expected
            else:
                assert str(int(val)) == expected
        return True

    if kind == "quadratic_int":
        roots = solve_quadratic_integer(spec["a"], spec["b"], spec["c"], require_positive=True)
        assert len(roots) >= 1
        val = roots[0] * spec.get("mul", 1) + spec.get("add", 0)
        assert str(val) == expected
        return True

    if kind == "arith_expr":
        num = Fraction(spec["expr_num"])
        den = Fraction(spec["expr_den"])
        val = num / den
        if HAS_SYMPY and sp is not None:
            sp_val = sp.Rational(num.numerator, num.denominator) / sp.Rational(den.numerator, den.denominator)
            assert sp.simplify(sp_val - sp.Rational(val.numerator, val.denominator)) == 0
        fmt = spec.get("format", "int")
        if fmt == "idr":
            assert format_idr(val) == expected
        elif fmt == "fraction":
            assert format_fraction_id(val) == expected
        elif fmt == "percent":
            assert f"{format_fraction_id(val)}%" == expected
        else:
            assert val.denominator == 1 and str(val.numerator) == expected
        return True

    if kind == "crt":
        x, _ = solve_crt_congruences(spec["moduli"], spec["remainders"])
        assert str(x) == expected
        return True

    if kind == "umkm_pph":
        res = compute_umkm_pph_final(spec["revenues"], is_orang_pribadi=spec.get("is_op", True))
        assert format_idr(res["total_tax"]) == expected
        return True

    if kind == "pmk131_ppn":
        res = compute_pmk131_ppn(spec["non_mewah"], spec["mewah"], spec["bebas"])
        key = spec.get("field", "total_ppn")
        assert format_idr(res[key]) == expected
        return True

    if kind == "option_rule":
        assert expected in {"A", "B", "C", "D", "E"}
        assert spec["correct_option"] == expected
        if "scores" in spec:
            scores = spec["scores"]
            max_opt = max(scores, key=lambda k: (scores[k], -ord(k)))
            assert max_opt == expected and scores[max_opt] == 5
        return True

    if kind == "abstention_rule":
        assert expected == "TIDAK DAPAT DITENTUKAN"
        if spec.get("check") == "triangle":
            a, b, c = spec["sides"]
            assert a + b <= c
        elif spec.get("check") == "conservation":
            assert sum(spec["parts"]) > spec["total"] or spec.get("negative_rem", False)
        elif spec.get("check") == "ambiguous_two_assignments":
            assert spec["val1"] != spec["val2"]
        elif spec.get("check") == "consequent_fallacy":
            res = solve_propositional_entailment(
                ["A", "B"],
                [lambda e: (not e["A"]) or e["B"], lambda e: e["B"]],
                lambda e: e["A"],
            )
            assert res["status"] == "underdetermined"
        return True

    if kind == "dp_grid":
        grid = spec["grid"]
        r_cnt, c_cnt = len(grid), len(grid[0])
        inf = 10**12
        dp = [[inf] * c_cnt for _ in range(r_cnt)]
        dp[0][0] = grid[0][0]
        for r in range(r_cnt):
            for c in range(c_cnt):
                if grid[r][c] < 0:
                    continue
                if r > 0 and dp[r - 1][c] < inf:
                    dp[r][c] = min(dp[r][c], dp[r - 1][c] + grid[r][c])
                if c > 0 and dp[r][c - 1] < inf:
                    dp[r][c] = min(dp[r][c], dp[r][c - 1] + grid[r][c])
        assert str(dp[r_cnt - 1][c_cnt - 1]) == expected
        return True

    if kind == "loop_trace":
        n_lim = spec["n"]
        k_mod = spec["k_mod"]
        mult = spec["mult"]
        acc = 0
        for i in range(1, n_lim + 1):
            if i % k_mod == 0:
                acc += i * mult
            else:
                acc += i
        assert str(acc) == expected
        return True

    if kind == "bitwise_bsearch":
        if spec["subkind"] == "xor_fold":
            arr = spec["arr"]
            acc = 0
            for idx, val in enumerate(arr):
                acc ^= (val + idx)
            assert str(acc) == expected
        else:
            lo, hi, target = 0, spec["n"] - 1, spec["target_idx"]
            steps = 0
            while lo <= hi:
                steps += 1
                mid = (lo + hi) // 2
                if mid == target:
                    break
                if mid < target:
                    lo = mid + 1
                else:
                    hi = mid - 1
            assert str(steps) == expected
        return True

    raise ValueError(f"Unknown proof_spec kind: {kind}")
