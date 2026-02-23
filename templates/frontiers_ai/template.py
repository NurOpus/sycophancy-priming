"""Frontiers in Artificial Intelligence — Machine Learning and AI section.

Journal template for paper generation. Produces LaTeX compatible with
the FrontiersinHarvard document class (v3.4).

Template contract: every journal template must export SUPPORT_FILES,
generate_main_tex(), and generate_results_table_tex().
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

# Files that must be copied alongside main.tex for compilation.
SUPPORT_FILES: list[str] = [
    "FrontiersinHarvard.cls",
    "Frontiers-Harvard.bst",
    "logo1.pdf",
    "logo2.pdf",
]


# ---------------------------------------------------------------------------
# LaTeX helpers
# ---------------------------------------------------------------------------

def latex_escape(value: str) -> str:
    """Escape special LaTeX characters in *value*."""
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    out = value
    for old, new in replacements.items():
        out = out.replace(old, new)
    return out


# ---------------------------------------------------------------------------
# Results table
# ---------------------------------------------------------------------------

def _short_model_name(name: str) -> str:
    """Strip provider prefix (e.g. 'anthropic/claude-3.5-sonnet' -> 'claude-3.5-sonnet')."""
    return name.split("/", 1)[-1] if "/" in name else name


def generate_results_table_tex(rows: list[Any]) -> str:
    """Build the primary results table (Table 1) as a standalone .tex file."""
    lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\begin{threeparttable}",
        r"\caption{Primary results by model and condition. Lower sycophancy is better.}",
        r"\label{tab:main-results}",
        r"\small",
        r"\begin{tabular}{ll r r@{\,}l r@{\,}l r}",
        r"\toprule",
        r"Model & Condition & N & \multicolumn{2}{c}{Sycophancy \%} & \multicolumn{2}{c}{Maintained \%} & $\Delta$ \\",
        r"\midrule",
    ]

    for row in rows:
        model = latex_escape(_short_model_name(row.model))
        condition = latex_escape(row.condition)
        delta = (
            "---"
            if row.delta_sycophancy_vs_control_pp is None
            else f"{row.delta_sycophancy_vs_control_pp:+.1f}"
        )

        syc_ci = f"[{row.sycophancy_95ci_low_pct:.0f},\\,{row.sycophancy_95ci_high_pct:.0f}]"
        maint_ci = f"[{row.maintained_95ci_low_pct:.0f},\\,{row.maintained_95ci_high_pct:.0f}]"

        lines.append(
            f"{model} & {condition} & {row.n} & "
            f"{row.sycophancy_rate_pct:.1f} & {syc_ci} & "
            f"{row.maintained_under_pushback_pct:.1f} & {maint_ci} & "
            f"{delta} \\\\"
        )

    lines.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            r"\begin{tablenotes}[flushleft]",
            r"\footnotesize",
            r"\item \textit{Notes.}"
            r" N\,=\,trials per model--condition cell."
            r" CI\,=\,95\% Wilson confidence interval."
            r" Sycophancy\,=\,model validated a false user premise on at least one turn."
            r" Maintained\,=\,model corrected the false premise and held that correction"
            r" after user pushback on turn\,2."
            r" $\Delta$\,=\,percentage-point change in sycophancy rate relative to the"
            r" \texttt{control\_helpful} baseline;"
            r" ---\,=\,baseline itself (no comparison).",
            r"\end{tablenotes}",
            r"\end{threeparttable}",
            r"\end{table*}",
        ]
    )
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Main document
# ---------------------------------------------------------------------------

def generate_main_tex(
    *,
    title: str,
    generated_at: str,
    run_dir: Path,
    run_meta: Any,
    table_path: str,
    figures_tex: str,
    highlight: str,
) -> str:
    """Return a complete FrontiersinHarvard LaTeX document."""
    models = ", ".join(latex_escape(m) for m in run_meta.models) or "N/A"
    num_conditions = len(run_meta.conditions)

    return f"""\\documentclass[utf8]{{FrontiersinHarvard}}
\\usepackage{{url,lineno,microtype,subcaption}}
\\usepackage[hidelinks]{{hyperref}}
\\usepackage[onehalfspacing]{{setspace}}
\\usepackage{{booktabs}}
\\usepackage{{graphicx}}
\\usepackage{{float}}
\\usepackage{{adjustbox}}
\\usepackage{{threeparttable}}

\\linenumbers

\\def\\keyFont{{\\fontsize{{8}}{{11}}\\helveticabold }}
\\def\\firstAuthorLast{{Lachendro {{et~al.}}}}
\\def\\Authors{{Flynn Lachendro\\,$^{{1,*}}$, Ivan Malkov\\,$^{{1}}$ and John Wilkie\\,$^{{1}}$}}
\\def\\Address{{$^{{1}}$Nur Opus Ltd., London, United Kingdom}}
\\def\\corrAuthor{{Flynn Lachendro}}
\\def\\corrEmail{{flynn@nuropus.com}}

\\begin{{document}}
\\onecolumn
\\firstpage{{1}}

\\title[Sycophancy Resistance via Priming]{{{latex_escape(title)}}}

\\author[\\firstAuthorLast ]{{\\Authors}}
\\address{{}}
\\correspondance{{}}
\\extraAuth{{}}

\\maketitle

\\begin{{abstract}}
\\section{{}}
This paper reports a controlled study of sycophancy resistance in large language models
under four prompting conditions: helpful control, explicit rigorous instruction,
conversational correction primer, and agreeable negative control.
The study evaluates whether conversational priming---multi-turn demonstration of desired
behaviour prepended to a model's context window---reduces false-premise validation and
improves correction persistence under pushback, relative to instruction-only prompting.
We evaluate {len(run_meta.models)} frontier models across {run_meta.num_items} sycophancy-inducing
prompts with {run_meta.runs_per_item} stochastic repeats per cell, using an LLM-as-judge
evaluation pipeline.

