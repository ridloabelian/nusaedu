"""Problem builders for UTBK Penalaran Matematika, Literasi/Penalaran Umum, and OSN Logika."""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Any

from .contexts import SPLIT_CITIES, SPLIT_NAMES, SPLIT_ORGS
from .solver import (
    format_fraction_id,
    format_idr,
    solve_and_verify_linear_system,
    solve_crt_congruences,
    solve_propositional_entailment,
    solve_quadratic_integer,
    verify_sample_proof,
)


def _format_response(think_lines: list[str], steps: list[str], final_answer: str) -> str:
    think_body = "\n".join(think_lines)
    pembahasan = "\n".join(f"{idx}. {step}" for idx, step in enumerate(steps, start=1))
    return f"<think>\n{think_body}\n</think>\n\nPembahasan:\n{pembahasan}\n\nJawaban Akhir: {final_answer}"


def _shuffle_options(
    rng: random.Random, options_map: dict[str, str], correct_key: str
) -> tuple[dict[str, str], str]:
    letters = ["A", "B", "C", "D", "E"]
    items = [(k, v) for k, v in options_map.items()]
    rng.shuffle(items)
    new_opts: dict[str, str] = {}
    new_correct = ""
    for letter, (orig_k, text) in zip(letters, items):
        new_opts[letter] = text
        if orig_k == correct_key:
            new_correct = letter
    return new_opts, new_correct


def _render_mc_prompt(stem: str, options: dict[str, str], closing: str) -> str:
    opt_block = "\n".join(f"{k}. {options[k]}" for k in ("A", "B", "C", "D", "E"))
    return f"{stem}\n\n{opt_block}\n\n{closing}"


