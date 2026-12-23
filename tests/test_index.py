"""Tests of the keyword counting.

tests/expected/ holds the output of the original single-file script for the test sentences and for a
synthetic report; the restructured code must reproduce it exactly.
Tests marked xfail document known weaknesses of the counting rules (see README).
"""
import importlib.util
import json

import pandas as pd
import pytest

from aidi import index
from aidi.config import ROOT
from aidi.index import hits_in, load_catalogue, score, term_stats
from aidi.text import clean

EXPECTED = ROOT / "tests/expected"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PATTERNS = load_catalogue()
PATTERNS_CI = load_catalogue(case_insensitive=True)


def ids(text, patterns=PATTERNS):
    return [h[3] for h in hits_in(text, patterns)]


SENTENCES = [
    "We use artificial intelligence (AI) to detect fraud.",
    "Our AI-based credit models and AI/ML platform went live.",
    "Generative AI and GenAI pilots, including gen AI tools.",
    "Large language models (LLMs) such as ChatGPT and GPT-4o.",
    "The EU AI Act (Regulation (EU) 2024/1689) applies from 2026.",
    "The Artificial Intelligence Act introduces rules for high-risk AI systems.",
    "Machine learning, deep learning and neural networks support underwriting.",
    "Supervised learning and unsupervised learning improve clustering algorithms.",
    "Natural language processing and computer vision; speech recognition.",
    "Our chatbot and virtual assistant answer customer questions.",
    "A virtual assistant answers customer questions.",
    "Robo-advisors and robo advice gained clients.",
    "Intelligent automation and cognitive automation reduce costs.",
    "Predictive analytics using AI improved collections.",
    "Predictive analytics improved collections.",
    "Transparency and accountability of AI models are monitored.",
    "Transparency towards shareholders is a core value.",
    "Fairness and bias in algorithmic decision-making are reviewed.",
    "Bias in our lending; AI is used elsewhere.",
    "Model risk from AI models is managed by the second line.",
    "Model risk is managed by the second line.",
    "Cybersecurity, data protection and GDPR compliance for AI tools.",
    "Programmes in cybersecurity, AML/CTF, responsible banking, ESG, AI and compliance courses.",
    "The bank adopted responsible AI principles and an AI policy.",
    "Trustworthy AI and AI ethics guide the AI governance framework.",
    "Human-in-the-loop controls and explainable AI (XAI) are required.",
    "AI literacy training under Article 4 of the AI Act.",
    "Deepfakes and AI-enabled fraud are rising threats.",
    "AI-driven cyber attacks and hallucinations of AI assistants.",
    "Microsoft Copilot and GitHub Copilot were rolled out.",
    "Agentic AI and AI agents; autonomous agents.",
    "Prompt engineering and retrieval-augmented generation.",
    "General-purpose AI models and foundation models.",
    "NLP models and ML models are used.",
    "NLP is used in AI pipelines.",
    "Aviación Antares, A.I.E. and Naviera Trans Gas, A.I.E",
    "Banca ai sensi dell'articolo, column ai, Ai Weiwei.",
    "The ai policy covers cybersecurity.",
    "Creditworthiness assessment and credit scoring with algorithms.",
    "Robustness (i) of AI models and (ii) discrimination in credit scoring.",
    "Automated decision-making — human oversight — applies to AI.",
    "Recommender systems, information extraction and machine translation.",
    "intelligent systems, object recognition, image recognition; kernel methods.",
    "AI risks and AI-related risks, risks associated with artificial intelligence.",
    "AI regulation, AI compliance and regulation of AI; algorithmic bias and AI bias.",
]
SENTENCES += [clean(s.replace(" ", "-\n", 1)) for s in SENTENCES[:5]]
SENTENCES += [" ".join(SENTENCES[i:i + 4]) for i in range(0, len(SENTENCES) - 4, 4)]


