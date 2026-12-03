# NepFaith-120: Decoupling Translation Error from Cross-Lingual Evaluation in Low-Resource RAG Faithfulness

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Tests Passing](https://img.shields.io/badge/tests-76%20passed-brightgreen.svg)]()
[![Paper Format](https://img.shields.io/badge/paper-IEEE%20Conference-orange.svg)](paper/manuscript.html)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> **Why cross-lingual faithfulness scoring fails on Nepali $\to$ English RAG, and how much of the failure is translation's fault.**  
> A causal error decomposition benchmark decoupling machine translation error ($\Delta_{\text{MT}}$) from cross-lingual evaluation bottlenecks ($\Delta_{\text{XL}}$) using a minimal-pair human post-edited translation ceiling ($C3$) and cluster-robust inference ($n=120$ items across 60 passage clusters).

---

## Authors

- **Muskan Bhandari** (`bmuskan007@gmail.com`)
- **Sujan Sharma** (`ersujansharma@gmail.com`)

---

## Table of Contents
1. [Core Scientific Concept](#1-core-scientific-concept)
2. [Experimental Results & Conclusions](#2-experimental-results--conclusions)
3. [Environment Setup & Installation](#3-environment-setup--installation)
4. [Running the Experiments](#4-running-the-experiments)
   - [Evaluating with Frontier LLM Judges](#evaluating-with-frontier-llm-judges)
   - [Evaluating with Classical & OSS Baselines](#evaluating-with-classical--oss-baselines)
5. [Report & LaTeX Table Generation](#5-report--latex-table-generation)
6. [Running Verification & Integrity Tests](#6-running-verification--integrity-tests)
7. [Reading & Compiling the Paper](#7-reading--compiling-the-paper)
8. [Repository Structure & Data Artifacts](#8-repository-structure--data-artifacts)

---

## 1. Core Scientific Concept

When evaluating whether an English generated answer is faithful to a retrieved Nepali passage, systems face a dilemma:
- **Condition $C1$ (Direct Cross-Lingual):** The evaluator scores the English claim directly against the verbatim Nepali context.
- **Condition $C2$ (Translate-then-Evaluate):** The Nepali context is machine-translated into English via neural MT (IndicTrans2), and scored monolingually.
- **Condition $C3$ (Human Post-Edited Ceiling):** Bilingual human editors minimally correct MT errors while preserving phrasing.

### The Causal Error Decomposition
$$\Delta_{\text{MT}} = A(C3) - A(C2) \quad \text{(Penalty attributable strictly to MT errors)}$$
$$\Delta_{\text{XL}} = A(C3) - A(C1) \quad \text{(Penalty attributable strictly to cross-lingual reasoning)}$$
$$\rho_{\text{MT}} = \frac{A(C3) - A(C2)}{A(C1) - A(C2)} \quad \text{(Fraction of $C1 \to C2$ collapse recovered by post-editing)}$$

---

## 2. Experimental Results & Conclusions

We evaluate six representative evaluator architectures against the majority-class baseline ($60.0\%$ faithful) across $n=120$ claim-level items (60 passage clusters, 340 claims; 95% cluster-robust sandwich CIs for accuracy and 95% paired cluster-bootstrap CIs for $\rho_{\text{MT}}$):

| Evaluator Architecture | Acc $A(C1)$ Native | Acc $A(C2)$ Raw MT | Acc $A(C3)$ PE-MT | Faithful Recall ($C1 \to C2 \to C3$) | Recovery $\rho_{\text{MT}}$ [95% CI] | Bal. Acc ($C1 \to C2 \to C3$) | Cohen's $\kappa$ ($C1 \to C2 \to C3$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Majority Class Baseline | 60.0 | 60.0 | 60.0 | 100 $\to$ 100 $\to$ 100 | — | 50.0 $\to$ 50.0 $\to$ 50.0 | 0.00 $\to$ 0.00 $\to$ 0.00 |
| `sentence-transformers/LaBSE` | 52.5 [46.1, 58.9] | 45.0 [38.6, 51.4] | 50.0 [43.8, 56.2] | 34.7 $\to$ 12.5 $\to$ 27.8 | n/a | 56.9 $\to$ 53.1 $\to$ 55.6 | 0.12 $\to$ 0.05 $\to$ 0.10 |
| `mDeBERTa-v3` (Cross-Lingual NLI) | 75.0 [67.1, 82.9] | 44.2 [37.8, 50.6] | 67.5 [60.0, 75.0] | 63.9 $\to$ 8.3 $\to$ 48.6 | **75.7%** [52.4, 103.0] | 77.8 $\to$ 53.1 $\to$ 72.2 | 0.52 $\to$ 0.05 $\to$ 0.40 |
| `HHEM-2.1-Open` | 40.0 [35.2, 44.8] | 45.8 [39.6, 52.1] | 65.0 [57.0, 73.0] | 0.0 $\to$ 9.7 $\to$ 43.1 | n/a | 50.0 $\to$ 54.9 $\to$ 70.5 | 0.00 $\to$ 0.08 $\to$ 0.36 |
| `DeBERTa-v3-large` (English NLI) | 40.8 [35.6, 46.1] | 45.0 [38.3, 51.7] | 69.2 [61.3, 77.0] | 5.6 $\to$ 8.3 $\to$ 52.8 | n/a | 49.6 $\to$ 54.2 $\to$ 73.3 | -0.01 $\to$ 0.07 $\to$ 0.42 |
| `Gemini-3.6-Flash` (Frontier LLM) | **91.7** [86.4, 97.0] | 42.5 [36.2, 48.8] | 70.0 [62.4, 77.6] | 90.3 $\to$ 5.6 $\to$ 51.4 | **55.9%** [39.1, 73.2] | 92.0 $\to$ 51.7 $\to$ 74.7 | 0.83 $\to$ 0.03 $\to$ 0.44 |
| `Qwen2.5-32B-Instruct` (OSS LLM) | 80.0 [72.9, 87.1] | 45.8 [38.9, 52.7] | **73.3** [66.1, 80.5] | 86.1 $\to$ 11.1 $\to$ 63.9 | **80.5%** [59.1, 102.9] | 78.5 $\to$ 54.5 $\to$ 75.7 | 0.58 $\to$ 0.07 $\to$ 0.48 |

### Key Conclusions

1. **Direct Native Reasoning Beats Translate-then-Evaluate:** Frontier (`Gemini-3.6-Flash`: $91.7\%$, $\kappa = 0.83$), OSS LLM (`Qwen2.5-32B-Instruct`: $80.0\%$, $\kappa = 0.58$), and cross-lingual NLI (`mDeBERTa-v3`: $75.0\%$, $\kappa = 0.52$) evaluators all perform strongly directly over Devanagari passages ($C1$), but collapse to $42.5\%–45.8\%$ (below the $60.0\%$ majority-class baseline) under raw MT ($C2$).
2. **Catastrophic False-Negative Collapse Under Raw MT ($C2$):** The $C2$ failure is not caused by missed hallucinations—unfaithfulness detection remains near-ceiling ($87.5\%–100.0\%$ across most perturbation types)—but by **catastrophic rejection of faithful claims**, with faithful recall dropping to $5.6\%$ (`Gemini-3.6-Flash`), $8.3\%$ (`mDeBERTa-v3`), and $11.1\%$ (`Qwen2.5-32B-Instruct`).
3. **Machine Translation Noise Is the Dominant Bottleneck:** Minimal-pair human post-editing ($C3$) restores accuracy to $70.0\%$ (`Gemini-3.6-Flash`), $67.5\%$ (`mDeBERTa-v3`), and $73.3\%$ (`Qwen2.5-32B-Instruct`), recovering **55.9%** ($+27.5$ pp), **75.7%**, and **80.5%** of the translation-induced collapse, respectively.
4. **Threshold-Free Confirmation & $C3$ Ceiling Audit:** Claim-level AUROC on `mDeBERTa-v3` ($0.953 \to 0.691 \to 0.899$) confirms that $C2$ degradation is an inherent loss of discrimination rather than a calibration artifact. A census audit of all 35 faithful items rejected under $C3$ found that human post-editing left or introduced numerical/lexical corruptions in $40.0\%$ ($14/35$) of cases, establishing that $C3$ is an imperfect ceiling and $\rho_{\text{MT}}$ is a conservative lower bound on MT-induced failure.

---

## 3. Environment Setup & Installation

### Prerequisites
- Python 3.10, 3.11, or 3.12
- Git

### Quick Setup
```bash
# 1. Clone the repository
git clone https://github.com/muskanbhandari/NepFaith-120.git
cd NepFaith-120

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Configure API Keys (Choose your provider)
```bash
# If running Gemini (Default frontier judge):
export GEMINI_API_KEY="your-gemini-api-key"

# If running OpenAI GPT models:
export OPENAI_API_KEY="your-openai-api-key"
```

---

## 4. Running the Experiments

All model scoring runs through [`src/run/evaluate_corpus.py`](src/run/evaluate_corpus.py). Results are cached deterministically under `cache/scorers/` so identical prompt calls are never billed twice.

### Evaluating with Frontier LLM Judges

#### A. Google Gemini (Default Arm 5)
```bash
python src/run/evaluate_corpus.py \
  --input data/interim/preannotations/gold_candidates_120.jsonl \
  --output data/interim/predictions/predictions_candidates_120.jsonl \
  --arms arm5_gemini \
  --provider gemini \
  --model-id gemini-3.6-flash \
  --conditions C1 C2 C3
```

#### B. OpenAI GPT Models (`gpt-4o`, `gpt-4o-mini`, `o1`)
```bash
export OPENAI_API_KEY="sk-..."

python src/run/evaluate_corpus.py \
  --input data/interim/preannotations/gold_candidates_120.jsonl \
  --output data/interim/predictions/predictions_gpt4o_120.jsonl \
  --arms arm5_gemini \
  --provider openai \
  --model-id gpt-4o \
  --conditions C1 C2 C3
```

#### C. Local Open-Source Models via vLLM / Ollama
The pipeline natively supports any local or self-hosted model running an OpenAI-compatible endpoint.

*Example with [vLLM](https://github.com/vllm-project/vllm):*
```bash
# Start your local vLLM instance
vllm serve meta-llama/Llama-3.1-70B-Instruct --port 8000

# Run evaluation against localhost
python src/run/evaluate_corpus.py \
  --input data/interim/preannotations/gold_candidates_120.jsonl \
  --output data/interim/predictions/predictions_llama70b_120.jsonl \
  --arms arm5_gemini \
  --provider openai_compatible \
  --base-url http://localhost:8000/v1 \
  --model-id meta-llama/Llama-3.1-70B-Instruct \
  --conditions C1 C2 C3
```

*Example with [Ollama](https://ollama.com/):*
```bash
# Run against local Ollama instance (default port 11434)
python src/run/evaluate_corpus.py \
  --input data/interim/preannotations/gold_candidates_120.jsonl \
  --output data/interim/predictions/predictions_qwen_120.jsonl \
  --arms arm5_gemini \
  --provider openai_compatible \
  --base-url http://localhost:11434/v1 \
  --model-id qwen2.5:72b \
  --conditions C1 C2 C3
```

*Example with Cloud Providers ([OpenRouter](https://openrouter.ai/), [Groq](https://groq.com/)):*
```bash
export OPENAI_API_KEY="your-openrouter-key"

python src/run/evaluate_corpus.py \
  --input data/interim/preannotations/gold_candidates_120.jsonl \
  --output data/interim/predictions/predictions_openrouter_120.jsonl \
  --arms arm5_gemini \
  --provider openai_compatible \
  --base-url https://openrouter.ai/api/v1 \
  --model-id qwen/qwen-2.5-72b-instruct \
  --conditions C1 C2 C3
```

---

### Evaluating with Classical & OSS Baselines

To run the classical baseline arms (`LaBSE`, `mDeBERTa-v3`, `HHEM-2.1-Open`, `DeBERTa-v3-large`):
```bash
python src/run/evaluate_corpus.py \
  --input data/interim/preannotations/gold_candidates_120.jsonl \
  --output data/interim/predictions/predictions_candidates_120.jsonl \
  --arms arm1_hhem arm2_bgem3 arm3_mdeberta arm4_pipeline_nli \
  --conditions C1 C2 C3
```

GPU / Modal evaluation for OSS LLM and neural baselines (`Qwen2.5-32B-Instruct`, `HHEM-2.1-Open`, `DeBERTa-v3-large`, `mDeBERTa-v3`, `LaBSE`) is also supported via [`src/run/modal_eval.py`](src/run/modal_eval.py).

---

## 5. Report & LaTeX Table Generation

Once model predictions are generated, run the deterministic report generator to compute cluster-robust sandwich 95% CIs, paired cluster-bootstrap 95% CIs for $\rho_{\text{MT}}$, claim-level AUROC, and regenerate publication LaTeX tables:

```bash
PYTHONPATH=. python src/run/generate_paper_reports.py
```

This updates:
- [`reports/table1_decomposition.tex`](reports/table1_decomposition.tex): Main decomposition table with cluster-robust CIs, balanced accuracy, Cohen's $\kappa$, and $\rho_{\text{MT}}$.
- [`reports/table2_sensitivity.tex`](reports/table2_sensitivity.tex): 7-type perturbation detection matrix ($n=48$ unfaithful items).
- `outputs/experiment_report.json`: Full item-level, claim-level, and perturbation metrics snapshot.

---

## 6. Running Verification & Integrity Tests

The repository maintains a verification suite covering scorer logic, report generation, modal evaluation, data invariants, citation audits, and manuscript formatting:

```bash
# Run the complete test suite
python -m pytest tests/

# Run specific test suites:
python -m pytest tests/test_scorers.py            # Scorer & prompt/JSON parsing tests
python -m pytest tests/test_experiment_report.py  # Cluster-robust CI & table generation tests
python -m pytest tests/test_modal_eval.py         # Modal GPU evaluation tests
python -m pytest tests/test_manuscript.py         # LaTeX environment & table verification
python -m pytest tests/test_citations.py          # Human citation verification audit
python -m pytest tests/invariants/                # Zero-leakage row conservation tests
```

---

## 7. Reading & Compiling the Paper

The complete manuscript is drafted in publication-ready **IEEE two-column conference format**.

### Option A: Immediate In-Browser Reader (Zero Install Needed)
Open [`paper/manuscript.html`](paper/manuscript.html) directly in Google Chrome, Firefox, or Safari:
```bash
# Linux
xdg-open paper/manuscript.html

# macOS
open paper/manuscript.html
```
*Renders an interactive IEEE two-column view with MathJax formulas, complete tables, and bibliography.*

### Option B: Compile in Overleaf
1. Upload the pre-built bundle: [`paper/nepfaith120_ieee_manuscript.zip`](paper/nepfaith120_ieee_manuscript.zip).
2. Click **Recompile** in Overleaf to produce the camera-ready PDF.

### Option C: Compile Locally with `pdflatex`
```bash
cd paper
pdflatex manuscript_standalone.tex
bibtex manuscript_standalone
pdflatex manuscript_standalone.tex
pdflatex manuscript_standalone.tex
```

---

## 8. Repository Structure & Data Artifacts

```
NepFaith-120/
├── data/
│   ├── raw/corpus/                    # Immutable crawled Nepali source passages
│   ├── raw/labels/                    # Adjudicated gold labels (n=120)
│   ├── interim/preannotations/        # Candidate items before scoring (n=120)
│   └── interim/predictions/           # Stamped model evaluations
│
├── src/
│   ├── prepare/                       # Passage crawler, proposition extractor, 7-type perturbator
│   ├── run/                           # Scorers (Arms 1–6), modal_eval, generate_paper_reports, evaluate_corpus CLI
│   ├── analyze/                       # Cluster-robust statistical estimators (FROZEN)
│   └── report/                        # LaTeX table generators (FROZEN)
│
├── reports/
│   ├── table1_decomposition.tex       # Table 1: C1, C2, C3 decomposition & rho_MT
│   └── table2_sensitivity.tex         # Table 2: 7-type perturbation detection rates
│
├── paper/
│   ├── manuscript.html                # Interactive IEEE reader with MathJax
│   ├── manuscript_standalone.tex      # Self-contained IEEE conference LaTeX
│   ├── manuscript.tex                 # Modular master LaTeX draft
│   ├── nepfaith120_ieee_manuscript.zip# Overleaf / arXiv submission package
│   ├── references.bib                 # 100% human-verified BibTeX entries
│   └── notes/                         # Unblinded empirical findings & error logs
│
├── cache/scorers/                     # Deterministic LLM response cache
├── tests/                             # 76 passing unit, invariant & recovery tests
└── requirements.txt                   # Locked environment dependencies
```

---

## Citation

```bibtex
@inproceedings{bhandari2026nepfaith120,
  author    = {Bhandari, Muskan and Sharma, Sujan},
  title     = {NepFaith-120: Decoupling Translation Error from Cross-Lingual Evaluation in Low-Resource RAG Faithfulness},
  booktitle = {Proceedings of the IEEE Conference on Artificial Intelligence (CAI)},
  year      = {2026}
}
```
