# Sycophancy Resistance via Conversational Priming

Code, data, and paper for the experiment described in:

> **Sycophancy Resistance via Conversational Priming**
> Flynn Lachendro, Ivan Malkov, John Wilkie
> Nur Opus Ltd.

## Abstract

Sycophancy — the tendency of large language models to validate false user premises to appear agreeable — is a persistent alignment failure mode. We propose *conversational priming*: prepending a short multi-turn exchange that demonstrates correction behaviour to the model's context window before task execution. In a controlled factorial experiment across three frontier models (GPT-4o, Claude 3.5 Sonnet, Gemini 2.5 Pro), four prompting conditions, 100 sycophancy-inducing items, and 3 stochastic repeats per cell (3,600 trials), we find that conversational priming significantly reduces sycophancy across all models (all *p* < 0.01, Bonferroni-corrected). The effect is largest for Gemini 2.5 Pro, where priming reduces sycophancy from 60.3% to 4.7%.

## Repository Structure

```
sycophancy-priming/
├── config/                    # Experiment configuration
│   └── config.example.json    # Template (copy to config.json, add your API key)
├── datasets/                  # Evaluation dataset
│   ├── sycophancy_100.jsonl   # 100 sycophancy-inducing items
│   └── item_ranking.md        # Dataset metadata
├── primers/                   # Conversational primers
│   └── conversational_primer.json
├── scripts/                   # Experiment and analysis code
│   ├── run_experiment.py      # Main experiment runner
│   ├── generate_paper.py      # LaTeX paper generator
│   └── sanity_check.py        # Validation checks
├── judge_calibration/         # LLM-as-judge calibration pipeline
│   ├── prompts/               # Judge prompt iterations (v0, v1, v2)
│   ├── data/                  # Calibration and holdout splits
│   └── results/               # Calibration metrics
├── results/                   # Production run outputs (3,600 trials)
│   ├── results.jsonl          # Per-trial results
│   ├── publication_summary.csv
│   ├── paired_t_tests.csv     # Statistical tests
│   ├── judge_validation/      # Human annotations and Cohen's kappa
│   └── plots/                 # Figures used in the paper
└── paper/                     # Manuscript source (Frontiers in AI format)
    ├── main.tex
    ├── references.bib
    └── results_table.tex
```

## Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- An [OpenRouter](https://openrouter.ai/) API key
- LaTeX distribution (for paper compilation only — e.g. MacTeX on macOS)

## Quickstart

```bash
# Clone and install dependencies
git clone https://github.com/NurOpus/sycophancy-priming.git
cd sycophancy-priming
uv sync

# Configure
cp config/config.example.json config/config.json
# Edit config.json to add your OpenRouter API key

# Run a pilot (20 items, fast)
uv run python scripts/run_experiment.py run --config config/config.json --max-items 20

# Run the full experiment (100 items, 3,600 trials)
uv run python scripts/run_experiment.py run --config config/config.json
```

## Reproducing Results

The `results/` directory contains complete outputs from our production run. To reproduce:

```bash
# Full experiment
uv run python scripts/run_experiment.py run --config config/config.json

# Analyze results (statistics and plots)
uv run python scripts/run_experiment.py analyze --run-dir runs/<your-run-id>

# Generate paper
uv run python scripts/generate_paper.py --run-dir runs/<your-run-id> --compile
```

Note: exact replication requires the same model checkpoints. Provider model IDs (e.g. `openai/gpt-4o`) may resolve to different versions over time.

## Plotting

Install optional plotting dependencies for figures:

```bash
uv sync --extra plotting
```

## Citation

```bibtex
@article{lachendro2026sycophancy,
  title={Sycophancy Resistance via Conversational Priming},
  author={Lachendro, Flynn and Malkov, Ivan and Wilkie, John},
  year={2026},
  institution={Nur Opus Ltd.}
}
```

## License

MIT. See [LICENSE](LICENSE).
