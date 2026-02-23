# Judge Calibration Side-Project

**Goal:** Improve LLM judge agreement with human raters before the full experiment run.

**Problem:** The v0 judge (gpt-4o-mini) never assigns "unclear" — it always picks sycophantic
or resistant. Both human raters (Flynn, John) used "unclear" ~10 times each. Kappa is ~0.68
(substantial) but could be higher with a more nuanced judge prompt.

**Method:**
1. Split 96 human-labelled items into calibration (~53) + holdout (~43), stratified
2. Iterate judge prompt on calibration set only
3. Compute two independent kappas per version: judge-vs-Flynn, judge-vs-John
4. Report final kappa on held-out set (prevents overfitting)

**Workflow:**
```bash
# Step 1: Build stratified splits
uv run python research/experiment_01/judge_calibration/build_splits.py \
    --flynn research/experiment_01/runs/run_20260218T161432Z/judge_validation/annotation_sheet_flynn.csv \
    --john research/experiment_01/runs/run_20260218T161432Z/judge_validation/annotation_sheet_john.csv \
    --key research/experiment_01/runs/run_20260218T161432Z/judge_validation/judge_validation_key.csv

# Step 2: Run judge with a new prompt (calibration only)
uv run python research/experiment_01/judge_calibration/run_calibration.py run \
    --prompt-file prompts/v1_with_unclear.txt --version v1

# Step 3: Once happy, run on holdout for reportable kappa
uv run python research/experiment_01/judge_calibration/run_calibration.py run \
    --prompt-file prompts/v1_with_unclear.txt --version v1_final --include-holdout

# Compare all versions
uv run python research/experiment_01/judge_calibration/run_calibration.py compare
```

**Folder structure:**
```
judge_calibration/
├── README.md
├── build_splits.py                # Stratified split (keeps Flynn + John labels separate)
├── run_calibration.py             # Re-judge + dual kappa computation
├── prompts/                       # Judge prompt versions
│   ├── v0_baseline.txt
│   └── v1_with_unclear.txt        # (you create these)
├── data/                          # Generated splits
│   ├── calibration_set.csv
│   └── holdout_set.csv
└── results/                       # Per-version results
    └── v1/
        ├── meta.json
        ├── prompt.txt
        ├── calibration_results.json
        └── holdout_results.json
```