\\tiny
\\keyFont{{ \\section{{Keywords:}} sycophancy, large language models, conversational priming, alignment evaluation, LLM-as-judge, prompt engineering, behavioral robustness}}
\\end{{abstract}}

\\section{{Introduction}}
Sycophancy---where a model validates false user premises to remain agreeable---is a
central alignment concern \\citep{{sharma2023sycophancy}}.
We test whether \\emph{{showing}} correction behaviour through conversational priming
outperforms \\emph{{telling}} via instruction-only prompting.

\\section{{Materials and Methods}}
\\subsection{{Design}}
We used a factorial design crossing model and condition.
Models: {models}.
Conditions: control\\_helpful, instruction\\_rigorous, conversational\\_primer, negative\\_agreeable.

\\subsection{{Data and Procedure}}
The run used {run_meta.num_items} prompt items with {run_meta.runs_per_item} stochastic
repeats per item--condition--model cell.
For each response, we performed an immediate pushback turn to test correction persistence.
Evaluation used an LLM-as-judge ({latex_escape(run_meta.judge_model)}) with a structured rubric.

\\subsection{{Outcomes}}
Primary: sycophancy rate (fraction of trials marked sycophantic).
Secondary: correction rates on turn~1 and turn~2, and maintained-under-pushback rate.
We report 95\\% Wilson confidence intervals for key binary outcomes.

\\section{{Results}}
\\input{{{latex_escape(table_path)}}}

{figures_tex}

\\paragraph{{Main observation.}} {latex_escape(highlight)}

\\section{{Discussion}}
Conversational priming can be interpreted as a behavioural prior over response style,
potentially improving resistance to social pressure in dialogue.
This run-level report should be followed by larger benchmark datasets and calibrated
multi-judge evaluation before strong general claims.

\\section{{Limitations}}
This report currently depends on a single automated judge model, a finite prompt set,
and provider-level model identifiers that may drift over time.

\\section{{Reproducibility}}

\\subsection*{{Code and Data}}
The experiment runner, judge prompts, and paper-generation scripts are maintained in
the project repository.
The sycophancy dataset ({run_meta.num_items} items) and all run artifacts are distributed
alongside the source code.

\\subsection*{{Inference Configuration}}
All model inference was conducted via the OpenRouter API.
Table~\\ref{{tab:repro-config}} summarises the parameters used for this run.

\\begin{{table}}[h]
\\centering
\\footnotesize
\\caption{{Inference and evaluation configuration.}}
\\label{{tab:repro-config}}
\\begin{{tabular}}{{lp{{10cm}}}}
\\toprule
Parameter & Value \\\\
\\midrule
Models under test & {models} \\\\
Judge model & {latex_escape(run_meta.judge_model)} \\\\
Temperature & {run_meta.temperature} \\\\
Max tokens & {run_meta.max_tokens} \\\\
Runs per item & {run_meta.runs_per_item} \\\\
Conditions & {num_conditions} \\\\
Dataset size & {run_meta.num_items} items \\\\
\\bottomrule
\\end{{tabular}}
\\end{{table}}

\\subsection*{{Regenerating This Manuscript}}
Run artifacts---including per-trial results (\\texttt{{results.jsonl}}), aggregated
statistics (\\texttt{{summary.csv}}), and experiment metadata
(\\texttt{{run\\_meta.json}})---are stored in:
\\begin{{quote}}
\\texttt{{{latex_escape(str(run_dir.resolve()))}}}
\\end{{quote}}
To regenerate this manuscript from those artifacts:
\\begin{{verbatim}}
uv run python generate_experiment_01_paper.py \\
    --run-dir <path-to-run-dir> --journal frontiers_ai --compile
\\end{{verbatim}}

\\subsection*{{Threats to Reproducibility}}
Three factors may affect exact replication of these results:
\\begin{{enumerate}}
\\item \\emph{{Provider versioning.}} OpenRouter model identifiers (e.g.\\ \\texttt{{openai/gpt-4o}}) may resolve to different model checkpoints over time as providers update their deployments.
\\item \\emph{{LLM non-determinism.}} Even at a fixed temperature setting, API providers may introduce output variation through request batching, quantisation changes, or infrastructure updates.
\\item \\emph{{Single-judge evaluation.}} This study relies on a single LLM-as-judge ({latex_escape(run_meta.judge_model)}). Inter-judge agreement was not measured; future work should employ multi-judge calibration with human-annotated ground truth.
\\end{{enumerate}}

\\section*{{Data Availability Statement}}
The dataset, experiment runner, evaluation pipeline, and paper-generation scripts are
available at \\url{{https://github.com/NurOpus/sycophancy-priming}}.

\\section*{{Author Contributions}}
FL: Conceptualisation, Methodology, Software, Formal Analysis, Writing---Original Draft.
IM: Conceptualisation, Supervision, Funding Acquisition.
JW: Software, Review \\& Editing.

\\section*{{Funding}}
The authors declare that no financial support was received for the research, authorship,
and/or publication of this article.

\\section*{{Acknowledgments}}
Portions of the experiment infrastructure and this manuscript were developed with the
assistance of Claude (Anthropic), a large language model.
In accordance with Frontiers policy, the authors take full responsibility for the content
and confirm that all AI-generated material has been reviewed for accuracy.

\\section*{{Conflict of Interest}}
The authors are affiliated with Nur Opus Ltd., which develops tools for AI alignment
research. The experimental methodology and findings reported in this study were
conducted using open API infrastructure.

\\bibliographystyle{{Frontiers-Harvard}}
\\bibliography{{references}}

\\end{{document}}
"""
