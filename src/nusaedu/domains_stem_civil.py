"""Problem builders for CPNS (TIU/TWK/TKP), Kurikulum Merdeka STEM & UMKM Tax, and Pedagogical Abstention."""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Any

from .contexts import SPLIT_CITIES, SPLIT_NAMES, SPLIT_ORGS, TKP_SCENARIOS, TWK_RULES
from .domains_math_logic import _format_response, _render_mc_prompt, _shuffle_options
from .solver import (
    compute_pmk131_ppn,
    compute_umkm_pph_final,
    format_fraction_id,
    format_idr,
    solve_and_verify_linear_system,
    solve_permutation_constraints,
    solve_propositional_entailment,
)


def build_cpns_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    """Generate balanced CPNS/PPPK sample across TIU, TWK, and TKP."""
    names = SPLIT_NAMES[split]
    cities = SPLIT_CITIES[split]
    orgs = SPLIT_ORGS[split]
    person = rng.choice(names)
    city = rng.choice(cities)
    org = rng.choice(orgs)

    subtrack = ("tiu", "twk", "tkp")[idx % 3]

    if subtrack == "tiu":
        if split == "train":
            arch = ("cpns_trn_tiu_series", "cpns_trn_tiu_linear_seating", "cpns_trn_tiu_inverse_work")[
                (idx // 3) % 3
            ]
        elif split == "validation":
            arch = "cpns_val_tiu_alt_series"
        else:
            arch = ("cpns_tst_tiu_prime_diff", "cpns_tst_tiu_circular_seating")[(idx // 3) % 2]

        if arch == "cpns_trn_tiu_series":
            start = rng.randint(3, 15)
            d0 = rng.randint(2, 6)
            step_inc = rng.randint(2, 4)
            seq = [start]
            diff = d0
            for _ in range(5):
                seq.append(seq[-1] + diff)
                diff += step_inc
            ans_val = seq[-1]
            shown = ", ".join(str(x) for x in seq[:-1])
            prompt = f"Pada seleksi TIU CPNS di {city}, tentukan suku berikutnya dari barisan bilangan bertingkat: {shown}, ..."
            ans = str(ans_val)
            diffs = [seq[i + 1] - seq[i] for i in range(4)]
            think = [
                f"Selisih antar suku berurutan: {diffs} (bertambah konstan +{step_inc}).",
                f"Selisih berikutnya = {diffs[-1]} + {step_inc} = {diff - step_inc}.",
                f"Suku keenam = {seq[-2]} + {diff - step_inc} = {ans_val}.",
            ]
            steps = [
                f"Hitung pola beda tingkat satu: {diffs}, beda tingkat dua konstan +{step_inc}.",
                f"Tambahkan beda {diff - step_inc} ke {seq[-2]} menghasilkan {ans_val}.",
            ]
            proof = {"kind": "arith_expr", "expr_num": str(ans_val), "expr_den": "1", "format": "int"}
            rubric = [str(step_inc), ans]

        elif arch == "cpns_trn_tiu_linear_seating":
            # 4 people A,B,C,D in a row 1..4 with unique solution
            p_names = rng.sample(names, 4)
            a, b, c, d = p_names
            # True order: c, a, d, b (0..3)
            # Constraints: a immediately right of c (pos(a) == pos(c)+1), b at rightmost (pos(b)==3), d between a and b (pos(a)<pos(d)<pos(b))
            valid = solve_permutation_constraints(
                p_names,
                [
                    lambda p: p.index(a) == p.index(c) + 1,
                    lambda p: p[3] == b,
                    lambda p: p.index(a) < p.index(d) < p.index(b),
                ],
                circular=False,
            )
            assert valid == [(c, a, d, b)]
            prompt = (
                f"Empat peserta wawancara ASN di {city} ({a}, {b}, {c}, dan {d}) duduk sejajar dari kursi nomor 1 (paling kiri) hingga 4 (paling kanan):\n"
                f"- {b} duduk di kursi nomor 4.\n"
                f"- {a} duduk tepat di sebelah kanan {c}.\n"
                f"- {d} berada di antara {a} dan {b}.\n"
                f"Siapakah yang duduk di kursi nomor 2?"
            )
            ans = a
            raw_opts = {
                "A": a,
                "B": b,
                "C": c,
                "D": d,
                "E": "Tidak ada susunan valid",
            }
            opts, corr = _shuffle_options(rng, raw_opts, "A")
            prompt = _render_mc_prompt(prompt, opts, "Pilih satu huruf opsi (A–E).")
            think = [
                f"Kursi 4 ditempati {b}.",
                f"Karena {d} di antara {a} dan {b} (kursi 4), dan {a} tepat di kanan {c}, maka urutan dari kiri ke kanan haruslah {c} (1), {a} (2), {d} (3), {b} (4).",
                f"Maka penghuni kursi nomor 2 adalah {a} (opsi {corr}).",
            ]
            steps = [
                f"Tetapkan kursi 4 = {b}, lalu tempatkan blok ({c}, {a}) dan {d} sehingga diperoleh urutan {c}-{a}-{d}-{b}.",
                f"Kursi nomor 2 diduduki {a}, yaitu opsi {corr}.",
            ]
            ans = corr
            proof = {"kind": "option_rule", "correct_option": corr}
            rubric = [a, corr]

        elif arch == "cpns_trn_tiu_inverse_work":
            w1 = rng.choice([6, 8, 10, 12])
            d1 = rng.choice([15, 20, 24, 30])
            total_man_days = w1 * d1
            w2 = rng.choice([10, 12, 15, 20])
            while total_man_days % w2 != 0 or w2 == w1:
                w2 += 1
                if w2 > 40:
                    w1, d1, w2 = 12, 20, 15
                    total_man_days = w1 * d1
                    break
            d2 = total_man_days // w2
            prompt = (
                f"Proyek renovasi gedung layanan {org} di {city} direncanakan selesai dalam {d1} hari oleh {w1} pekerja berproduktivitas sama. "
                f"Jika jumlah pekerja diubah menjadi {w2} orang sejak hari pertama, berapa hari proyek itu selesai?"
            )
            ans = str(d2)
            think = [
                f"Perbandingan berbalik nilai: total beban kerja = {w1} * {d1} = {total_man_days} hari-orang.",
                f"Dengan {w2} pekerja, lama pengerjaan = {total_man_days} / {w2} = {d2} hari.",
            ]
            steps = [
                f"Hitung total beban kerja konstan: {w1} × {d1} = {total_man_days} orang-hari.",
                f"Bagi dengan {w2} pekerja menghasilkan {d2} hari.",
            ]
            proof = {"kind": "arith_expr", "expr_num": str(d2), "expr_den": "1", "format": "int"}
            rubric = [str(total_man_days), ans]

        elif arch == "cpns_val_tiu_alt_series":
            a0, da = rng.randint(4, 10), rng.randint(3, 6)
            b0, db = rng.randint(50, 70), rng.randint(4, 8)
            seq = [a0, b0, a0 + da, b0 - db, a0 + 2 * da, b0 - 2 * db, a0 + 3 * da]
            ans_val = seq[-1]
            shown = ", ".join(str(x) for x in seq[:-1])
            prompt = f"Dalam latihan TIU di {org}, lengkapi suku ke-7 barisan dua pola berselang: {shown}, ..."
            ans = str(ans_val)
            think = [
                f"Sub-barisan ganjil (indeks 1, 3, 5, 7): {a0}, {a0+da}, {a0+2*da} (selalu +{da}).",
                f"Suku ke-7 = {a0 + 2 * da} + {da} = {ans_val}.",
            ]
            steps = [
                f"Pisahkan suku ganjil yang naik +{da} tiap langkah.",
                f"Suku ketujuh bernilai {ans_val}.",
            ]
            proof = {"kind": "arith_expr", "expr_num": str(ans_val), "expr_den": "1", "format": "int"}
            rubric = [str(da), ans]

        elif arch == "cpns_tst_tiu_prime_diff":
            # Unseen Test Archetype 1: Prime-difference numeric sequence
            primes = [2, 3, 5, 7, 11, 13]
            x0 = rng.randint(5, 25)
            seq = [x0]
            for p in primes[:5]:
                seq.append(seq[-1] + p)
            ans_val = seq[-1]
            shown = ", ".join(str(x) for x in seq[:-1])
            prompt = f"Pelajari pola selisih antar suku pada deret uji TIU berikut lalu tentukan angka tepat selanjutnya: {shown}, ?"
            ans = str(ans_val)
            think = [
                f"Selisih 4 pasangan awal: 2, 3, 5, 7 (barisan bilangan prima berurutan).",
                f"Bilangan prima berikutnya setelah 7 adalah 11.",
                f"Angka selanjutnya = {seq[-2]} + 11 = {ans_val}.",
            ]
            steps = [
                "Identifikasi beda antar suku membentuk deret bilangan prima: +2, +3, +5, +7.",
                f"Tambahkan prima berikutnya (+11) ke {seq[-2]} sehingga hasilnya {ans_val}.",
            ]
            proof = {"kind": "arith_expr", "expr_num": str(ans_val), "expr_den": "1", "format": "int"}
            rubric = ["11", ans]

        else:  # cpns_tst_tiu_circular_seating
            # Unseen Test Archetype 2: 5-person circular table seating constraint solver
            p5 = rng.sample(names, 5)
            p0, p1, p2, p3, p4 = p5
            # Anchor p0 at index 0 clockwise: (p0, p1, p2, p3, p4)
            # Constraints uniquely fixing (p0, p1, p2, p3, p4):
            # - p1 is immediately clockwise (right) of p0: perm[1] == p1
            # - p4 is immediately counter-clockwise (left) of p0: perm[4] == p4
            # - p3 is NOT adjacent to p1 (Wait: indices 2 and 3 remain -> adj to p1 is idx 2, so p3!=idx 2 -> perm[3]==p3, perm[2]==p2!)
            valid = solve_permutation_constraints(
                p5,
                [
                    lambda perm: perm[1] == p1,
                    lambda perm: perm[4] == p4,
                    lambda perm: abs(perm.index(p3) - perm.index(p1)) not in (1, 4),
                ],
                circular=True,
            )
            assert valid == [(p0, p1, p2, p3, p4)]
            raw_opts = {
                "A": p2,
                "B": p0,
                "C": p1,
                "D": p3,
                "E": p4,
            }
            opts, corr = _shuffle_options(rng, raw_opts, "A")
            stem = (
                f"Lima peserta rapat tim teknis {org} ({p0}, {p1}, {p2}, {p3}, dan {p4}) duduk mengelilingi meja bundar 5 kursi simetris searah jarum jam:\n"
                f"1) {p1} duduk tepat satu kursi searah jarum jam di sebelah {p0}.\n"
                f"2) {p4} duduk tepat satu kursi berlawanan jarum jam di sebelah {p0}.\n"
                f"3) {p3} tidak duduk bersebelahan dengan {p1}.\n"
                f"Siapakah yang duduk tepat di antara {p1} dan {p3}?"
            )
            prompt = _render_mc_prompt(stem, opts, "Tentukan huruf jawaban benar (A–E).")
            think = [
                f"Tetapkan {p0} di posisi 0 searah jarum jam (0..4).",
                f"Syarat (1): posisi 1 = {p1}. Syarat (2): posisi 4 = {p4}.",
                f"Tersisa posisi 2 dan 3 untuk {p2} dan {p3}. Syarat (3) melarang {p3} bersebelahan dengan {p1} (posisi 1), jadi {p3} tidak boleh di posisi 2.",
                f"Maka posisi 2 = {p2} dan posisi 3 = {p3}. Jadi di antara {p1} dan {p3} duduk {p2} (opsi {corr}).",
            ]
            steps = [
                f"Susunan melingkar unik searah jarum jam: {p0} -> {p1} -> {p2} -> {p3} -> {p4}.",
                f"Peserta di antara {p1} dan {p3} adalah {p2}, sesuai opsi {corr}.",
            ]
            ans = corr
            proof = {"kind": "option_rule", "correct_option": corr}
            rubric = [p2, corr]

    elif subtrack == "twk":
        rules = TWK_RULES[split]
        rule = rules[(idx // 3) % len(rules)]
        stem = str(rule["stem_template"]).format(city=city, org=org, name=person)
        orig_opts = dict(rule["options"])  # type: ignore[arg-type]
        orig_corr = str(rule["correct"])
        opts, corr = _shuffle_options(rng, orig_opts, orig_corr)
        arch = f"cpns_{split}_twk_{rule['rule_id']}"
        twk_closing = {
            "train": "Pilih satu huruf opsi (A–E) sesuai hukum tata negara/Pancasila.",
            "validation": "Tentukan abjad pilihan (A–E) yang selaras dengan konstitusi.",
            "test": "Jawab dengan menuliskan abjad A sampai E berdasarkan regulasi ketatanegaraan.",
        }[split]
        prompt = _render_mc_prompt(stem, opts, twk_closing)
        reason = str(rule["reason"])
        think = [
            f"Topik konstitusional: {rule['topic']}.",
            reason,
            f"Setelah memeriksa lima pilihan jawaban, pernyataan paling akurat adalah opsi {corr}.",
        ]
        steps = [
            reason,
            f"Pilihan yang paling tepat adalah {corr}.",
        ]
        ans = corr
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = list(rule["keywords"]) + [corr]  # type: ignore[arg-type]

    else:  # tkp
        scenarios = TKP_SCENARIOS[split]
        sc = scenarios[(idx // 3) % len(scenarios)]
        stem = str(sc["scenario"]).format(city=city, org=org, name=person)
        tkp_lead = {
            "train": " Langkah sikap profesional ASN yang paling tepat dan bernilai tertinggi (skor 5) adalah...",
            "validation": " Tindakan aparatur berintegritas berbobot poin maksimal (5) adalah...",
            "test": " Keputusan pelayanan aparatur negara berbobot penuh lima poin yakni...",
        }[split]
        stem += tkp_lead
        orig_opts = dict(sc["options"])  # type: ignore[arg-type]
        orig_scores = dict(sc["scores"])  # type: ignore[arg-type]
        # Shuffle options AND remap scores dictionary cleanly
        letters = ["A", "B", "C", "D", "E"]
        items = list(orig_opts.items())
        rng.shuffle(items)
        opts: dict[str, str] = {}
        mapped_scores: dict[str, int] = {}
        corr = ""
        for letter, (orig_k, text) in zip(letters, items):
            opts[letter] = text
            sc_val = int(orig_scores[orig_k])  # type: ignore[arg-type]
            mapped_scores[letter] = sc_val
            if sc_val == 5:
                corr = letter
        arch = f"cpns_{split}_tkp_{str(sc['aspect']).lower().replace(' ', '_')[:20]}"
        tkp_closing = {
            "train": "Pilih satu huruf opsi (A–E) dengan skor rubrik TKP tertinggi (5).",
            "validation": "Tentukan abjad A hingga E sesuai bobot tertinggi TKP.",
            "test": "Tuliskan abjad A sampai E yang mencerminkan perilaku paling optimal.",
        }[split]
        prompt = _render_mc_prompt(stem, opts, tkp_closing)
        reason = str(sc["reason"])
        think = [
            f"Aspek penilaian TKP ASN: {sc['aspect']}.",
            reason,
            f"Opsi dengan nilai rubrik penuh (skor 5) adalah {corr}.",
        ]
        steps = [
            reason,
            f"Opsi terbaik (skor 5) adalah {corr}.",
        ]
        ans = corr
        proof = {"kind": "option_rule", "correct_option": corr, "scores": mapped_scores}
        rubric = ["ASN", corr]

    return {
        "domain": "cpns_tiu_twk_tkp",
        "archetype": arch,
        "entities": [person, city, org],
        "question": prompt,
        "answer_type": "option" if ans in {"A", "B", "C", "D", "E"} else "number",
        "gold_answer": ans,
        "rubric_keywords": rubric,
        "response": _format_response(think, steps, ans),
        "proof_spec": proof,
    }


def build_skm_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    """Generate Kurikulum Merdeka STEM & Indonesian Economics/UMKM Tax sample."""
    names = SPLIT_NAMES[split]
    cities = SPLIT_CITIES[split]
    orgs = SPLIT_ORGS[split]
    person = rng.choice(names)
    city = rng.choice(cities)
    org = rng.choice(orgs)

    if split == "train":
        archetypes = ["skm_trn_phys_kinematics", "skm_trn_chem_molarity", "skm_trn_bio_monohybrid", "skm_trn_econ_bep"]
    elif split == "validation":
        archetypes = ["skm_val_phys_calorimetry", "skm_val_chem_ph", "skm_val_bio_testcross", "skm_val_econ_elasticity"]
    else:
        archetypes = [
            "skm_tst_phys_kwh_bill",
            "skm_tst_chem_limiting_mass",
            "skm_tst_bio_dihybrid_xlink",
            "skm_tst_econ_umkm_pph",
            "skm_tst_econ_pmk131_ppn",
        ]

    arch = archetypes[idx % len(archetypes)]

    if arch == "skm_trn_phys_kinematics":
        v0 = rng.choice([4, 6, 8, 10])
        a = rng.choice([2, 3, 4])
        t = rng.randint(4, 9)
        dist = v0 * t + (a * t * t) // 2
        if (a * t * t) % 2 != 0:
            t *= 2
            dist = v0 * t + (a * t * t) // 2
        prompt = (
            f"Dalam percobaan gerak lurus berubah beraturan di lab fisika {org} ({city}), sebuah troli bergerak dengan kecepatan awal "
            f"{v0} m/s dan percepatan konstan {a} m/s². Berapa meter jarak tempuh troli setelah {t} detik?"
        )
        ans = str(dist)
        think = [
            f"Gunakan persamaan GLBB: s = v0 * t + 1/2 * a * t^2.",
            f"s = {v0}*{t} + 0.5*{a}*{t}^2 = {v0*t} + {(a*t*t)//2} = {dist} meter.",
        ]
        steps = [
            f"Substitusi v0={v0} m/s, a={a} m/s², t={t} s ke s = v0·t + ½a·t².",
            f"Diperoleh jarak tempuh = {dist} meter.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(dist), "expr_den": "1", "format": "int"}
        rubric = [str(v0 * t), ans]

    elif arch == "skm_trn_chem_molarity":
        m1 = rng.choice([2, 4, 6])
        v1 = rng.choice([50, 100, 150])
        v2 = rng.choice([200, 300, 400, 500])
        while (m1 * v1) % v2 != 0:
            v2 += 50
            if v2 > 1000:
                m1, v1, v2 = 4, 100, 400
                break
        m2 = Fraction(m1 * v1, v2)
        prompt = (
            f"Asisten laboratorium {person} di {org} mengencerkan {v1} mL larutan HCl {m1} M dengan menambahkan akuades hingga "
            f"volume akhir tepat {v2} mL. Tentukan molaritas larutan HCl setelah pengenceran (dalam M, pecahan jika tidak bulat)."
        )
        ans = format_fraction_id(m2)
        think = [
            f"Hukum pengenceran: M1 * V1 = M2 * V2.",
            f"{m1} * {v1} = M2 * {v2} => M2 = {m1*v1}/{v2} = {ans} M.",
        ]
        steps = [
            f"Gunakan kekekalan jumlah mol: {m1} × {v1} = M2 × {v2}.",
            f"Molaritas akhir = {ans} M.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(m2.numerator), "expr_den": str(m2.denominator), "format": "fraction"}
        rubric = [str(m1 * v1), ans]

    elif arch == "skm_trn_bio_monohybrid":
        # Bb x Bb => 1 BB : 2 Bb : 1 bb => dominant phenotype 3/4 = 75%
        n_off = rng.choice([80, 120, 160, 200, 240])
        if idx % 2 == 0:
            exp_val = (3 * n_off) // 4
            trait = "berbiji bulat (genotipe dominan B_)"
            ratio_desc = "3/4"
            num_expr = 3 * n_off
        else:
            exp_val = n_off // 4
            trait = "berbiji keriput (homozigot resesif bb)"
            ratio_desc = "1/4"
            num_expr = n_off
        prompt = (
            f"Persilangan monohibrid dominan penuh di kebun biologi {org} ({city}) menyilangkan tanaman heterozigot Bb × Bb "
            f"dan menghasilkan tepat {n_off} keturunan F2. Menurut hukum Mendel I, berapa banyak keturunan yang diharapkan {trait}?"
        )
        ans = str(exp_val)
        think = [
            "Persilangan Bb x Bb menghasilkan rasio genotipe 1 BB : 2 Bb : 1 bb.",
            f"Proporsi fenotipe target = {ratio_desc}, sehingga jumlah harapan = {ratio_desc} * {n_off} = {exp_val}.",
        ]
        steps = [
            "Buat diagram Punnett Bb × Bb (1 BB : 2 Bb : 1 bb).",
            f"Kalikan proporsi {ratio_desc} dengan {n_off} keturunan = {exp_val}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(num_expr), "expr_den": "4", "format": "int"}
        rubric = ["BB", "Bb", ans]

    elif arch == "skm_trn_econ_bep":
        fc = rng.randint(5, 20) * 1_000_000
        vc = rng.randint(15, 35) * 1000
        margin = rng.choice([10_000, 20_000, 25_000])
        p_sell = vc + margin
        bep_units = fc // margin
        prompt = (
            f"Usaha kuliner {org} di {city} mencatat biaya tetap bulanan {format_idr(fc)}, biaya variabel {format_idr(vc)} per porsi, "
            f"dan harga jual {format_idr(p_sell)} per porsi. Berapa porsi minimum yang harus terjual agar mencapai titik impas (BEP unit)?"
        )
        ans = str(bep_units)
        think = [
            f"Margin kontribusi per porsi = P - VC = {p_sell} - {vc} = {margin}.",
            f"BEP (unit) = FC / (P - VC) = {fc} / {margin} = {bep_units} porsi.",
        ]
        steps = [
            f"Hitung margin kontribusi per unit: {format_idr(p_sell)} - {format_idr(vc)} = {format_idr(margin)}.",
            f"BEP unit = {fc} / {margin} = {bep_units} porsi.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(fc), "expr_den": str(margin), "format": "int"}
        rubric = [str(margin), ans]

    elif arch == "skm_val_phys_calorimetry":
        m1 = rng.choice([200, 300])
        t1 = rng.choice([20, 30])
        m2 = m1
        t2 = rng.choice([60, 80])
        t_mix = (m1 * t1 + m2 * t2) // (m1 + m2)
        prompt = (
            f"Di lab {org}, {m1} gram air bersuhu {t1}°C dicampur dengan {m2} gram air bersuhu {t2}°C tanpa kehilangan kalor. "
            f"Berapa °C suhu setimbang campuran berdasarkan Asas Black?"
        )
        ans = str(t_mix)
        think = [
            f"Asas Black (kalor jenis sama): m1(T_mix - {t1}) = m2({t2} - T_mix).",
            f"Karena m1 = m2 = {m1}, T_mix = ({t1} + {t2}) / 2 = {t_mix}°C.",
        ]
        steps = [
            f"Terapkan Asas Black m1·ΔT1 = m2·ΔT2 sehingga T_mix = {t_mix}°C.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(m1 * t1 + m2 * t2), "expr_den": str(m1 + m2), "format": "int"}
        rubric = ["Asas Black", ans]

    elif arch == "skm_val_chem_ph":
        exp_val = rng.choice([1, 2, 3])
        # [H+] = 10^-exp_val M => pH = exp_val
        conc_str = f"10^(-{exp_val})"
        prompt = (
            f"Sebuah sampel larutan asam kuat HCl di {org} memiliki konsentrasi ion H+ sebesar {conc_str} M. "
            f"Berapakah nilai pH larutan tersebut?"
        )
        ans = str(exp_val)
        think = [
            f"pH = -log10([H+]) = -log10(10^(-{exp_val})) = {exp_val}.",
        ]
        steps = [
            f"Substitusi [H+] = {conc_str} M ke rumus pH = -log10([H+]) = {exp_val}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(exp_val), "expr_den": "1", "format": "int"}
        rubric = ["log10", ans]

    elif arch == "skm_val_bio_testcross":
        # BbKk x bbkk -> 4 phenotypes in 1:1:1:1 -> 1/4 = 25%
        n_tot = rng.choice([80, 120, 160])
        ans_val = n_tot // 4
        prompt = (
            f"Uji silang (testcross) dihibrid bebas BbKk × bbkk di {org} menghasilkan {n_tot} keturunan. "
            f"Berapa jumlah keturunan bergenotipe double resesif bbkk yang diharapkan?"
        )
        ans = str(ans_val)
        think = [
            "Gamet dari BbKk = {BK, Bk, bK, bk} (masing-masing 1/4), gamet dari bbkk = {bk} (1).",
            f"Peluang bbkk = 1/4, sehingga harapan jumlah = 1/4 * {n_tot} = {ans_val}.",
        ]
        steps = [
            f"Testcross dihibrid menghasilkan rasio 1:1:1:1; seperempat dari {n_tot} adalah {ans_val}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(n_tot), "expr_den": "4", "format": "int"}
        rubric = ["1/4", ans]

    elif arch == "skm_val_econ_elasticity":
        dp = rng.choice([10, 20])
        dq = rng.choice([20, 30, 40])
        e_val = Fraction(dq, dp)
        prompt = (
            f"Ketika harga barang di {org} turun {dp}%, jumlah barang yang diminta meningkat {dq}%. "
            f"Berapa nilai mutlak koefisien elastisitas harga permintaan |Ed|?"
        )
        ans = format_fraction_id(e_val)
        think = [
            f"|Ed| = |%ΔQ / %ΔP| = {dq}% / {dp}% = {ans}.",
        ]
        steps = [
            f"Bagi perubahan persentase kuantitas ({dq}%) dengan perubahan harga ({dp}%) = {ans}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(e_val.numerator), "expr_den": str(e_val.denominator), "format": "fraction"}
        rubric = [ans]

    elif arch == "skm_tst_phys_kwh_bill":
        # Unseen Test Archetype 1: Electrical power (Watt -> kWh) * days * PLN tariff Rp
        watts = rng.choice([250, 400, 500, 1000])
        qty = rng.choice([2, 3, 4])
        hours_day = rng.choice([5, 6, 8, 10])
        days = 30
        tariff = rng.choice([1400, 1500, 1600])
        # kWh = watts * qty * hours_day * days / 1000
        energy_wh = watts * qty * hours_day * days
        assert energy_wh % 1000 == 0
        kwh = energy_wh // 1000
        cost = kwh * tariff
        prompt = (
            f"Bengkel vokasi di {city} menyalakan {qty} unit mesin pengering berdaya masing-masing {watts} Watt selama {hours_day} jam setiap hari "
            f"dalam sebulan ({days} hari). Jika tarif listrik PLN sebesar {format_idr(tariff)} per kWh, berapa total biaya listrik mesin tersebut dalam 30 hari? (dalam Rupiah)"
        )
        ans = format_idr(cost)
        think = [
            f"Daya total = {qty} * {watts} W = {qty * watts} W = {Fraction(qty * watts, 1000)} kW.",
            f"Energi selama {days} hari = ({qty * watts} * {hours_day} * {days}) / 1000 = {kwh} kWh.",
            f"Biaya = {kwh} * {tariff} = {cost} ({ans}).",
        ]
        steps = [
            f"Konversi total pemakaian energi ke kWh: ({qty} × {watts} × {hours_day} × {days}) / 1000 = {kwh} kWh.",
            f"Kalikan dengan tarif {format_idr(tariff)}/kWh menghasilkan {ans}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(cost), "expr_den": "1", "format": "idr"}
        rubric = [str(kwh), ans]

    elif arch == "skm_tst_chem_limiting_mass":
        # Unseen Test Archetype 2: Limiting reagent stoichiometry: N2 (Mr=28) + 3 H2 (Mr=2) -> 2 NH3 (Mr=17)
        mol_n2 = rng.choice([2, 3, 4])
        mol_h2 = rng.choice([3, 6, 9, 12])
        mass_n2 = mol_n2 * 28
        mass_h2 = mol_h2 * 2
        # Limiting: min(mol_n2 / 1, mol_h2 / 3)
        rxn_extent = min(Fraction(mol_n2, 1), Fraction(mol_h2, 3))
        mol_nh3 = 2 * rxn_extent
        mass_nh3 = mol_nh3 * 17
        assert mass_nh3.denominator == 1
        ans_val = int(mass_nh3)
        limiter = "H2" if Fraction(mol_h2, 3) <= Fraction(mol_n2, 1) else "N2"
        prompt = (
            f"Dalam reaktor sintesis amonia (N₂ + 3H₂ → 2NH₃) di laboratorium {org} ({city}), direaksikan {mass_n2} gram gas N₂ (Ar N = 14) "
            f"dengan {mass_h2} gram gas H₂ (Ar H = 1). Tentukan massa maksimum gas NH₃ (dalam gram) yang terbentuk berdasarkan pereaksi pembatas!"
        )
        ans = str(ans_val)
        think = [
            f"Mr N2 = 28 => mol N2 = {mass_n2}/28 = {mol_n2} mol.",
            f"Mr H2 = 2 => mol H2 = {mass_h2}/2 = {mol_h2} mol.",
            f"Uji pembatas: N2/1 = {mol_n2}, H2/3 = {format_fraction_id(Fraction(mol_h2, 3))}. Pereaksi pembatas adalah {limiter} (faktor reaksi = {format_fraction_id(rxn_extent)}).",
            f"Mol NH3 = 2 * {format_fraction_id(rxn_extent)} = {format_fraction_id(mol_nh3)} mol. Mr NH3 = 14 + 3 = 17 => massa = {ans_val} gram.",
        ]
        steps = [
            f"Hitung mol awal: n(N₂) = {mol_n2} mol dan n(H₂) = {mol_h2} mol.",
            f"Tentukan pereaksi pembatas ({limiter}) dengan faktor {format_fraction_id(rxn_extent)}, menghasilkan {format_fraction_id(mol_nh3)} mol NH₃.",
            f"Konversi ke massa (Mr NH₃ = 17): {ans_val} gram.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(ans_val), "expr_den": "1", "format": "int"}
        rubric = [str(mol_n2), str(mol_h2), "17", ans]

    elif arch == "skm_tst_bio_dihybrid_xlink":
        # Unseen Test Archetype 3: X-linked recessive inheritance OR dihybrid BbKk x Bbkk specific phenotype fraction
        if idx % 2 == 0:
            # BbKk x Bbkk -> probability of (B_ kk): P(B_) = 3/4, P(kk) = 1/2 => 3/8
            prob = Fraction(3, 8)
            prompt = (
                f"Persilangan tanaman kacang di {org} ({city}) antara induk bergenotipe BbKk dan Bbkk (B = bulat dominan terhadap b = keriput; "
                f"K = kuning dominan terhadap k = hijau, kedua gen terpaut bebas) menghasilkan keturunan F1. "
                f"Nyatakan peluang dalam pecahan paling sederhana munculnya keturunan berfenotipe bulat hijau!"
            )
            ans = format_fraction_id(prob)
            think = [
                "Pisahkan persilangan tiap lokus bebas: (Bb x Bb) dan (Kk x kk).",
                "Peluang bulat (B_) dari Bb x Bb adalah 3/4.",
                "Peluang hijau (kk) dari Kk x kk adalah 1/2.",
                "Peluang bulat hijau (B_kk) = (3/4) * (1/2) = 3/8.",
            ]
            steps = [
                "Hitung peluang masing-masing sifat bebas: P(bulat B_) = 3/4 dan P(hijau kk) = 1/2.",
                "Kalikan kedua peluang bebas sehingga hasilnya 3/8.",
            ]
            proof = {"kind": "arith_expr", "expr_num": "3", "expr_den": "8", "format": "fraction"}
            rubric = ["3/4", "1/2", "3/8"]
        else:
            # X-linked carrier mother X^H X^h x healthy father X^H Y -> probability of affected son X^h Y among all children = 1/4
            prob = Fraction(1, 4)
            prompt = (
                f"Seorang ibu pembawa sifat (carrier) hemofilia bergenotipe XᴴXʰ menikah dengan seorang ayah normal XᴴY. "
                f"Dari seluruh kemungkinan kelahiran anak (tanpa mengetahui jenis kelamin terlebih dahulu), berapa peluang anak tersebut berjenis kelamin laki-laki penderita hemofilia (XʰY) dalam bentuk pecahan sederhana?"
            )
            ans = format_fraction_id(prob)
            think = [
                "Gamet ibu = {X^H, X^h} (masing-masing 1/2); gamet ayah = {X^H, Y} (masing-masing 1/2).",
                "Empat kombinasi sama besar: X^H X^H, X^H X^h, X^H Y, X^h Y.",
                "Hanya 1 dari 4 kombinasi yang berupa anak laki-laki hemofilia (X^h Y), yakni 1/4.",
            ]
            steps = [
                "Daftar keempat genotipe anak yang mungkin: XᴴXᴴ, XᴴXʰ, XᴴY, dan XʰY.",
                "Peluang XʰY di antara seluruh anak = 1/4.",
            ]
            proof = {"kind": "arith_expr", "expr_num": "1", "expr_den": "4", "format": "fraction"}
            rubric = ["XᴴY", "1/4"]

    elif arch == "skm_tst_econ_umkm_pph":
        # Unseen Test Archetype 4: PP 55/2022 PPh Final UMKM 0.5% Orang Pribadi crossing Rp500 juta threshold!
        m1 = rng.choice([180, 200, 220]) * 1_000_000
        m2 = rng.choice([200, 220, 240]) * 1_000_000
        m3 = rng.choice([160, 180, 200]) * 1_000_000
        m4 = rng.choice([100, 120, 140]) * 1_000_000
        revs = [m1, m2, m3, m4]
        res = compute_umkm_pph_final(revs, is_orang_pribadi=True)
        ans = format_idr(res["total_tax"])
        prompt = (
            f"Pengusaha UMKM Orang Pribadi {person} pemilik {org} di {city} menggunakan skema PPh Final UMKM 0,5% sesuai PP Nomor 55 Tahun 2022 "
            f"(dengan batas peredaran bruto tidak kena pajak Rp500.000.000 per tahun pajak bagi WP OP). "
            f"Omzet kumulatif per kuartal berturut-turut pada tahun berjalan adalah: Q1 = {format_idr(m1)}, Q2 = {format_idr(m2)}, Q3 = {format_idr(m3)}, dan Q4 = {format_idr(m4)}. "
            f"Hitung total PPh Final UMKM terutang selama satu tahun penuh dalam Rupiah."
        )
        think = [
            "Sesuai PP 55/2022, WP Orang Pribadi UMKM tidak dikenai PPh Final 0,5% atas bagian omzet sampai Rp500.000.000 setahun.",
            f"Total omzet tahunan = {m1} + {m2} + {m3} + {m4} = {res['total_omzet']}.",
            f"Bagian omzet kena pajak = {res['total_omzet']} - 500.000.000 = {res['taxable_omzet']}.",
            f"PPh Final terutang = 0,5% * {res['taxable_omzet']} = {res['total_tax']} ({ans}).",
        ]
        steps = [
            f"Jumlahkan omzet tahunan: {format_idr(res['total_omzet'])}.",
            f"Kurangi batas bebas pajak WP OP Rp500.000.000 sehingga DPP omzet kena pajak = {format_idr(res['taxable_omzet'])}.",
            f"Kalikan 0,5% memperoleh total PPh Final = {ans}.",
        ]
        proof = {"kind": "umkm_pph", "revenues": revs, "is_op": True}
        rubric = ["500.000.000", str(res["taxable_omzet"]), ans]

    else:  # skm_tst_econ_pmk131_ppn
        # Unseen Test Archetype 5: PMK 131/2024 mixed invoice (non-mewah 11% effective via 11/12*12%, mewah 12%, pokok 0%)
        non_mewah = [rng.choice([10, 20, 30, 40]) * 1_000_000]
        mewah = [rng.choice([50, 100]) * 1_000_000] if idx % 2 == 0 else []
        bebas = [rng.choice([5, 10, 15]) * 1_000_000]
        res = compute_pmk131_ppn(non_mewah, mewah, bebas)
        ask_total = (idx % 3 == 0)
        field = "total_tagihan" if ask_total else "total_ppn"
        ans = format_idr(res[field])
        mewah_clause = (
            f"- 1 unit barang mewah tergolong PPnBM seharga {format_idr(mewah[0])}\n"
            if mewah
            else ""
        )
        tanya = "total nilai tagihan akhir (harga barang + seluruh PPN)" if ask_total else "total PPN terutang pada faktur tersebut"
        prompt = (
            f"Berdasarkan ketentuan PMK 131 Tahun 2024 (BKP tergolong mewah tarif efektif 12%, BKP non-mewah menggunakan DPP nilai lain 11/12 sehingga "
            f"tarif efektif 11%, dan kebutuhan pokok bebas PPN 0%), {org} di {city} menerbitkan transaksi rinci:\n"
            f"- Peralatan kantor BKP non-mewah senilai {format_idr(non_mewah[0])}\n"
            f"{mewah_clause}"
            f"- Beras serta telur kebutuhan pokok senilai {format_idr(bebas[0])}\n"
            f"Hitung {tanya} dalam Rupiah!"
        )
        think = [
            f"Sesuai PMK 131 Tahun 2024, BKP non-mewah: 12% * (11/12) * {non_mewah[0]} = 11% * {non_mewah[0]} = {res['ppn_non_mewah']}.",
            f"BKP mewah: 12% * {res['dpp_mewah']} = {res['ppn_mewah']}.",
            f"Kebutuhan pokok (beras/telur): bebas PPN = 0.",
            f"Total PPN = {res['total_ppn']}; Total tagihan = {res['total_tagihan']}.",
        ]
        steps = [
            f"Terapkan PMK 131/2024 untuk PPN non-mewah (tarif efektif 11%): {format_idr(res['ppn_non_mewah'])}.",
            f"Hitung PPN barang mewah (12%): {format_idr(res['ppn_mewah'])}, dan kebutuhan pokok = Rp0.",
            f"Maka {tanya} adalah {ans}.",
        ]
        proof = {"kind": "pmk131_ppn", "non_mewah": non_mewah, "mewah": mewah, "bebas": bebas, "field": field}
        rubric = ["PMK 131", str(res["ppn_non_mewah"]), ans]

    return {
        "domain": "sains_kurikulum_merdeka",
        "archetype": arch,
        "entities": [person, city, org],
        "question": prompt,
        "answer_type": "idr" if ans.startswith("Rp") else "number",
        "gold_answer": ans,
        "rubric_keywords": rubric,
        "response": _format_response(think, steps, ans),
        "proof_spec": proof,
    }


def build_abstention_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    """Generate provably underdetermined or contradictory problems requiring pedagogical abstention."""
    names = SPLIT_NAMES[split]
    cities = SPLIT_CITIES[split]
    orgs = SPLIT_ORGS[split]
    n1, n2 = rng.sample(names, 2)
    city = rng.choice(cities)
    org = rng.choice(orgs)

    if split == "train":
        archetypes = ["abs_trn_underdetermined_linear", "abs_trn_contradictory_subset", "abs_trn_missing_tax_rate"]
    elif split == "validation":
        archetypes = ["abs_val_impossible_triangle", "abs_val_missing_initial_state"]
    else:
        archetypes = [
            "abs_tst_singular_matrix",
            "abs_tst_conservation_contradiction",
            "abs_tst_ambiguous_circuit_genetics",
            "abs_tst_consequent_fallacy",
        ]

    arch = archetypes[idx % len(archetypes)]
    final_tag = "TIDAK DAPAT DITENTUKAN"

    if arch == "abs_trn_underdetermined_linear":
        a, b = rng.randint(2, 5), rng.randint(3, 6)
        tot = rng.randint(40, 90) * 1000
        res = solve_and_verify_linear_system([[a, b]], [tot], target_idx=0)
        assert res["status"] == "underdetermined" and not res["target_unique"]
        prompt = (
            f"Di kantin {org} ({city}), {n1} membayar tepat {format_idr(tot)} untuk {a} porsi soto dan {b} gelas es teh. "
            f"Tidak ada nota transaksi lain yang menyebutkan harga satuan masing-masing menu. "
            f"Berapakah harga pasti 1 porsi soto?"
        )
        think = [
            f"Diberikan hanya satu persamaan linear ({a}x + {b}y = {tot}) untuk dua variabel bebas tidak diketahui (x, y).",
            "Sistem persamaan linear ini underdetermined (rank = 1 < jumlah variabel = 2), sehingga terdapat tak hingga banyak pasangan (x, y) yang memenuhi.",
            "Oleh karena itu, nilai x tidak dapat ditentukan secara unik.",
        ]
        steps = [
            f"Satu persamaan {a}x + {b}y = {tot} memuat dua variabel (x dan y) tanpa persamaan kedua.",
            "Karena banyak pasangan solusi valid menghasilkan nilai x yang berbeda, harga 1 porsi soto tidak dapat ditentukan secara unik.",
        ]
        proof = {"kind": "linear_system", "A": [[a, b]], "b": [tot], "target_idx": 0, "expect_unsolvable": True}
        rubric = ["dua variabel", "satu persamaan", final_tag]

    elif arch == "abs_trn_contradictory_subset":
        tot = rng.randint(30, 40)
        like_a = tot - 2
        like_b = tot - 3
        both = 5  # Total in A u B = like_a + like_b - both > tot! Contradiction!
        assert like_a + like_b - both > tot
        prompt = (
            f"Sebuah kelas di {org} ({city}) dilaporkan berjumlah tepat {tot} siswa. Catatan ketua kelas menyebutkan bahwa "
            f"{like_a} siswa gemar matematika, {like_b} siswa gemar fisika, dan tepat {both} siswa menyukai kedua pelajaran tersebut. "
            f"Berapakah jumlah siswa yang hanya gemar kimia di luar kedua kelompok itu?"
        )
        think = [
            f"Periksa konsistensi inklusi-eksklusi: |M u F| = |M| + |F| - |M n F| = {like_a} + {like_b} - {both} = {like_a + like_b - both}.",
            f"Padahal jumlah total siswa dalam kelas hanyalah {tot} (< {like_a + like_b - both}), suatu kontradiksi logis.",
            "Karena premis soal saling bertentangan (himpunan kosong/inkonsisten), soal tidak memiliki solusi valid.",
        ]
        steps = [
            f"Hitung gabungan minimal siswa: {like_a} + {like_b} - {both} = {like_a + like_b - both} siswa.",
            f"Angka tersebut melampaui total populasi kelas ({tot} siswa), sehingga premis soal kontradiktif dan jawaban tidak dapat ditentukan.",
        ]
        proof = {"kind": "abstention_rule", "check": "conservation", "parts": [like_a + like_b - both], "total": tot}
        rubric = ["kontradiksi", str(like_a + like_b - both), final_tag]

    elif arch == "abs_trn_missing_tax_rate":
        omzet = rng.randint(420, 480) * 1_000_000
        prompt = (
            f"Sebuah entitas usaha di {city} membukukan omzet kumulatif {format_idr(omzet)} pada tahun berjalan. "
            f"Laporan tersebut tidak mencantumkan apakah entitas berstatus Wajib Pajak Orang Pribadi UMKM atau PT Badan serta tidak menyebut apakah memanfaatkan fasilitas PP 55/2022 atau tarif umum Pasal 17 UU PPh. "
            f"Hitung nilai pasti PPh terutang usaha tersebut tahun ini!"
        )
        think = [
            "Untuk menghitung PPh terutang secara pasti, status subjek pajak (WP OP dengan bebas omzet Rp500 jt vs WP Badan tanpa ambang Rp500 jt) serta skema tarif (PPh Final 0,5% vs PPh Badan dari laba bersih yang belum diketahui biayanya) wajib diketahui.",
            "Karena informasi status badan hukum dan laba bersih/skema pajak tidak tersedia, perhitungan pajak memiliki lebih dari satu hasil sah yang berbeda.",
        ]
        steps = [
            "Identifikasi parameter hilang: status WP (Orang Pribadi vs Badan) serta dasar pengenaan pajak (omzet vs laba bersih).",
            "Tanpa kepastian kedua syarat regulasi tersebut, nominal pajak tidak dapat ditentukan secara unik.",
        ]
        proof = {"kind": "abstention_rule", "check": "ambiguous_two_assignments", "val1": 0, "val2": int(omzet * 0.005)}
        rubric = ["status", "informasi", final_tag]

    elif arch == "abs_val_impossible_triangle":
        a = rng.randint(4, 8)
        b = rng.randint(5, 9)
        c = a + b + rng.randint(2, 5)
        prompt = (
            f"Diketahui sebuah segitiga ABC di modul geometri {org} memiliki panjang sisi AB = {a} cm, BC = {b} cm, dan AC = {c} cm. "
            f"Hitung luas segitiga ABC tersebut dalam cm²!"
        )
        think = [
            f"Uji ketaksamaan segitiga: syarat eksistensi segitiga adalah jumlah dua sisi terpendek harus lebih besar dari sisi terpanjang.",
            f"Di sini AB + BC = {a} + {b} = {a + b} <= {c} = AC.",
            "Ketiga ruas garis tidak mungkin membentuk segitiga tertutup, sehingga luasnya tidak terdefinisi.",
        ]
        steps = [
            f"Periksa ketaksamaan segitiga: {a} + {b} = {a + b} ≤ {c}.",
            "Karena melanggar syarat eksistensi segitiga, bangun datar tersebut mustahil terbentuk.",
        ]
        proof = {"kind": "abstention_rule", "check": "triangle", "sides": [a, b, c]}
        rubric = ["ketaksamaan segitiga", final_tag]

    elif arch == "abs_val_missing_initial_state":
        spent = rng.randint(50, 150) * 1000
        prompt = (
            f"{n1} membelanjakan uang sakunya sebesar {format_idr(spent)} di {org} ({city}) untuk perlengkapan sekolah. "
            f"Tidak disebutkan berapa total uang saku awal yang dibawa {n1}. Berapakah sisa uang {n1} setelah berbelanja?"
        )
        think = [
            f"Sisa = Uang Awal - {spent}.",
            "Nilai Uang Awal tidak dicantumkan dalam soal (variabel bebas tidak dibatasi), sehingga sisa uang tidak dapat ditentukan.",
        ]
        steps = [
            f"Diketahui pengeluaran = {format_idr(spent)}, namun saldo awal tidak diberikan.",
            "Karena kekurangan premis awal, sisa uang tidak dapat ditentukan.",
        ]
        proof = {"kind": "abstention_rule", "check": "ambiguous_two_assignments", "val1": 10000, "val2": 50000}
        rubric = ["awal", final_tag]

    elif arch == "abs_tst_singular_matrix":
        # Unseen Test Archetype 1: Two linearly dependent equations (k * row1 == row2)!
        a1, b1 = rng.randint(2, 4), rng.randint(3, 5)
        k = rng.choice([2, 3])
        px_ex, py_ex = 10_000, 15_000
        c1 = a1 * px_ex + b1 * py_ex
        a2, b2, c2 = k * a1, k * b1, k * c1
        res = solve_and_verify_linear_system([[a1, b1], [a2, b2]], [c1, c2], target_idx=0)
        assert res["status"] == "underdetermined" and not res["target_unique"]
        prompt = (
            f"Dalam catatan transaksi koperasi {org} ({city}), paket A berisi {a1} rim kertas dan {b1} botol tinta berharga total {format_idr(c1)}. "
            f"Sementara paket B berisi {a2} rim kertas dan {b2} botol tinta berharga total {format_idr(c2)}. "
            f"Berapakah harga pasti 1 rim kertas dari kedua data paket tersebut?"
        )
        think = [
            f"Persamaan (1): {a1}x + {b1}y = {c1}.",
            f"Persamaan (2): {a2}x + {b2}y = {c2}, yang ternyata tepat {k} kali Persamaan (1).",
            "Kedua persamaan bergantung linear (matriks koefisien singular, rank = 1 < 2 variabel), sehingga tidak memberi informasi baru dan solusi x tidak tunggal.",
        ]
        steps = [
            f"Amati bahwa persamaan kedua ({a2}x + {b2}y = {c2}) hanyalah kelipatan {k}× dari persamaan pertama ({a1}x + {b1}y = {c1}).",
            "Karena sistem bergantung linear (singular) dengan derajat kebebasan 1, harga 1 rim kertas tidak dapat ditentukan secara unik.",
        ]
        proof = {"kind": "linear_system", "A": [[a1, b1], [a2, b2]], "b": [c1, c2], "target_idx": 0, "expect_unsolvable": True}
        rubric = ["kelipatan", "bergantung linear", final_tag]

    elif arch == "abs_tst_conservation_contradiction":
        # Unseen Test Archetype 2: Mass / budget conservation violation
        total_budget = rng.randint(80, 120) * 1_000_000
        part1 = int(total_budget * 0.6)
        part2 = int(total_budget * 0.55)
        assert part1 + part2 > total_budget
        prompt = (
            f"Divisi riset {org} di {city} memiliki total anggaran mutlak {format_idr(total_budget)} tanpa sumber dana tambahan. "
            f"Laporan realisasi mencatat tepat {format_idr(part1)} habis untuk peralatan lab dan tepat {format_idr(part2)} habis untuk honorarium tim (keduanya saling terpisah). "
            f"Berapakah sisa dana yang belum terpakai?"
        )
        think = [
            f"Jumlah pengeluaran wajib = {part1} + {part2} = {part1 + part2}.",
            f"Nilai tersebut melebihi pagu mutlak anggaran {total_budget} tanpa adanya dana tambahan, sehingga sisa dana menjadi negatif ({total_budget - (part1 + part2)}) dan melanggar kendala anggaran.",
            "Premis soal inkonsisten / kontradiktif.",
        ]
        steps = [
            f"Total pengeluaran yang diklaim ({format_idr(part1 + part2)}) melampaui total anggaran mutlak ({format_idr(total_budget)}).",
            "Karena premis saling berkontradiksi secara matematis, jawaban valid tidak dapat ditentukan.",
        ]
        proof = {"kind": "abstention_rule", "check": "conservation", "parts": [part1, part2], "total": total_budget}
        rubric = ["melampaui", "kontradiksi", final_tag]

    elif arch == "abs_tst_ambiguous_circuit_genetics":
        # Unseen Test Archetype 3: Ambiguous resistor topology (series vs parallel unstated)
        r1 = rng.choice([4, 6, 12])
        r2 = rng.choice([4, 6, 12])
        r_series = r1 + r2
        r_par = Fraction(r1 * r2, r1 + r2)
        prompt = (
            f"Dalam modul praktikum {org} di {city}, {n1} menghubungkan dua buah resistor masing-masing bernilai {r1} Ohm dan {r2} Ohm "
            f"ke sebuah sumber tegangan DC, namun gambar rangkaian maupun keterangan apakah kedua resistor dipasang secara seri atau paralel tidak tercantum. "
            f"Tentukan nilai pasti hambatan pengganti total rangkaian tersebut!"
        )
        think = [
            f"Jika dirangkai seri: R_total = {r1} + {r2} = {r_series} Ohm.",
            f"Jika dirangkai paralel: R_total = ({r1}*{r2})/({r1}+{r2}) = {format_fraction_id(r_par)} Ohm.",
            "Karena topologi koneksi (seri atau paralel) tidak dinyatakan dan kedua konfigurasi memberi hambatan berbeda, hambatan pengganti tidak tunggal.",
        ]
        steps = [
            f"Susunan seri menghasilkan {r_series} Ω, sedangkan susunan paralel menghasilkan {format_fraction_id(r_par)} Ω.",
            "Tanpa informasi konfigurasi seri atau paralel, hambatan pengganti tidak dapat ditentukan.",
        ]
        proof = {"kind": "abstention_rule", "check": "ambiguous_two_assignments", "val1": r_series, "val2": float(r_par)}
        rubric = ["seri", "paralel", final_tag]

    else:  # abs_tst_consequent_fallacy
        # Unseen Test Archetype 4: Affirming the consequent fallacy (P -> Q, Q true => P undetermined!)
        res = solve_propositional_entailment(
            ["A", "B"],
            [lambda e: (not e["A"]) or e["B"], lambda e: e["B"]],
            lambda e: e["A"],
        )
        assert res["status"] == "underdetermined"
        prompt = (
            f"Aturan operasional {org} di {city} berbunyi: \"Jika server cadangan mengalami kelebihan beban, maka lampu indikator ruang kontrol menyala merah.\" "
            f"Pada inspeksi sore ini, {n1} melihat lampu indikator ruang kontrol menyala merah (tanpa memeriksa log penyebab lain). "
            f"Apakah dapat dipastikan server cadangan sedang mengalami kelebihan beban? Jika tidak dapat disimpulkan secara deduktif, nyatakan tidak dapat ditentukan."
        )
        think = [
            "Bentuk logika: P (kelebihan beban) -> Q (lampu merah). Premis observasi: Q bernilai benar.",
            "Mengambil kesimpulan P dari (P -> Q) dan Q merupakan sesat pikir menegaskan konsekuen (affirming the consequent), sebab lampu merah bisa menyala akibat penyebab lain (misal uji lampu atau gangguan daya).",
            "Pada tabel kebenaran: baik (P=Benar, Q=Benar) maupun (P=Salah, Q=Benar) sama-sama memenuhi premis. Jadi status P tidak dapat ditentukan.",
        ]
        steps = [
            "Dari implikasi P -> Q dan fakta Q, logika deduktif tidak mengizinkan penarikan kesimpulan P (sesat pikir menegaskan konsekuen).",
            "Karena P bisa bernilai benar maupun salah tanpa melanggar premis, kebenarannya tidak dapat ditentukan.",
        ]
        proof = {"kind": "abstention_rule", "check": "consequent_fallacy"}
        rubric = ["menegaskan konsekuen", "penyebab lain", final_tag]

    return {
        "domain": "pedagogi_abstention",
        "archetype": arch,
        "entities": [n1, n2, city, org],
        "question": prompt,
        "answer_type": "abstention",
        "gold_answer": final_tag,
        "rubric_keywords": rubric,
        "response": _format_response(think, steps, final_tag),
        "proof_spec": proof,
    }
