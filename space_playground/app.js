/* NusaEdu-8B v1.0 Explorer & Quiz Playground */
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const DOMAIN_LABELS = {
    all: "Semua Domain",
    utbk_penalaran_matematika: "UTBK Penalaran Matematika",
    utbk_literasi_penalaran_umum: "UTBK Literasi & PU",
    cpns_tiu_twk_tkp: "CPNS TIU/TWK/TKP",
    sains_kurikulum_merdeka: "Sains Kurikulum Merdeka & Pajak",
    olimpiade_osn_logika: "Olimpiade OSN Logika",
    pedagogi_abstention: "Pedagogi Abstention",
  };

  let samples = [];
  let activeDomain = "all";
  let activeIdx = 0;
  let appMode = "explorer";
  let viewMode = "full";
  let quizRevealed = false;
  let quizScore = { attempted: 0, correct: 0 };

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function pct(v) {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
    return `${(Number(v) * 100).toFixed(1)}%`;
  }

  function deltaCell(base, ft, lowerBetter) {
    if (base === null || base === undefined || ft === null || ft === undefined) {
      return "<td>—</td>";
    }
    const diff = (Number(ft) - Number(base)) * 100;
    const sign = diff >= 0 ? "+" : "";
    const good = lowerBetter ? diff <= 0 : diff >= 0;
    return `<td class="${good ? "delta-pos" : "delta-neg"}">${sign}${diff.toFixed(1)} pp</td>`;
  }

  function canonicalizeClient(raw, answerType) {
    const s = String(raw || "").trim().replace(/^rp\.?\s*/i, "").replace(/,-$/g, "");
    const low = s.toLowerCase();
    if (answerType === "abstention" || low.includes("tidak dapat ditentukan") || low.includes("tidak bisa ditentukan")) {
      return "TIDAK DAPAT DITENTUKAN";
    }
    if (answerType === "option") {
      const m = s.match(/^(?:opsi\s+|pilihan\s+)?\(?([A-E])\)?(?:[\s.):,-]|$)/i);
      return m ? m[1].toUpperCase() : s.toUpperCase();
    }
    if (/^\d{1,3}(\.\d{3})+$/.test(s)) {
      return s.replace(/\./g, "");
    }
    return s.replace(/\s+/g, "").replace(/,/g, ".").toUpperCase();
  }

  function stripSpecials(rawText) {
    let txt = String(rawText || "");
    const endIdx = txt.indexOf("<|im_end|>");
    if (endIdx >= 0) txt = txt.slice(0, endIdx);
    const eotIdx = txt.indexOf("<|endoftext|>");
    if (eotIdx >= 0) txt = txt.slice(0, eotIdx);
    return txt.trim();
  }

  function extractThinkOutside(rawText) {
    const txt = stripSpecials(rawText);
    const m = txt.match(/<think>([\s\S]*?)<\/think>/);
    if (m) {
      return {
        think: m[1].trim(),
        outside: txt.replace(/<think>[\s\S]*?<\/think>/g, "").trim(),
      };
    }
    return { think: null, outside: txt.trim() };
  }

  function formatColumn(item, who) {
    let raw = "";
    if (who === "gt") raw = item.gold_response || "";
    else if (who === "base") raw = item.base_raw_output || "(Belum dievaluasi)";
    else raw = item.finetuned_raw_output || "(Belum dievaluasi)";

    raw = stripSpecials(raw);
    const parts = extractThinkOutside(raw);
    if (viewMode === "think") {
      return parts.think ? `<think>\n${parts.think}\n</think>` : "(Tidak ada blok <think>...</think> tertutup)";
    }
    if (viewMode === "answer") {
      return parts.outside || "(Kosong / terpotong sebelum </think>)";
    }
    return raw;
  }

  function renderScoreBadges(el, scores) {
    if (!scores) {
      el.innerHTML = "";
      return;
    }
    const tags = [
      ["Jawaban Eksak", scores.exact_answer_acc === 1],
      ["Bahasa ID Murni", scores.indonesian_purity === 1],
      [`Rubrik ${pct(scores.rubric_step_completeness)}`, scores.rubric_step_completeness >= 0.85],
    ];
    if (scores.abstention_acc !== null && scores.abstention_acc !== undefined) {
      tags.push(["Abstention", scores.abstention_acc === 1]);
    }
    el.innerHTML = tags
      .map(([lbl, ok]) => `<span class="tag ${ok ? "ok" : "bad"}">${escapeHtml(lbl)}</span>`)
      .join("");
  }

  function filteredIndices() {
    return samples
      .map((s, i) => ({ s, i }))
      .filter((x) => activeDomain === "all" || x.s.domain === activeDomain)
      .map((x) => x.i);
  }

  function renderSample() {
    const visible = filteredIndices();
    if (!visible.length) return;
    if (!visible.includes(activeIdx)) activeIdx = visible[0];

    $("sample-pills").innerHTML = visible
      .map((idx) => {
        const s = samples[idx];
        return `<button type="button" class="pill ${idx === activeIdx ? "active" : ""}" data-idx="${idx}">${escapeHtml(DOMAIN_LABELS[s.domain] || s.domain)} #${idx + 1}</button>`;
      })
      .join("");

    Array.from($("sample-pills").children).forEach((btn) => {
      btn.addEventListener("click", () => {
        activeIdx = Number(btn.dataset.idx);
        quizRevealed = false;
        $("quiz-input").value = "";
        $("quiz-feedback").innerHTML = "";
        renderSample();
      });
    });

    const item = samples[activeIdx];
    $("sample-meta").textContent = `ID: ${item.id} | Domain: ${item.domain} | Archetype: ${item.archetype} | Gold: ${item.gold_answer}`;
    $("question-domain-label").textContent = DOMAIN_LABELS[item.domain] || item.domain;
    $("question-body").textContent = item.question;

    $("quiz-panel").classList.toggle("hidden", appMode !== "quiz");
    $("explorer-panel").classList.toggle("hidden", appMode === "quiz" && !quizRevealed);

    renderScoreBadges($("gt-badges"), { exact_answer_acc: 1, indonesian_purity: 1, rubric_step_completeness: 1 });
    renderScoreBadges($("base-badges"), item.base_scores);
    renderScoreBadges($("ft-badges"), item.finetuned_scores);

    $("gt-view").textContent = formatColumn(item, "gt");
    $("base-view").textContent = formatColumn(item, "base");
    $("ft-view").textContent = formatColumn(item, "ft");
  }

  function renderMetrics(metrics) {
    const baseOv = (metrics.base || {}).overall || {};
    const ftOv = (metrics.finetuned || {}).overall || {};

    const rows = [
      ["Exact Verifiable Answer Accuracy (n=360)", baseOv.exact_answer_acc, ftOv.exact_answer_acc, false],
      ["Format Tag Compliance (Jawaban Akhir:)", baseOv.format_tag_compliance, ftOv.format_tag_compliance, false],
      ["Bahasa Indonesia Reasoning Purity", baseOv.indonesian_purity_rate, ftOv.indonesian_purity_rate, false],
      ["Non-Indonesian Drift Rate (lower better)", baseOv.non_english_drift_rate, ftOv.non_english_drift_rate, true],
      ["Rubric Step Completeness", baseOv.rubric_step_completeness, ftOv.rubric_step_completeness, false],
      ["Abstention Accuracy (n=60)", baseOv.abstention_acc, ftOv.abstention_acc, false],
    ];

    $("bench-overall-table").innerHTML = rows
      .map(
        ([label, b, f, lb]) =>
          `<tr><td>${escapeHtml(label)}</td><td>${pct(b)}</td><td><strong>${pct(f)}</strong></td>${deltaCell(b, f, lb)}</tr>`
      )
      .join("");

    const baseDom = (metrics.base || {}).per_domain || {};
    const ftDom = (metrics.finetuned || {}).per_domain || {};
    const domKeys = Object.keys(ftDom);
    $("bench-domain-table").innerHTML = domKeys
      .map((dom) => {
        const bd = baseDom[dom] || {};
        const fd = ftDom[dom] || {};
        return `<tr>
          <td>${escapeHtml(DOMAIN_LABELS[dom] || dom)}</td>
          <td>${fd.count ?? "—"}</td>
          <td>${pct(bd.exact_answer_acc)}</td>
          <td><strong>${pct(fd.exact_answer_acc)}</strong></td>
          <td>${pct(bd.indonesian_purity_rate)}</td>
          <td><strong>${pct(fd.indonesian_purity_rate)}</strong></td>
          <td>${pct(fd.rubric_step_completeness)}</td>
        </tr>`;
      })
      .join("");
  }

  function setupControls() {
    const doms = ["all", ...Array.from(new Set(samples.map((s) => s.domain)))];
    $("domain-filter").innerHTML = doms
      .map((d) => `<button type="button" class="pill ${d === activeDomain ? "active" : ""}" data-dom="${escapeHtml(d)}">${escapeHtml(DOMAIN_LABELS[d] || d)}</button>`)
      .join("");
    Array.from($("domain-filter").children).forEach((btn) => {
      btn.addEventListener("click", () => {
        activeDomain = btn.dataset.dom;
        Array.from($("domain-filter").children).forEach((b) => b.classList.toggle("active", b === btn));
        renderSample();
      });
    });

    Array.from($("mode-switch").children).forEach((btn) => {
      btn.addEventListener("click", () => {
        appMode = btn.dataset.appmode;
        Array.from($("mode-switch").children).forEach((b) => b.classList.toggle("active", b === btn));
        renderSample();
      });
    });

    Array.from($("view-tabs").children).forEach((btn) => {
      btn.addEventListener("click", () => {
        viewMode = btn.dataset.view;
        Array.from($("view-tabs").children).forEach((b) => b.classList.toggle("active", b === btn));
        renderSample();
      });
    });

    $("quiz-submit").addEventListener("click", () => {
      const item = samples[activeIdx];
      const userVal = canonicalizeClient($("quiz-input").value, item.answer_type);
      const goldVal = canonicalizeClient(item.gold_answer, item.answer_type);
      const ok = Boolean(userVal) && userVal === goldVal;
      quizScore.attempted += 1;
      if (ok) quizScore.correct += 1;
      quizRevealed = true;
      $("quiz-feedback").innerHTML = ok
        ? `<span class="tag ok">BENAR</span> Jawaban Anda cocok dengan bukti SymPy (${escapeHtml(item.gold_answer)}). Skor kuis: ${quizScore.correct}/${quizScore.attempted}.`
        : `<span class="tag bad">KURANG TEPAT</span> Jawaban Anda (${escapeHtml($("quiz-input").value || "-")}) berbeda dari target SymPy (${escapeHtml(item.gold_answer)}). Bandingkan rantai &lt;think&gt; di bawah!`;
      renderSample();
    });

    $("quiz-reveal").addEventListener("click", () => {
      quizRevealed = true;
      renderSample();
    });
  }

  async function init() {
    try {
      const [samplesRes, metricsRes] = await Promise.all([
        fetch("./data/showcase_samples.json"),
        fetch("./data/eval_metrics.json"),
      ]);
      if (!samplesRes.ok || !metricsRes.ok) {
        throw new Error("Gagal memuat showcase_samples.json atau eval_metrics.json");
      }
      samples = await samplesRes.json();
      const metrics = await metricsRes.json();
      setupControls();
      renderMetrics(metrics);
      renderSample();
    } catch (err) {
      $("status-banner").classList.remove("hidden");
      $("status-banner").textContent = `Catatan: ${err.message}`;
    }
  }

  init();
})();