SENTENCE_HITS = json.loads((EXPECTED / "sentence_hits.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("i", range(len(SENTENCES)))
def test_hits_match_expected(i):
    assert [list(h) for h in hits_in(SENTENCES[i], PATTERNS)] == SENTENCE_HITS["main"][i]


@pytest.mark.parametrize("i", range(len(SENTENCES)))
def test_hits_match_expected_case_insensitive(i):
    assert [list(h) for h in hits_in(SENTENCES[i], PATTERNS_CI)] == SENTENCE_HITS["case_insensitive"][i]


def test_dropped_terms_are_not_counted():
    text = "AI-enabled fraud, prompt engineering and NLP models in AI systems."
    dropped = {"R09", "G07", "C09"}
    assert dropped & {h.term_id for h in hits_in(text, PATTERNS)}
    assert not dropped & {h.term_id for h in hits_in(text, PATTERNS, frozenset(dropped))}


def test_clean_joins_hyphenated_words_and_spaces():
    assert clean("Machine-\nlearning  and\tAI-\nbased\n\ntools.") == "Machinelearning and AIbased tools."


def test_end_to_end_matches_expected(tmp_path, monkeypatch):
    """A synthetic ESEF report through pipeline steps 1-2 gives the stored hits and scores."""
    pages = "".join(f'<div class="page-break"></div><p>{s}</p><p><span>Consolidat</span><span>ed</span> report</p>'
                    for s in SENTENCES[:30])
    xhtml = f"<html><ix:header>hidden AI AI AI</ix:header><body>{pages}</body></html>"
    rep = tmp_path / "reports/pdf"
    rep.mkdir(parents=True)
    for bank in ("BANKA", "TLVRO"):
        (rep / f"{bank}_AR2025.xhtml").write_text(xhtml, encoding="utf-8")

    o_hits = pd.read_csv(EXPECTED / "end_to_end_hits.csv")
    o_scores = pd.read_csv(EXPECTED / "end_to_end_scores.csv")

    monkeypatch.setattr(index, "REPORTS_DIR", rep)
    monkeypatch.setattr(index, "sample_banks", lambda: ["BANKA", "TLVRO"])
    s1 = load_module("step1", ROOT / "pipeline/01_extract_text.py")
    s2 = load_module("step2", ROOT / "pipeline/02_build_index.py")
    for m in (s1, s2):
        monkeypatch.setattr(m, "INTERIM_DIR", tmp_path / "interim")
    monkeypatch.setattr(s1, "REPORTS_DIR", rep)
    monkeypatch.setattr(s1, "sample_banks", lambda: ["BANKA", "TLVRO"])
    s1.main()
    manifest = pd.read_csv(tmp_path / "interim/text/manifest.csv")
    hits, words = s2.count(manifest, PATTERNS)
    scores = score(hits, words, dict(zip(manifest.bank, manifest.files)))

    assert len(o_hits) > 50 and o_scores.narrative_only.tolist() == [False, True]
    pd.testing.assert_frame_equal(hits.reset_index(drop=True), o_hits, check_dtype=False)
    pd.testing.assert_frame_equal(scores, o_scores, check_dtype=False)


# --- shipped results are internally consistent ---------------------------------------------

@pytest.mark.parametrize("sub", ["", "ci"])
def test_scores_reproduce_from_hits(sub):
    d = ROOT / "results" / sub
    hits, ref = pd.read_csv(d / "hits.csv"), pd.read_csv(d / "scores.csv")
    got = score(hits, dict(zip(ref.bank, ref.words)), dict(zip(ref.bank, ref.files)))
    pd.testing.assert_frame_equal(got, ref, check_dtype=False)


@pytest.mark.parametrize("sub", ["", "ci"])
def test_dropped_terms_absent_from_hits(sub):
    d = ROOT / "results" / sub
    st = pd.read_csv(d / "term_stats.csv")
    assert (st.kept == ~((st.basis == "I") & (st.banks < 3))).all()
    assert not set(st.term_id[~st.kept]) & set(pd.read_csv(d / "hits.csv").term_id)


def test_term_stats_columns_and_terms_match_shipped_file():
    """The shipped file counts the first pass (before dropping), so only structure and flags are compared."""
    stats, _ = term_stats(pd.read_csv(ROOT / "results/hits.csv"))
    shipped = pd.read_csv(ROOT / "results/term_stats.csv")
    assert list(stats.columns) == list(shipped.columns)
    assert stats.term_id.tolist() == shipped.term_id.tolist()


# --- counting rules that hold today --------------------------------------------------------

def test_longest_match_generative_ai():
    assert ids("We piloted generative AI.") == ["G01"]


def test_longest_match_eu_ai_act():
    assert ids("The EU AI Act applies.") == ["R01"]


def test_context_term_needs_anchor():
    assert ids("Transparency towards shareholders matters.") == []
    assert ids("Transparency of AI models matters.") == ["V05", "C02"]


def test_ai_based_is_one_hit():
    assert ids("Our AI-based tools.") == ["C02"]


def test_ai_case_sensitive():
    assert ids("column ai in the template") == []


@pytest.mark.parametrize("bullet", ["\u2022", "\u25aa", "\u25a0", "\u25cf", "\u25e6", "\uf0b7", "\uf0a7"])
def test_every_bullet_ends_context_clause(bullet):
    """\\uf0b7 and \\uf0a7 are the Symbol/Wingdings bullets that PDF text extraction returns as invisible characters."""
    text = f"{bullet} training on artificial intelligence {bullet} courses on digital tools, cybersecurity and ESG"
    assert "R08" not in ids(text)


# --- known weaknesses (xfail) ------------------------------------------------------------

@pytest.mark.xfail(strict=True, reason="abbreviation after its long form is counted again")
def test_definition_counted_once():
    assert len(ids("We use artificial intelligence (AI) in lending.")) == 1


@pytest.mark.xfail(strict=True, reason="A.I. only matches when a letter follows, i.e. the legal form A.I.E")
def test_aie_legal_form_not_counted():
    assert ids("Aviación Antares, A.I.E") == []


@pytest.mark.xfail(strict=True, reason="clause rule does not split comma lists")
def test_comma_list_does_not_satisfy_context():
    assert "R08" not in ids("programmes in cybersecurity, AML, ESG, AI and compliance")


@pytest.mark.xfail(strict=True, reason="context anchor is case-insensitive, unlike the AI keyword")
def test_anchor_case_sensitive():
    assert "R08" not in ids("cybersecurity ai policy")


@pytest.mark.xfail(strict=True, reason="line-end de-hyphenation removes real hyphens")
def test_hyphen_at_line_end_kept():
    assert "C03" in ids(clean("machine-\nlearning models"))


# --- corrected rules used in robustness/counting_rules.py ----------------------------------

def test_skip_abbreviations_counts_definition_once():
    assert len(hits_in("We use artificial intelligence (AI) in lending.", PATTERNS, skip_abbreviations=True)) == 1


def test_recount_without_corrections_equals_main_index():
    from aidi.config import RESULTS_DIR
    recount = pd.read_csv(RESULTS_DIR / "robustness_counting_rules.csv").set_index("fixes")
    assert recount.hits["none"] == len(pd.read_csv(RESULTS_DIR / "hits.csv"))


def test_comma_boundary_ends_context_clause():
    from robustness.counting_rules import BOUNDARY_WITH_COMMA
    text = "programmes in cybersecurity, AML, ESG, AI and compliance"
    assert "R08" not in [h.term_id for h in hits_in(text, PATTERNS, boundary=BOUNDARY_WITH_COMMA)]


def test_case_sensitive_anchor():
    from robustness.counting_rules import ANCHOR_CASE_SENSITIVE
    assert "R08" not in [h.term_id for h in hits_in("cybersecurity ai policy", PATTERNS, anchor=ANCHOR_CASE_SENSITIVE)]