def build_utbk_pm_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    """Generate one solver-verified UTBK Penalaran Matematika item with split-disjoint archetypes."""
    names = SPLIT_NAMES[split]
    cities = SPLIT_CITIES[split]
    orgs = SPLIT_ORGS[split]
    n1, n2 = rng.sample(names, 2)
    city = rng.choice(cities)
    org = rng.choice(orgs)

    if split == "train":
        archetypes = [
            "pm_trn_linear_system",
            "pm_trn_arith_series",
            "pm_trn_discount_tax",
            "pm_trn_work_rate",
            "pm_trn_mixture_ratio",
            "pm_trn_quadratic_area",
        ]
    elif split == "validation":
        archetypes = [
            "pm_val_geom_growth",
            "pm_val_relative_speed",
            "pm_val_weighted_avg",
        ]
    else:
        archetypes = [
            "pm_tst_installment_profit",
            "pm_tst_harmonic_roundtrip",
            "pm_tst_venn_inclusion",
            "pm_tst_cylinder_volume_scale",
        ]

    arch = archetypes[idx % len(archetypes)]

    if arch == "pm_trn_linear_system":
        px = rng.randint(4, 18) * 1000
        py = rng.randint(5, 22) * 1000
        while px == py:
            py += 2000
        a1, b1 = rng.randint(2, 5), rng.randint(1, 4)
        a2, b2 = a1 + 1, b1 + rng.randint(1, 3)
        while a1 * b2 == a2 * b1:
            b2 += 1
        c1 = a1 * px + b1 * py
        c2 = a2 * px + b2 * py
        q_x, q_y = rng.randint(2, 5), rng.randint(2, 5)
        ans_val = q_x * px + q_y * py
        res = solve_and_verify_linear_system([[a1, b1], [a2, b2]], [c1, c2])
        assert res["solution"] == [Fraction(px), Fraction(py)]
        prompt = (
            f"Di {org} kota {city}, {n1} membeli {a1} buku tulis dan {b1} pena seharga {format_idr(c1)}. "
            f"Pada hari yang sama, {n2} membeli {a2} buku tulis dan {b2} pena dengan merek identik seharga {format_idr(c2)}. "
            f"Berapakah total harga yang harus dibayar untuk {q_x} buku tulis dan {q_y} pena? Berikan jawaban dalam format Rupiah."
        )
        ans = format_idr(ans_val)
        think = [
            f"Misalkan harga 1 buku tulis = x dan harga 1 pena = y.",
            f"Persamaan (1): {a1}x + {b1}y = {c1}.",
            f"Persamaan (2): {a2}x + {b2}y = {c2}.",
            f"Dengan eliminasi sistem linear diperoleh x = {px} dan y = {py}.",
            f"Cek persamaan (1): {a1}({px}) + {b1}({py}) = {c1}, cocok.",
            f"Cek persamaan (2): {a2}({px}) + {b2}({py}) = {c2}, cocok.",
            f"Nilai yang ditanya: {q_x}({px}) + {q_y}({py}) = {ans_val}, yaitu {ans}.",
        ]
        steps = [
            f"Susun sistem persamaan linear: {a1}x + {b1}y = {c1} dan {a2}x + {b2}y = {c2}.",
            f"Selesaikan untuk memperoleh harga satuan: x = {format_idr(px)} dan y = {format_idr(py)}.",
            f"Hitung total belanja {q_x}x + {q_y}y = {ans}.",
        ]
        proof = {
            "kind": "linear_system",
            "A": [[a1, b1], [a2, b2]],
            "b": [c1, c2],
            "linear_comb": [q_x, q_y],
            "format": "idr",
        }
        rubric = [str(px), str(py), ans]

    elif arch == "pm_trn_arith_series":
        a0 = rng.randint(15, 45) * 1000
        diff = rng.randint(3, 12) * 1000
        n_terms = rng.randint(8, 16)
        total = n_terms * (2 * a0 + (n_terms - 1) * diff) // 2
        prompt = (
            f"{n1} menabung secara rutin untuk persiapan kuliah di {city}. Pada minggu ke-1 ia menyisihkan {format_idr(a0)}, "
            f"dan setiap minggu berikutnya jumlah tabungan bertambah tetap sebesar {format_idr(diff)} dibanding minggu sebelumnya. "
            f"Berapa akumulasi seluruh tabungan {n1} tepat setelah menabung pada minggu ke-{n_terms}? Tulis nominal Rupiahnya."
        )
        ans = format_idr(total)
        think = [
            f"Ini adalah deret aritmetika dengan suku awal a = {a0}, beda b = {diff}, dan banyak suku n = {n_terms}.",
            f"Rumus jumlah n suku pertama: Sn = (n/2) * (2a + (n - 1)b).",
            f"S_{n_terms} = ({n_terms}/2) * (2*{a0} + {n_terms - 1}*{diff}) = {total}.",
        ]
        steps = [
            f"Identifikasi parameter deret aritmetika: a = {format_idr(a0)}, b = {format_idr(diff)}, n = {n_terms}.",
            f"Hitung S_{n_terms} = ({n_terms}/2) × ({2 * a0} + {(n_terms - 1) * diff}) = {ans}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(total), "expr_den": "1", "format": "idr"}
        rubric = [str(a0), str(diff), ans]

    elif arch == "pm_trn_discount_tax":
        base = rng.randint(20, 80) * 10_000
        d1 = rng.choice([10, 20, 25])
        tax = 10
        after_disc = Fraction(base * (100 - d1), 100)
        total = after_disc * Fraction(100 + tax, 100)
        prompt = (
            f"Di kafe dekat {org} ({city}), daftar harga paket jamuan bernilai {format_idr(base)} sebelum potongan. "
            f"Pelanggan anggota memperoleh diskon {d1}%, kemudian harga setelah diskon dikenakan pajak layanan restoran {tax}%. "
            f"Hitung total tagihan akhir yang wajib dibayar {n1} dalam Rupiah."
        )
        ans = format_idr(total)
        think = [
            f"Harga awal = {base}. Setelah diskon {d1}%: {base} * {100 - d1}/100 = {int(after_disc)}.",
            f"Pajak layanan {tax}% dikenakan atas harga setelah diskon: {int(after_disc)} * {100 + tax}/100 = {int(total)}.",
        ]
        steps = [
            f"Harga sesudah diskon {d1}% = {format_idr(after_disc)}.",
            f"Tambahkan pajak {tax}% sehingga tagihan akhir = {ans}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(total.numerator), "expr_den": str(total.denominator), "format": "idr"}
        rubric = [str(int(after_disc)), ans]

    elif arch == "pm_trn_work_rate":
        t1 = rng.choice([6, 10, 12, 15, 20])
        t2 = rng.choice([12, 15, 20, 30, 60])
        while t1 == t2 or (t1 * t2) % (t1 + t2) != 0:
            t1 = rng.choice([6, 10, 12, 15, 20])
            t2 = rng.choice([12, 15, 20, 30, 60])
            if t1 == t2:
                t2 = t1 * 2
        ans_val = (t1 * t2) // (t1 + t2)
        prompt = (
            f"Untuk mendigitalisasi arsip {org} di {city}, {n1} sanggup menyelesaikan seluruh berkas sendirian dalam {t1} jam, "
            f"sedangkan {n2} sanggup menyelesaikan tugas yang sama dalam {t2} jam. "
            f"Apabila keduanya bekerja bersama secara paralel dengan laju konstan, berapa jam waktu yang dibutuhkan?"
        )
        ans = str(ans_val)
        think = [
            f"Laju kerja {n1} = 1/{t1} tugas/jam; laju {n2} = 1/{t2} tugas/jam.",
            f"Laju gabungan = 1/{t1} + 1/{t2} = ({t1 + t2})/({t1 * t2}) = 1/{ans_val} tugas/jam.",
            f"Waktu selesai bersama = {ans_val} jam.",
        ]
        steps = [
            f"Jumlahkan laju kerja per jam: 1/{t1} + 1/{t2} = 1/{ans_val}.",
            f"Balikkan laju gabungan sehingga waktu total adalah {ans_val} jam.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(t1 * t2), "expr_den": str(t1 + t2), "format": "int"}
        rubric = [f"1/{t1}", f"1/{t2}", ans]

    elif arch == "pm_trn_mixture_ratio":
        v1 = rng.choice([2, 3, 4, 5]) * 100
        p1 = rng.choice([10, 15, 20])
        v2 = rng.choice([2, 3, 4, 5]) * 100
        p2 = rng.choice([30, 40, 50])
        while (v1 * p1 + v2 * p2) % (v1 + v2) != 0:
            v2 += 100
        conc = (v1 * p1 + v2 * p2) // (v1 + v2)
        prompt = (
            f"Praktikum kimia terapan di {org} mencampurkan {v1} mL larutan sirup berkadar gula {p1}% "
            f"dengan {v2} mL larutan sejenis berkadar gula {p2}%. "
            f"Berapa persen (%) kadar gula campuran akhir yang terbentuk?"
        )
        ans = f"{conc}%"
        think = [
            f"Total zat gula = {v1}*{p1}% + {v2}*{p2}% = {(v1*p1 + v2*p2)/100} mL setara.",
            f"Total volume = {v1} + {v2} = {v1 + v2} mL.",
            f"Persentase akhir = ({v1*p1 + v2*p2}) / ({v1 + v2}) = {conc}%.",
        ]
        steps = [
            f"Hitung pembilang tertimbang: ({v1} × {p1}) + ({v2} × {p2}) = {v1 * p1 + v2 * p2}.",
            f"Bagi dengan volume total {v1 + v2} mL menghasilkan kadar {ans}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(v1 * p1 + v2 * p2), "expr_den": str(v1 + v2), "format": "percent"}
        rubric = [str(v1 + v2), ans]

    elif arch == "pm_trn_quadratic_area":
        width = rng.randint(6, 18)
        diff_lw = rng.randint(3, 10)
        length = width + diff_lw
        area = width * length
        perim = 2 * (width + length)
        # x^2 + diff_lw*x - area = 0
        roots = solve_quadratic_integer(1, diff_lw, -area)
        assert roots == [width]
        prompt = (
            f"Sebuah taman baca persegi panjang di {city} memiliki panjang {diff_lw} meter lebih besar daripada lebarnya. "
            f"Jika luas taman tersebut tepat {area} meter persegi, hitung keliling taman tersebut dalam satuan meter."
        )
        ans = str(perim)
        think = [
            f"Misalkan lebar = w > 0, maka panjang = w + {diff_lw}.",
            f"w(w + {diff_lw}) = {area} => w^2 + {diff_lw}w - {area} = 0.",
            f"Akar positif persamaan kuadrat adalah w = {width}, sehingga panjang = {length}.",
            f"Keliling = 2 * ({length} + {width}) = {perim} meter.",
        ]
        steps = [
            f"Bentuk persamaan kuadrat w² + {diff_lw}w - {area} = 0.",
            f"Diperoleh lebar w = {width} m dan panjang p = {length} m.",
            f"Keliling = 2(p + w) = {perim} m.",
        ]
        proof = {"kind": "quadratic_int", "a": 1, "b": diff_lw, "c": -area, "mul": 4, "add": 2 * diff_lw}
        rubric = [str(width), str(length), ans]

    elif arch == "pm_val_geom_growth":
        n0 = rng.choice([25, 40, 50, 80, 100])
        r = rng.choice([2, 3])
        k = rng.randint(3, 5)
        ans_val = n0 * (r**k)
        prompt = (
            f"Pengamatan kultur ragi di {org} ({city}) mencatat jumlah awal {n0} sel dan membelah menjadi {r} kali lipat setiap jam. "
            f"Berapakah populasi sel tepat setelah {k} jam pengamatan?"
        )
        ans = str(ans_val)
        think = [
            f"Pertumbuhan eksponensial: N(t) = N0 * r^t dengan N0 = {n0}, r = {r}, t = {k}.",
            f"N({k}) = {n0} * {r}^{k} = {n0} * {r**k} = {ans_val}.",
        ]
        steps = [
            f"Gunakan rumus barisan geometri N({k}) = {n0} × {r}^{k}.",
            f"Hasil akhir populasi = {ans_val} sel.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(ans_val), "expr_den": "1", "format": "int"}
        rubric = [str(r**k), ans]

    elif arch == "pm_val_relative_speed":
        v1 = rng.randint(40, 65)
        v2 = rng.randint(45, 75)
        t_hours = rng.randint(2, 4)
        dist = (v1 + v2) * t_hours
        prompt = (
            f"{n1} berangkat dari {city} ke arah timur berkecepatan tetap {v1} km/jam, pada saat bersamaan {n2} melaju dari arah berlawanan "
            f"menuju {city} berkecepatan {v2} km/jam. Jika jarak awal keduanya {dist} km, berapa jam sampai mereka berpapasan?"
        )
        ans = str(t_hours)
        think = [
            f"Dua objek saling mendekat sehingga kecepatan relatif = {v1} + {v2} = {v1 + v2} km/jam.",
            f"Waktu berpapasan = {dist} / {v1 + v2} = {t_hours} jam.",
        ]
        steps = [
            f"Jumlahkan kecepatan kedua pengendara: {v1 + v2} km/jam.",
            f"Bagi jarak {dist} km dengan {v1 + v2} km/jam = {t_hours} jam.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(dist), "expr_den": str(v1 + v2), "format": "int"}
        rubric = [str(v1 + v2), ans]

    elif arch == "pm_val_weighted_avg":
        n_a = rng.choice([20, 24, 30])
        m_a = rng.randint(72, 82)
        n_b = rng.choice([10, 15, 20])
        m_b = m_a + rng.choice([6, 9, 12])
        while (n_a * m_a + n_b * m_b) % (n_a + n_b) != 0:
            m_b += 1
        avg_val = (n_a * m_a + n_b * m_b) // (n_a + n_b)
        prompt = (
            f"Di {org}, kelompok A terdiri atas {n_a} peserta dengan rata-rata nilai {m_a}, sedangkan kelompok B beranggotakan {n_b} peserta "
            f"dengan rata-rata nilai {m_b}. Tentukan rata-rata nilai gabungan kedua kelompok tersebut."
        )
        ans = str(avg_val)
        think = [
            f"Total nilai A = {n_a} * {m_a} = {n_a * m_a}; Total nilai B = {n_b} * {m_b} = {n_b * m_b}.",
            f"Rata-rata gabungan = ({n_a * m_a + n_b * m_b}) / {n_a + n_b} = {avg_val}.",
        ]
        steps = [
            f"Hitung jumlah nilai total = {n_a * m_a + n_b * m_b}.",
            f"Bagi dengan total peserta {n_a + n_b} memperoleh rata-rata {avg_val}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(n_a * m_a + n_b * m_b), "expr_den": str(n_a + n_b), "format": "int"}
        rubric = [str(n_a + n_b), ans]

    elif arch == "pm_tst_installment_profit":
        # Unseen Test Archetype 1: Cooperative installment + margin profit balance
        modal = rng.randint(4, 12) * 1_000_000
        dp_pct = rng.choice([20, 25, 30])
        dp = (modal * dp_pct) // 100
        sisa_pokok = modal - dp
        margin_pct = rng.choice([10, 15, 20])
        total_hutang = (sisa_pokok * (100 + margin_pct)) // 100
        months = rng.choice([5, 8, 10, 12])
        while total_hutang % months != 0:
            modal += 1_000_000
            dp = (modal * dp_pct) // 100
            sisa_pokok = modal - dp
            total_hutang = (sisa_pokok * (100 + margin_pct)) // 100
        cicilan = total_hutang // months
        prompt = (
            f"Anggota {org} wilayah {city} bernama {n1} mengambil paket pembiayaan mesin produksi seharga {format_idr(modal)}. "
            f"Uang muka dibayarkan tunai sebesar {dp_pct}% dari harga mesin, lalu sisa pokok pinjaman dikenai margin flat {margin_pct}% "
            f"dan dicicil merata selama {months} bulan. Berapakah angsuran bulanan yang harus disetor {n1}? Nyatakan dalam Rupiah."
        )
        ans = format_idr(cicilan)
        think = [
            f"Harga mesin = {modal}. Uang muka {dp_pct}% = {dp}.",
            f"Sisa pokok = {modal} - {dp} = {sisa_pokok}.",
            f"Ditambah margin {margin_pct}%: {sisa_pokok} * {100 + margin_pct}/100 = {total_hutang}.",
            f"Cicilan per bulan selama {months} bulan = {total_hutang} / {months} = {cicilan}.",
        ]
        steps = [
            f"Hitung sisa pokok sesudah uang muka {dp_pct}%: {format_idr(sisa_pokok)}.",
            f"Tambahkan margin {margin_pct}% menjadi total kewajiban {format_idr(total_hutang)}.",
            f"Bagi merata {months} bulan sehingga angsuran = {ans}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(total_hutang), "expr_den": str(months), "format": "idr"}
        rubric = [str(sisa_pokok), str(total_hutang), ans]

    elif arch == "pm_tst_harmonic_roundtrip":
        # Unseen Test Archetype 2: Harmonic mean speed + rest break roundtrip
        v_up = rng.choice([20, 30, 40])
        v_down = v_up * 2
        d_oneway = rng.choice([60, 120])
        t_up = Fraction(d_oneway, v_up)
        t_down = Fraction(d_oneway, v_down)
        rest_hrs = Fraction(rng.choice([1, 2]), 1)
        total_dist = 2 * d_oneway
        total_time = t_up + t_down + rest_hrs
        avg_speed = Fraction(total_dist) / total_time
        prompt = (
            f"Kurir logistik {n1} menempuh rute pegunungan menuju pos {city} sejauh {d_oneway} km dengan kelajuan menanjak {v_up} km/jam, "
            f"beristirahat tepat {int(rest_hrs)} jam di pos tujuan, kemudian kembali menuruni jalur yang sama sepanjang {d_oneway} km "
            f"berkecepatan {v_down} km/jam. Hitung kelajuan rata-rata keseluruhan perjalanan dari berangkat hingga tiba kembali (dalam km/jam, boleh pecahan sederhana)."
        )
        ans = format_fraction_id(avg_speed)
        think = [
            f"Jarak total pergi-pulang = 2 * {d_oneway} = {total_dist} km.",
            f"Waktu berangkat = {d_oneway}/{v_up} = {t_up} jam; waktu pulang = {d_oneway}/{v_down} = {t_down} jam.",
            f"Ditambah waktu istirahat {rest_hrs} jam, total waktu = {total_time} jam.",
            f"Kelajuan rata-rata = {total_dist} / ({total_time}) = {ans} km/jam.",
        ]
        steps = [
            f"Hitung total jarak = {total_dist} km dan total waktu perjalanan termasuk jeda = {format_fraction_id(total_time)} jam.",
            f"Bagi jarak total dengan waktu total menghasilkan {ans} km/jam.",
        ]
        proof = {
            "kind": "arith_expr",
            "expr_num": str(avg_speed.numerator),
            "expr_den": str(avg_speed.denominator),
            "format": "fraction",
        }
        rubric = [str(total_dist), format_fraction_id(total_time), ans]

    elif arch == "pm_tst_venn_inclusion":
        # Unseen Test Archetype 3: 2-set inclusion-exclusion with outside complement
        neither = rng.randint(4, 15)
        only_a = rng.randint(12, 30)
        only_b = rng.randint(10, 28)
        both = rng.randint(6, 18)
        total = only_a + only_b + both + neither
        cnt_a = only_a + both
        cnt_b = only_b + both
        prompt = (
            f"Survei minat ekstrakurikuler terhadap {total} siswa di {org} ({city}) mencatat {cnt_a} siswa memilih klub robotika, "
            f"{cnt_b} siswa memilih klub karya tulis ilmiah, dan {neither} siswa tidak memilih keduanya. "
            f"Berapa banyak siswa yang mengikuti kedua klub tersebut sekaligus?"
        )
        ans = str(both)
        think = [
            f"Jumlah siswa yang mengikuti minimal satu klub = {total} - {neither} = {total - neither}.",
            f"Berdasarkan prinsip inklusi-eksklusi: |A u B| = |A| + |B| - |A n B|.",
            f"{total - neither} = {cnt_a} + {cnt_b} - |A n B| => |A n B| = {cnt_a + cnt_b} - {total - neither} = {both}.",
        ]
        steps = [
            f"Kurangi total siswa dengan yang tidak memilih keduanya: {total} - {neither} = {total - neither}.",
            f"Gunakan inklusi-eksklusi: ({cnt_a} + {cnt_b}) - {total - neither} = {both} siswa.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(cnt_a + cnt_b - (total - neither)), "expr_den": "1", "format": "int"}
        rubric = [str(total - neither), ans]

    else:  # pm_tst_cylinder_volume_scale
        # Unseen Test Archetype 4: Ratio scaling of cylinder tank volume & percentage change
        kr = rng.choice([2, 3])
        kh = rng.choice([2, 3, 4])
        scale = (kr * kr) * kh
        v_init = rng.randint(4, 15) * 10
        v_new = v_init * scale
        prompt = (
            f"Sebuah tangki air silinder di fasilitas {org} ({city}) berkapasitas {v_init} liter diperbesar rancangannya sehingga "
            f"jari-jari alas menjadi {kr} kali semula dan tingginya menjadi {kh} kali semula. "
            f"Berapa liter kapasitas tangki baru tersebut?"
        )
        ans = str(v_new)
        think = [
            f"Volume silinder V = pi * r^2 * h.",
            f"Jika r' = {kr}r dan h' = {kh}h, maka V' = pi * ({kr}r)^2 * ({kh}h) = {kr**2} * {kh} * V = {scale}V.",
            f"Kapasitas baru = {scale} * {v_init} = {v_new} liter.",
        ]
        steps = [
            f"Faktor skala volume silinder = ({kr})² × {kh} = {scale}.",
            f"Kalikan kapasitas awal {v_init} liter dengan {scale} memperoleh {v_new} liter.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(v_new), "expr_den": "1", "format": "int"}
        rubric = [str(scale), ans]

    return {
        "domain": "utbk_penalaran_matematika",
        "archetype": arch,
        "entities": [n1, n2, city, org],
        "question": prompt,
        "answer_type": "idr" if ans.startswith("Rp") else ("percent" if ans.endswith("%") else "number"),
        "gold_answer": ans,
        "rubric_keywords": rubric,
        "response": _format_response(think, steps, ans),
        "proof_spec": proof,
    }


def build_utbk_lpu_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    """Generate UTBK Literasi & Penalaran Umum sample with truth-table/exact verification."""
    names = SPLIT_NAMES[split]
    cities = SPLIT_CITIES[split]
    orgs = SPLIT_ORGS[split]
    person = rng.choice(names)
    city = rng.choice(cities)
    org = rng.choice(orgs)

    if split == "train":
        archetypes = [
            "lpu_trn_syllogism_chain",
            "lpu_trn_comparative_table",
            "lpu_trn_quantifier_negation",
            "lpu_trn_causal_strengthen",
            "lpu_trn_percent_share_reading",
        ]
    elif split == "validation":
        archetypes = ["lpu_val_contrapositive_chain", "lpu_val_index_trend_table"]
    else:
        archetypes = [
            "lpu_tst_disjunctive_elimination",
            "lpu_tst_biconditional_policy",
            "lpu_tst_multi_metric_passage",
            "lpu_tst_confounder_critique",
        ]

    arch = archetypes[idx % len(archetypes)]

    if arch == "lpu_trn_syllogism_chain":
        # P -> Q, Q -> R, P true => R true
        res = solve_propositional_entailment(
            ["P", "Q", "R"],
            [lambda e: (not e["P"]) or e["Q"], lambda e: (not e["Q"]) or e["R"], lambda e: e["P"]],
            lambda e: e["R"],
        )
        assert res["status"] == "entailed_true"
        raw_opts = {
            "A": f"{person} berhak mengikuti lokakarya riset terapan di {city}.",
            "B": f"{person} belum tentu memperoleh sertifikat pembinaan literasi.",
            "C": f"Tidak ada peserta asal {org} yang lolos seleksi daerah.",
            "D": f"Peserta yang hadir di {city} tidak perlu menyusun portofolio.",
            "E": f"{person} mengundurkan diri dari daftar peserta aktif.",
        }
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Bacalah premis berikut:\n"
            f"1) Setiap anggota aktif {org} wajib menyusun portofolio riset.\n"
            f"2) Semua penyusun portofolio riset berhak mengikuti lokakarya riset terapan di {city}.\n"
            f"3) {person} tercatat sebagai anggota aktif {org}.\n"
            f"Simpulan deduktif yang pasti benar berdasarkan ketiga premis tersebut adalah..."
        )
        prompt = _render_mc_prompt(stem, opts, "Pilih satu huruf opsi (A–E) yang paling tepat.")
        think = [
            f"Premis (1): A -> B (anggota aktif -> wajib portofolio).",
            f"Premis (2): B -> C (penyusun portofolio -> berhak ikut lokakarya di {city}).",
            f"Premis (3): {person} memenuhi A. Dengan silogisme hipotetik + modus ponens, diperoleh C benar.",
            f"Cocokkan dengan opsi {corr}.",
        ]
        steps = [
            "Rangkai implikasi P -> Q dan Q -> R menjadi P -> R.",
            f"Karena {person} memenuhi premis awal P, simpulan mutlak adalah opsi {corr}.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = ["modus ponens", corr]

    elif arch == "lpu_trn_comparative_table":
        base_a = rng.randint(120, 220) * 10
        inc_a = rng.randint(20, 60) * 10
        base_b = rng.randint(150, 240) * 10
        inc_b = rng.randint(10, 40) * 10
        diff_total = (base_a + inc_a) - (base_b + inc_b)
        raw_opts = {
            "A": f"Selisih produksi akhir Sektor Pangan dan Sektor Kriya adalah {abs(diff_total)} ton.",
            "B": "Sektor Kriya selalu tumbuh lebih cepat daripada Sektor Pangan dalam dua tahun berturut-turut.",
            "C": f"Total produksi gabungan tahun kedua kurang dari {base_a + base_b} ton.",
            "D": "Kenaikan absolut Sektor Kriya melebihi kenaikan absolut Sektor Pangan.",
            "E": "Tidak ada sektor yang mengalami peningkatan volume produksi.",
        }
        # Note: make sure B/D are definitely false when inc_a > inc_b!
        if inc_a <= inc_b:
            inc_a = inc_b + 150
            diff_total = (base_a + inc_a) - (base_b + inc_b)
            raw_opts["A"] = f"Selisih produksi akhir Sektor Pangan dan Sektor Kriya adalah {abs(diff_total)} ton."
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Laporan tahunan {org} di {city} mencatat:\n"
            f"- Sektor Pangan: Tahun I = {base_a} ton, Tahun II = {base_a + inc_a} ton.\n"
            f"- Sektor Kriya: Tahun I = {base_b} ton, Tahun II = {base_b + inc_b} ton.\n"
            f"Pernyataan yang paling akurat sesuai data laporan di atas adalah..."
        )
        prompt = _render_mc_prompt(stem, opts, "Pilih satu huruf opsi (A–E) yang paling tepat.")
        think = [
            f"Tahun II Sektor Pangan = {base_a + inc_a} ton; Sektor Kriya = {base_b + inc_b} ton.",
            f"Selisih absolut pada Tahun II = |{base_a + inc_a} - {base_b + inc_b}| = {abs(diff_total)} ton.",
            f"Kenaikan Pangan = {inc_a} > kenaikan Kriya = {inc_b}, sehingga opsi lain gugur.",
        ]
        steps = [
            f"Hitung selisih Tahun II: |{base_a + inc_a} - {base_b + inc_b}| = {abs(diff_total)} ton.",
            f"Opsi {corr} tepat secara matematis.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = [str(abs(diff_total)), corr]

    elif arch == "lpu_trn_quantifier_negation":
        raw_opts = {
            "A": f"Ada peserta pelatihan di {city} yang belum menyelesaikan modul keamanan data.",
            "B": f"Semua peserta pelatihan di {city} gagal menyelesaikan modul keamanan data.",
            "C": f"Tidak ada peserta dari {org} yang mengikuti pelatihan keamanan data.",
            "D": f"Sebagian besar peserta pelatihan di {city} sudah lulus ujian akhir.",
            "E": f"Semua peserta pelatihan di {city} pasti lulus tepat waktu.",
        }
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Manakah negasi logis yang tepat untuk pernyataan berkuantor: "
            f"\"Semua peserta pelatihan di {city} telah menyelesaikan modul keamanan data\"?"
        )
        prompt = _render_mc_prompt(stem, opts, "Pilih satu huruf opsi (A–E) yang paling tepat.")
        think = [
            "Negasi dari kuantor universal 'Semua X adalah Y' (∀x P(x)) adalah kuantor eksistensial 'Ada X yang bukan Y' (∃x ¬P(x)).",
            f"Maka ingkarannya: Ada peserta pelatihan di {city} yang belum menyelesaikan modul keamanan data.",
        ]
        steps = [
            "Terapkan hukum De Morgan kuantor: ¬(∀x P(x)) ≡ ∃x ¬P(x).",
            f"Pilihan yang sesuai adalah {corr}.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = ["negasi", "Ada", corr]

    elif arch == "lpu_trn_causal_strengthen":
        raw_opts = {
            "A": f"Sekolah di {city} yang menerapkan jam membaca 15 menit mengalami peningkatan skor literasi dua kali lebih tinggi dibanding sekolah pembanding tanpa program tersebut pada periode sama.",
            "B": f"Harga buku cetak di sekitar {org} mengalami kenaikan tipis sepanjang kuartal terakhir.",
            "C": f"Jumlah ruang kelas di {city} tidak berubah selama lima tahun terakhir.",
            "D": f"Beberapa siswa di {city} lebih menyukai kegiatan olahraga sore hari.",
            "E": f"Perpustakaan kota memesan rak penyimpanan baru berbahan kayu jati.",
        }
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Sebuah kajian pendidikan di {city} menyimpulkan bahwa pembiasaan membaca 15 menit sebelum pelajaran "
            f"secara signifikan meningkatkan pemahaman bacaan siswa SMA. Manakah bukti empiris yang paling memperkuat kesimpulan kajian tersebut?"
        )
        prompt = _render_mc_prompt(stem, opts, "Pilih satu huruf opsi (A–E) yang paling tepat.")
        think = [
            "Untuk memperkuat hubungan sebab-akibat, dibutuhkan data kelompok kontrol/pembanding yang menunjukkan selisih kinerja signifikan pada program yang sama.",
            f"Opsi {corr} menyediakan bukti pembanding langsung.",
        ]
        steps = [
            "Identifikasi klaim kausal: pembiasaan membaca -> peningkatan literasi.",
            f"Bukti pembanding terkontrol paling kuat terdapat pada opsi {corr}.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = ["pembanding", corr]

    elif arch == "lpu_trn_percent_share_reading":
        tot = rng.choice([400, 500, 600, 800])
        pct_a = rng.choice([25, 30, 35, 40])
        val_a = (tot * pct_a) // 100
        pct_b = rng.choice([15, 20])
        val_b = (tot * pct_b) // 100
        diff_ab = val_a - val_b
        prompt = (
            f"Survei pembaca berita di {city} terhadap {tot} responden menunjukkan {pct_a}% membaca melalui portal daring nasional "
            f"dan {pct_b}% melalui buletin komunitas {org}. Berapa selisih jumlah responden antara kedua kelompok tersebut?"
        )
        ans = str(diff_ab)
        think = [
            f"Portal daring = {pct_a}% * {tot} = {val_a} orang.",
            f"Buletin komunitas = {pct_b}% * {tot} = {val_b} orang.",
            f"Selisih = {val_a} - {val_b} = {diff_ab} responden.",
        ]
        steps = [
            f"Hitung masing-masing kelompok: {val_a} dan {val_b} orang.",
            f"Kurangkan keduanya: {diff_ab} responden.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(diff_ab), "expr_den": "1", "format": "int"}
        rubric = [str(val_a), str(val_b), ans]

    elif arch == "lpu_val_contrapositive_chain":
        # P -> Q equivalent to ~Q -> ~P
        res = solve_propositional_entailment(
            ["P", "Q"],
            [lambda e: (not e["P"]) or e["Q"], lambda e: not e["Q"]],
            lambda e: not e["P"],
        )
        assert res["status"] == "entailed_true"
        raw_opts = {
            "A": f"{person} belum menuntaskan verifikasi berkas digital.",
            "B": f"{person} sudah menerima undangan wawancara beasiswa di {city}.",
            "C": f"Semua pendaftar asal {org} ditolak panitia pusat.",
            "D": f"Verifikasi berkas digital tidak memengaruhi status wawancara.",
            "E": f"{person} berpindah jalur pendaftaran ke semester berikutnya.",
        }
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Aturan seleksi di {org}: \"Jika pendaftar lolos ke tahap wawancara di {city}, maka ia telah menuntaskan verifikasi berkas digital.\" "
            f"Diketahui {person} TIDAK menuntaskan verifikasi berkas digital. Simpulan yang sah adalah..."
        )
        prompt = _render_mc_prompt(stem, opts, "Tentukan huruf jawaban terbaik (A–E).")
        think = [
            "Implikasi P -> Q ekuivalen dengan kontraposisinya ¬Q -> ¬P (Modus Tollens).",
            f"Karena ¬Q terpenuhi ({person} belum menuntaskan verifikasi), maka ¬P pasti benar: tidak lolos ke tahap wawancara.",
            f"Cek kalimat: opsi {corr} sesuai dengan fakta premis, wait — mari cek opsi!",
        ]
        # Wait! Notice raw_opts["A"] says ¬Q ("belum menuntaskan"), which is a premise restatement, whereas ¬P is "tidak lolos wawancara"! Let's make A accurate ¬P!
        raw_opts["A"] = f"{person} tidak lolos ke tahap wawancara beasiswa di {city}."
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        prompt = _render_mc_prompt(stem, opts, "Tentukan huruf jawaban terbaik (A–E).")
        think = [
            "Bentuk implikasi: P (lolos wawancara) -> Q (tuntas verifikasi berkas).",
            f"Premis tambahan: ¬Q ({person} tidak menuntaskan verifikasi berkas).",
            f"Berdasarkan Modus Tollens, disimpulkan ¬P: {person} tidak lolos ke tahap wawancara di {city}.",
        ]
        steps = [
            "Terapkan aturan Modus Tollens: dari P -> Q dan ¬Q ditarik simpulan ¬P.",
            f"Jawaban yang sah adalah opsi {corr}.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = ["Modus Tollens", corr]

    elif arch == "lpu_val_index_trend_table":
        y1 = rng.randint(60, 75)
        y2 = y1 + rng.randint(4, 10)
        y3 = y2 + rng.randint(6, 12)
        gain_total = y3 - y1
        prompt = (
            f"Indeks Literasi Baca di {city} versi {org} berturut-turut tercatat {y1} (2023), {y2} (2024), dan {y3} (2025). "
            f"Berapa poin kenaikan kumulatif indeks dari 2023 ke 2025?"
        )
        ans = str(gain_total)
        think = [
            f"Selisih indeks antara tahun 2025 dan 2023 adalah {y3} - {y1} = {gain_total} poin.",
        ]
        steps = [
            f"Kurangkan nilai tahun 2025 dengan 2023: {y3} - {y1} = {gain_total}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(gain_total), "expr_den": "1", "format": "int"}
        rubric = [ans]

    elif arch == "lpu_tst_disjunctive_elimination":
        # Unseen Test Archetype 1: (P v Q), (Q -> R), (~R) => P
        res = solve_propositional_entailment(
            ["P", "Q", "R"],
            [
                lambda e: e["P"] or e["Q"],
                lambda e: (not e["Q"]) or e["R"],
                lambda e: not e["R"],
            ],
            lambda e: e["P"],
        )
        assert res["status"] == "entailed_true"
        raw_opts = {
            "A": f"Pemerintah kota {city} mengaktifkan koridor bus listrik pengumpan pada jam sibuk.",
            "B": f"Pemerintah kota {city} menutup sementara jalur lingkar utara untuk perbaikan.",
            "C": f"Ruas jalan utama di {city} mengalami pelebaran lajur parkir tepi jalan.",
            "D": f"{person} membatalkan proyek audit transportasi publik di {org}.",
            "E": "Kedua kebijakan koridor bus listrik dan jalur lingkar dibatalkan bersamaan.",
        }
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Dalam wacana perencanaan tata ruang di {city} yang dikaji {org}:\n"
            f"- Untuk menekan kemacetan pagi, pemerintah daerah wajib mengaktifkan koridor bus listrik pengumpan pada jam sibuk ATAU menutup sementara jalur lingkar utara untuk perbaikan.\n"
            f"- Jika jalur lingkar utara ditutup sementara, maka arus kendaraan logistik harus dialihkan melalui jalan lingkar selatan.\n"
            f"- Fakta di lapangan menunjukkan arus kendaraan logistik TIDAK dialihkan melalui jalan lingkar selatan.\n"
            f"Konsekuensi logis mutlak dari ketiga pernyataan di atas adalah..."
        )
        prompt = _render_mc_prompt(stem, opts, "Selesaikan deduksi dan tuliskan huruf pilihan (A–E).")
        think = [
            "Misalkan P = aktifkan koridor bus listrik, Q = tutup jalur lingkar utara, R = alihkan logistik ke lingkar selatan.",
            "Diketahui: (P v Q), (Q -> R), dan ¬R.",
            "Dari Q -> R dan ¬R dengan Modus Tollens didapat ¬Q.",
            "Dari (P v Q) dan ¬Q dengan Silogisme Disjungtif didapat P pasti benar.",
        ]
        steps = [
            "Gunakan Modus Tollens pada (Q -> R) dan ¬R sehingga diperoleh ¬Q (jalur lingkar utara tidak ditutup).",
            f"Dengan Silogisme Disjungtif pada (P ∨ Q), tersisa P benar yaitu opsi {corr}.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = ["Silogisme Disjungtif", "Modus Tollens", corr]

    elif arch == "lpu_tst_biconditional_policy":
        # Unseen Test Archetype 2: P <-> Q, ~P => ~Q
        res = solve_propositional_entailment(
            ["P", "Q"],
            [lambda e: e["P"] == e["Q"], lambda e: not e["P"]],
            lambda e: not e["Q"],
        )
        assert res["status"] == "entailed_true"
        raw_opts = {
            "A": f"{org} tidak dapat menerbitkan sertifikat mutu hijau tahun ini.",
            "B": f"{org} tetap boleh menerbitkan sertifikat mutu hijau tanpa audit emisi.",
            "C": f"Audit emisi independen dilakukan dua kali dalam satu pekan di {city}.",
            "D": f"{person} ditunjuk sebagai auditor utama sertifikasi mutu hijau.",
            "E": "Kewajiban pelaporan emisi hanya berlaku bagi industri besar di luar pulau.",
        }
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Regulasi sertifikasi industri di {city} menetapkan syarat perlu dan cukup: "
            f"\"Suatu lembaga berhak menerbitkan sertifikat mutu hijau JIKA DAN HANYA JIKA lembaga tersebut telah lolos uji verifikasi emisi independen.\" "
            f"Pada kuartal ini, {org} dinyatakan gagal lolos uji verifikasi emisi independen. Kesimpulan yang valid adalah..."
        )
        prompt = _render_mc_prompt(stem, opts, "Selesaikan deduksi dan tuliskan huruf pilihan (A–E).")
        think = [
            "Bentuk bikondisional P <-> Q berarti P benar jika dan hanya jika Q benar.",
            "Diketahui Q (lolos uji verifikasi emisi) bernilai salah (¬Q).",
            "Maka P (berhak menerbitkan sertifikat mutu hijau) pasti salah (¬P).",
        ]
        steps = [
            "Analisis bikondisional (syarat perlu dan cukup): gagalnya Q menggugurkan P.",
            f"Jadi simpulan yang pasti benar adalah opsi {corr}.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = ["bikondisional", corr]

    elif arch == "lpu_tst_multi_metric_passage":
        # Unseen Test Archetype 3: Comparing absolute count vs per-capita ratio across two municipalities
        pop_a = rng.choice([200, 250, 300]) * 1000
        vol_a = rng.choice([6000, 7500, 9000])
        pop_b = rng.choice([50, 80, 100]) * 1000
        vol_b = rng.choice([4000, 4800, 5000])
        # Compute per 1,000 residents using exact Fraction
        rate_a = Fraction(vol_a * 1000, pop_a)
        rate_b = Fraction(vol_b * 1000, pop_b)
        while rate_b <= rate_a:
            vol_b += 1000
            rate_b = Fraction(vol_b * 1000, pop_b)
        raw_opts = {
            "A": f"Secara absolut {city} memiliki lebih banyak relawan, tetapi kepadatan relawan per 1.000 penduduk lebih tinggi di daerah pembanding.",
            "B": f"Kepadatan relawan per 1.000 penduduk di {city} melampaui daerah pembanding.",
            "C": f"Total populasi daerah pembanding lebih besar daripada populasi {city}.",
            "D": "Rasio relawan terhadap penduduk di kedua wilayah bernilai identik.",
            "E": "Data penduduk tidak relevan untuk menilai rasio partisipasi wilayah.",
        }
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Catatan {org} membandingkan program relawan literasi pada dua daerah:\n"
            f"- Wilayah {city}: populasi {pop_a:,} jiwa dengan {vol_a:,} relawan aktif.\n".replace(",", ".")
            + f"- Daerah pembanding: populasi {pop_b:,} jiwa dengan {vol_b:,} relawan aktif.\n".replace(",", ".")
            + "Manakah sintesis kuantitatif yang paling akurat mengenai perbandingan kedua wilayah tersebut?"
        )
        prompt = _render_mc_prompt(stem, opts, "Selesaikan deduksi dan tuliskan huruf pilihan (A–E).")
        think = [
            f"Absolut relawan: {city} ({vol_a}) > daerah pembanding ({vol_b}).",
            f"Rasio per 1.000 jiwa di {city} = {vol_a}*1000/{pop_a} = {format_fraction_id(rate_a)}.",
            f"Rasio per 1.000 jiwa di pembanding = {vol_b}*1000/{pop_b} = {format_fraction_id(rate_b)}.",
            f"Jelas {format_fraction_id(rate_b)} > {format_fraction_id(rate_a)}.",
        ]
        steps = [
            f"Bandingkan jumlah absolut ({vol_a} vs {vol_b}) dan rasio per 1.000 penduduk ({format_fraction_id(rate_a)} vs {format_fraction_id(rate_b)}).",
            f"Pernyataan yang benar adalah opsi {corr}.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = [format_fraction_id(rate_a), format_fraction_id(rate_b), corr]

    else:  # lpu_tst_confounder_critique
        # Unseen Test Archetype 4: Identifying confounding variable weakening naive causal claim
        raw_opts = {
            "A": f"Sekolah di {city} yang memiliki anggaran laboratorium besar juga umumnya berada di lingkungan sosial-ekonomi dengan akses bimbingan belajar dan gizi lebih baik.",
            "B": f"Pengukuran skor sains dilakukan pada hari Senin pagi oleh pengawas dari {org}.",
            "C": "Setiap laboratorium IPA wajib menyediakan minimal dua meja praktikum standar.",
            "D": f"Beberapa siswa membawa botol minum pribadi saat jam istirahat berlangsung.",
            "E": f"Kepala sekolah di {city} mengikuti rapat koordinasi dinas setiap awal semester.",
        }
        opts, corr = _shuffle_options(rng, raw_opts, "A")
        stem = (
            f"Seorang analis di {org} mengamati korelasi bahwa siswa SMA di {city} yang bersekolah dengan fasilitas laboratorium modern "
            f"meraih nilai ujian sains lebih tinggi, lalu langsung menyimpulkan bahwa pembelian alat laboratorium semata yang menyebabkan kenaikan skor. "
            f"Faktor pengganggu (confounding variable) mana yang paling melemahkan klaim sebab-akibat tunggal tersebut?"
        )
        prompt = _render_mc_prompt(stem, opts, "Selesaikan deduksi dan tuliskan huruf pilihan (A–E).")
        think = [
            "Korelasi antara fasilitas laboratorium dan skor sains bisa dipengaruhi variabel ketiga (variabel perancu/confounder) yang berkorelasi dengan keduanya.",
            f"Opsi {corr} menunjuk status sosial-ekonomi & dukungan belajar sebagai variabel pengganggu langsung.",
        ]
        steps = [
            "Cari variabel ketiga yang secara bersamaan memengaruhi kelengkapan fasilitas sekolah dan capaian akademik siswa.",
            f"Jawaban yang tepat adalah opsi {corr}.",
        ]
        proof = {"kind": "option_rule", "correct_option": corr}
        rubric = ["pengganggu", corr]

    return {
        "domain": "utbk_literasi_penalaran_umum",
        "archetype": arch,
        "entities": [person, city, org],
        "question": prompt,
        "answer_type": "number" if arch in ("lpu_trn_percent_share_reading", "lpu_val_index_trend_table") else "option",
        "gold_answer": ans if arch in ("lpu_trn_percent_share_reading", "lpu_val_index_trend_table") else corr,
        "rubric_keywords": rubric,
        "response": _format_response(think, steps, ans if arch in ("lpu_trn_percent_share_reading", "lpu_val_index_trend_table") else corr),
        "proof_spec": proof,
    }


def build_osn_sample(split: str, idx: int, rng: random.Random) -> dict[str, Any]:
    """Generate solver-verified OSN Informatika / Matematika & algorithm trace problem."""
    cities = SPLIT_CITIES[split]
    orgs = SPLIT_ORGS[split]
    city = rng.choice(cities)
    org = rng.choice(orgs)

    if split == "train":
        archetypes = ["osn_trn_modular_pow", "osn_trn_gcd_lcm", "osn_trn_loop_trace"]
    elif split == "validation":
        archetypes = ["osn_val_perm_adjacent", "osn_val_recurrence_trace"]
    else:
        archetypes = ["osn_tst_crt_remainder", "osn_tst_stars_bars", "osn_tst_dp_grid", "osn_tst_bitwise_bsearch"]

    arch = archetypes[idx % len(archetypes)]

    if arch == "osn_trn_modular_pow":
        base = rng.choice([2, 3, 5, 7])
        exp = rng.randint(18, 45)
        mod = rng.choice([7, 9, 11, 13])
        while math.gcd(base, mod) != 1:
            base += 1
        rem = pow(base, exp, mod)
        # Find cycle length phi/order for pedagogical think
        order = 1
        cur = base % mod
        while cur != 1:
            cur = (cur * base) % mod
            order += 1
        prompt = (
            f"Dalam latihan teori bilangan klub olimpiade {org} ({city}), tentukan sisa pembagian bilangan berpangkat "
            f"{base}^{exp} apabila dibagi oleh {mod}."
        )
        ans = str(rem)
        think = [
            f"Karena gcd({base}, {mod}) = 1, cari orde perkalian dari {base} modulo {mod}.",
            f"Diperoleh {base}^{order} ≡ 1 (mod {mod}).",
            f"Bagi pangkat: {exp} = {exp // order} * {order} + {exp % order}.",
            f"Maka {base}^{exp} ≡ {base}^{exp % order} ≡ {rem} (mod {mod}).",
        ]
        steps = [
            f"Tentukan siklus pangkat terkecil: {base}^{order} ≡ 1 (mod {mod}).",
            f"Reduksi eksponen {exp} mod {order} = {exp % order}, menghasilkan sisa {rem}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(rem), "expr_den": "1", "format": "int"}
        rubric = [str(order), ans]

    elif arch == "osn_trn_gcd_lcm":
        p1 = rng.choice([6, 8, 9, 10, 12])
        p2 = rng.choice([12, 14, 15, 18, 20])
        while p1 == p2:
            p2 += 3
        p3 = rng.choice([15, 20, 24, 30])
        lcm_val = math.lcm(p1, p2, p3)
        prompt = (
            f"Tiga menara pemancar sinyal di {city} mengirim paket sinkronisasi tiap {p1} detik, {p2} detik, dan {p3} detik. "
            f"Apabila ketiganya menyala bersamaan pada detik ke-0, pada detik ke berapa mereka pertama kali memancar serempak lagi?"
        )
        ans = str(lcm_val)
        think = [
            f"Waktu bertemu kembali adalah KPK({p1}, {p2}, {p3}).",
            f"KPK({p1}, {p2}) = {math.lcm(p1, p2)}; KPK({math.lcm(p1, p2)}, {p3}) = {lcm_val}.",
        ]
        steps = [
            f"Hitung kelipatan persekutuan terkecil KPK({p1}, {p2}, {p3}) = {lcm_val}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(lcm_val), "expr_den": "1", "format": "int"}
        rubric = [ans]

    elif arch == "osn_trn_loop_trace":
        n_lim = rng.randint(8, 15)
        k_mod = rng.choice([3, 4])
        mult = rng.choice([2, 3])
        acc = sum(i * mult if i % k_mod == 0 else i for i in range(1, n_lim + 1))
        prompt = (
            f"Telusuri potongan pseudocode panitia {org} berikut ini dan tentukan nilai akhir variabel `jumlah`:\n"
            f"```\n"
            f"jumlah <- 0\n"
            f"untuk i dari 1 sampai {n_lim}:\n"
            f"    jika (i mod {k_mod} == 0):\n"
            f"        jumlah <- jumlah + i * {mult}\n"
            f"    selainnya:\n"
            f"        jumlah <- jumlah + i\n"
            f"```"
        )
        ans = str(acc)
        think = [
            f"Jumlah seluruh bilangan 1..{n_lim} adalah {n_lim*(n_lim+1)//2}.",
            f"Kelipatan {k_mod} dalam 1..{n_lim} mendapat tambahan ekstra ({mult - 1}) * i.",
            f"Penelusuran iterasi demi iterasi menghasilkan nilai akhir jumlah = {acc}.",
        ]
        steps = [
            f"Evaluasi kontribusi tiap i dari 1 sampai {n_lim} dengan bobot {mult} untuk kelipatan {k_mod}.",
            f"Total akhir variabel jumlah = {acc}.",
        ]
        proof = {"kind": "loop_trace", "n": n_lim, "k_mod": k_mod, "mult": mult}
        rubric = [ans]

    elif arch == "osn_val_perm_adjacent":
        n_total = rng.choice([5, 6])
        # Number of permutations of n_total distinct items where 2 specific items MUST be adjacent: 2 * (n_total - 1)!
        ans_val = 2 * math.factorial(n_total - 1)
        prompt = (
            f"Sebanyak {n_total} finalis olimpiade di {city} berdiri sejajar untuk sesi foto bersama. "
            f"Jika dua peserta dari {org} wajib berdiri berdampingan, ada berapa banyak formasi barisan berbeda?"
        )
        ans = str(ans_val)
        think = [
            f"Ikat 2 peserta wajib berdampingan menjadi 1 blok, sehingga ada {n_total - 1} objek.",
            f"Susunan blok = ({n_total - 1})! = {math.factorial(n_total - 1)}, dan di dalam blok bisa bertukar 2! = 2 cara.",
            f"Total = 2 * {math.factorial(n_total - 1)} = {ans_val}.",
        ]
        steps = [
            f"Gabungkan 2 peserta menjadi 1 blok: ({n_total - 1})! × 2! = {ans_val} cara.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(ans_val), "expr_den": "1", "format": "int"}
        rubric = [str(math.factorial(n_total - 1)), ans]

    elif arch == "osn_val_recurrence_trace":
        a, b = rng.randint(1, 3), rng.randint(2, 5)
        n_idx = rng.randint(5, 7)
        vals = [a, b]
        for _ in range(2, n_idx + 1):
            vals.append(vals[-1] + 2 * vals[-2])
        ans_val = vals[n_idx]
        prompt = (
            f"Didefinisikan fungsi rekursif f(0) = {a}, f(1) = {b}, dan untuk n >= 2 berlaku f(n) = f(n - 1) + 2 * f(n - 2). "
            f"Hitung nilai tepat dari f({n_idx})."
        )
        ans = str(ans_val)
        think = [
            "Hitung berurutan dari basis: " + ", ".join(f"f({i})={v}" for i, v in enumerate(vals)) + ".",
        ]
        steps = [
            "Evaluasi rekurensi bertahap: " + ", ".join(f"f({i})={v}" for i, v in enumerate(vals)) + ".",
            f"Nilai f({n_idx}) = {ans_val}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(ans_val), "expr_den": "1", "format": "int"}
        rubric = [str(vals[-2]), ans]

    elif arch == "osn_tst_crt_remainder":
        # Unseen Test Archetype 1: Chinese Remainder Theorem (3 congruences)
        moduli = rng.choice([[3, 5, 7], [4, 5, 7], [3, 4, 11], [5, 7, 8]])
        remainders = [rng.randint(1, m - 1) for m in moduli]
        x, mod_acc = solve_crt_congruences(moduli, remainders)
        prompt = (
            f"Dalam seleksi OSN di {city}, panitia {org} mencari bilangan bulat non-negatif terkecil N yang bersisa "
            f"{remainders[0]} saat dibagi {moduli[0]}, bersisa {remainders[1]} saat dibagi {moduli[1]}, "
            f"dan bersisa {remainders[2]} saat dibagi {moduli[2]}. Berapakah nilai N tersebut?"
        )
        ans = str(x)
        think = [
            f"Sistem kongruensi: N ≡ {remainders[0]} (mod {moduli[0]}), N ≡ {remainders[1]} (mod {moduli[1]}), N ≡ {remainders[2]} (mod {moduli[2]}).",
            f"Dengan Teorema Sisa Cina (modulo gabungan {mod_acc}), kandidat N = {x}.",
            f"Verifikasi: {x} mod {moduli[0]} = {x % moduli[0]}, {x} mod {moduli[1]} = {x % moduli[1]}, {x} mod {moduli[2]} = {x % moduli[2]}.",
        ]
        steps = [
            "Selesaikan pasangan kongruensi bertahap memakai Teorema Sisa Cina.",
            f"Bilangan terkecil yang memenuhi ketiga sisa adalah {x}.",
        ]
        proof = {"kind": "crt", "moduli": moduli, "remainders": remainders}
        rubric = [str(mod_acc), ans]

    elif arch == "osn_tst_stars_bars":
        # Unseen Test Archetype 2: Stars and Bars with minimum constraints
        k_bins = rng.choice([3, 4])
        total_items = rng.randint(10, 16)
        min_each = rng.choice([1, 2])
        rem_items = total_items - k_bins * min_each
        ways = math.comb(rem_items + k_bins - 1, k_bins - 1)
        prompt = (
            f"Panitia {org} di {city} hendak membagikan {total_items} paket buku identik ke dalam {k_bins} kotak perpustakaan berbeda "
            f"sedemikian rupa sehingga setiap kotak memperoleh paling sedikit {min_each} paket buku. "
            f"Ada berapa banyak cara pembagian yang berbeda?"
        )
        ans = str(ways)
        think = [
            f"Alokasikan terlebih dahulu {min_each} paket ke tiap {k_bins} kotak, sehingga tersisa {total_items} - {k_bins * min_each} = {rem_items} paket bebas.",
            f"Dengan metode stars and bars: C({rem_items} + {k_bins} - 1, {k_bins} - 1) = C({rem_items + k_bins - 1}, {k_bins - 1}) = {ways}.",
        ]
        steps = [
            f"Kurangi batas minimum tiap kotak: sisa bebas = {rem_items}.",
            f"Hitung kombinasi pengulangan C({rem_items + k_bins - 1}, {k_bins - 1}) = {ways}.",
        ]
        proof = {"kind": "arith_expr", "expr_num": str(ways), "expr_den": "1", "format": "int"}
        rubric = [str(rem_items), ans]

    elif arch == "osn_tst_dp_grid":
        # Unseen Test Archetype 3: 3x3 weighted DP grid with 1 blocked cell (-1)
        grid = [
            [rng.randint(1, 5), rng.randint(1, 7), rng.randint(1, 8)],
            [rng.randint(1, 7), -1, rng.randint(1, 7)],
            [rng.randint(1, 8), rng.randint(1, 7), rng.randint(1, 5)],
        ]
        if idx % 2 == 1:
            grid[1][1] = rng.randint(2, 6)
            grid[0][2] = -1
        r_cnt, c_cnt = 3, 3
        inf = 10**9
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
        min_cost = dp[2][2]
        rows_str = "\n".join(" ".join("#" if v < 0 else str(v) for v in row) for row in grid)
        prompt = (
            f"Robot kurir {org} bergerak pada grid 3×3 dari pojok kiri atas (0,0) ke pojok kanan bawah (2,2) dengan hanya "
            f"melangkah ke KANAN atau ke BAWAH. Sel bertanda '#' adalah rintangan terlarang, sedangkan angka adalah biaya energi tiap sel:\n"
            f"```\n{rows_str}\n```\n"
            f"Tentukan total biaya energi minimum (termasuk sel awal dan sel tujuan)."
        )
        ans = str(min_cost)
        think = [
            f"Bangun tabel pemrograman dinamis dp[r][c] = biaya[r][c] + min(dp[r-1][c], dp[r][c-1]), abaikan '#'.",
            f"Baris 0: {dp[0]}",
            f"Baris 1: {['X' if v >= inf else v for v in dp[1]]}",
            f"Baris 2: {dp[2]}",
            f"Nilai minimum di (2,2) adalah {min_cost}.",
        ]
        steps = [
            f"Isi tabel DP dari (0,0)={grid[0][0]} dengan transisi kanan/bawah sambil melewati sel terlarang '#'.",
            f"Biaya minimum mencapai (2,2) adalah {min_cost}.",
        ]
        proof = {"kind": "dp_grid", "grid": grid}
        rubric = [ans]

    else:  # osn_tst_bitwise_bsearch
        # Unseen Test Archetype 4: XOR fold or exact binary search iteration trace
        if idx % 2 == 0:
            arr = [rng.randint(3, 19) for _ in range(5)]
            acc = 0
            trace_steps = []
            for i, val in enumerate(arr):
                acc ^= (val + i)
                trace_steps.append(f"i={i}: acc ^= ({val}+{i})={val+i} -> {acc}")
            prompt = (
                f"Hitung keluaran operasi bitwise XOR berantai berikut pada larik A = {arr} (indeks dimulai dari 0):\n"
                f"```\n"
                f"hasil = 0\n"
                f"untuk i dari 0 sampai 4:\n"
                f"    hasil = hasil XOR (A[i] + i)\n"
                f"```"
            )
            ans = str(acc)
            think = trace_steps
            steps = [
                "Lakukan XOR berurutan atas (A[i] + i) untuk i = 0..4: " + "; ".join(trace_steps),
                f"Nilai akhir hasil = {acc}.",
            ]
            proof = {"kind": "bitwise_bsearch", "subkind": "xor_fold", "arr": arr}
            rubric = [ans]
        else:
            n_arr = rng.choice([15, 31, 63])
            target_idx = rng.randint(0, n_arr - 1)
            lo, hi, steps_cnt = 0, n_arr - 1, 0
            trace = []
            while lo <= hi:
                steps_cnt += 1
                mid = (lo + hi) // 2
                trace.append(f"iter {steps_cnt}: lo={lo}, hi={hi}, mid={mid}")
                if mid == target_idx:
                    break
                if mid < target_idx:
                    lo = mid + 1
                else:
                    hi = mid - 1
            prompt = (
                f"Pada pencarian biner standar (`mid = (lo + hi) // 2`) terhadap larik terurut berukuran {n_arr} elemen "
                f"(indeks `0` hingga `{n_arr - 1}`), berapa kali evaluasi titik tengah (`mid`) dilakukan hingga target di indeks `{target_idx}` ditemukan?"
            )
            ans = str(steps_cnt)
            think = trace + [f"Target ditemukan tepat pada iterasi ke-{steps_cnt}."]
            steps = [
                "Simulasikan perubahan batas [lo, hi] dan mid = (lo + hi) // 2: " + "; ".join(trace),
                f"Jumlah evaluasi mid = {steps_cnt}.",
            ]
            proof = {"kind": "bitwise_bsearch", "subkind": "bsearch", "n": n_arr, "target_idx": target_idx}
            rubric = [ans]

    return {
        "domain": "olimpiade_osn_logika",
        "archetype": arch,
        "entities": [city, org],
        "question": prompt,
        "answer_type": "number",
        "gold_answer": ans,
        "rubric_keywords": rubric,
        "response": _format_response(think, steps, ans),
        "proof_spec": proof,
    }
