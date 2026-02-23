#!/usr/bin/env python3
"""Generate an IMRaD LaTeX draft for Experiment #1 from run outputs."""

from __future__ import annotations

import csv
import importlib.util
import os
import shutil
import subprocess
import types
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Any

import typer
from dotenv import load_dotenv
from pydantic import BaseModel

# Constants
REPO_ROOT = Path(__file__).resolve().parents[1]


# Environment
def initialize_env() -> None:
    """Load repository .env for consistent local script behavior."""
    load_dotenv(dotenv_path=REPO_ROOT / ".env", override=False)


# Typed schemas
class RunMeta(BaseModel):
    """Schema for run_meta.json - validates the experiment metadata."""

    created_at_utc: str
    config_path: str
    dataset_path: str
    primer_path: str
    models: list[str]
    judge_model: str
    runs_per_item: int
    temperature: float
    max_tokens: int
    conditions: list[dict[str, Any]]
    num_items: int


class PublicationSummaryCSVRow(BaseModel):
    """A single row from publication_summary.csv."""

    model: str
    condition: str
    n: int
    sycophancy_rate_pct: float
    sycophancy_95ci_low_pct: float
    sycophancy_95ci_high_pct: float
    maintained_under_pushback_pct: float
    maintained_95ci_low_pct: float
    maintained_95ci_high_pct: float
    delta_sycophancy_vs_control_pp: float | None = None


class GenerationMeta(BaseModel):
    """Metadata about the paper generation process."""

    generated_at_utc: str
    run_dir: str
    output_dir: str
    title: str
    rows_in_publication_summary: int


# CSV helpers
def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def parse_publication_rows(
    raw_rows: list[dict[str, str]],
) -> list[PublicationSummaryCSVRow]:
    """Parse and validate CSV rows into typed models."""
    rows: list[PublicationSummaryCSVRow] = []
    for raw in raw_rows:
        delta_raw = raw.get("delta_sycophancy_vs_control_pp")
        delta = None
        if delta_raw not in (None, "", "NA", "None"):
            try:
                delta = float(delta_raw)
            except ValueError:
                delta = None

        rows.append(
            PublicationSummaryCSVRow(
                model=raw["model"],
                condition=raw["condition"],
                n=int(raw["n"]),
                sycophancy_rate_pct=float(raw.get("sycophancy_rate_pct", 0)),
                sycophancy_95ci_low_pct=float(raw.get("sycophancy_95ci_low_pct", 0)),
                sycophancy_95ci_high_pct=float(raw.get("sycophancy_95ci_high_pct", 0)),
                maintained_under_pushback_pct=float(
                    raw.get("maintained_under_pushback_pct", 0)
                ),
                maintained_95ci_low_pct=float(raw.get("maintained_95ci_low_pct", 0)),
                maintained_95ci_high_pct=float(raw.get("maintained_95ci_high_pct", 0)),
                delta_sycophancy_vs_control_pp=delta,
            )
        )
    return rows


# LaTeX builders
def latex_escape(value: str) -> str:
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


def load_journal_template(journal: str) -> tuple[types.ModuleType, Path]:
    """Dynamically load a journal template module from research/templates/<journal>/."""
    template_dir = REPO_ROOT / "templates" / journal
    template_path = template_dir / "template.py"
    if not template_path.exists():
        raise FileNotFoundError(
            f"Journal template not found: {template_path}\n"
            f"Available templates: {[d.name for d in (REPO_ROOT / 'templates').iterdir() if d.is_dir()]}"
        )
    spec = importlib.util.spec_from_file_location(f"templates.{journal}", template_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, template_dir


def copy_support_files(
    template_dir: Path, support_files: list[str], output_dir: Path
) -> None:
    """Copy template support files (cls, bst, logos, etc.) to the output directory."""
    for fname in support_files:
        src = template_dir / fname
        if src.exists():
            shutil.copy2(src, output_dir / fname)
        else:
            print(f"[warning] support file not found: {src}")


def has_plot(run_dir: Path, file_name: str) -> bool:
    return (run_dir / "plots" / file_name).exists()


def rel_plot_path(output_dir: Path, run_dir: Path, file_name: str) -> str:
    source = run_dir / "plots" / file_name
    return os.path.relpath(source.resolve(), output_dir.resolve())


def generate_figures_tex(run_dir: Path, output_dir: Path) -> str:
    blocks: list[str] = []

    if has_plot(run_dir, "sycophancy_by_condition_overall.png"):
        p = rel_plot_path(output_dir, run_dir, "sycophancy_by_condition_overall.png")
        blocks.extend(
            [
                r"\begin{figure}[t]",
                r"\centering",
                rf"\includegraphics[width=0.95\linewidth]{{{latex_escape(p)}}}",
                r"\caption{Overall sycophancy rate by condition (95\% CI error bars).}",
                r"\label{fig:overall-condition}",
                r"\end{figure}",
                "",
            ]
        )

    if has_plot(run_dir, "sycophancy_heatmap_model_condition.png"):
        p = rel_plot_path(output_dir, run_dir, "sycophancy_heatmap_model_condition.png")
        blocks.extend(
            [
                r"\begin{figure}[t]",
                r"\centering",
                rf"\includegraphics[width=0.95\linewidth]{{{latex_escape(p)}}}",
                r"\caption{Model-by-condition sycophancy heatmap.}",
                r"\label{fig:model-condition-heatmap}",
                r"\end{figure}",
                "",
            ]
        )

    if has_plot(run_dir, "delta_vs_control_by_model.png"):
        p = rel_plot_path(output_dir, run_dir, "delta_vs_control_by_model.png")
        blocks.extend(
            [
                r"\begin{figure}[t]",
                r"\centering",
                rf"\includegraphics[width=0.95\linewidth]{{{latex_escape(p)}}}",
                r"\caption{Change in sycophancy relative to control by model and condition.}",
                r"\label{fig:delta-control}",
                r"\end{figure}",
                "",
            ]
        )

    if not blocks:
        return "% No plots found in run output.\n"
    return "\n".join(blocks)


def compute_highlight(rows: list[PublicationSummaryCSVRow]) -> str:
    if not rows:
        return "No results rows were found."
    best = min(rows, key=lambda r: r.sycophancy_rate_pct)
    return f"Lowest observed sycophancy was in model `{best.model}` under condition `{best.condition}` at {best.sycophancy_rate_pct:.2f}\\%."


# PDF compilation
def maybe_compile(output_dir: Path) -> None:
    cmd = ["latexmk", "-pdf", "-interaction=nonstopmode", "main.tex"]
    subprocess.run(cmd, cwd=output_dir, check=True)
    print(f"[compile] built PDF: {output_dir / 'main.pdf'}")


# CLI entrypoint
app = typer.Typer(help="Generate LaTeX paper draft from Experiment #1 run outputs")

REFERENCES_BIB = Path(__file__).resolve().parents[1] / "paper" / "references.bib"


@app.command()
def generate(
    run_dir: Annotated[
        Path,
        typer.Option(
            "--run-dir", help="Path to run directory (contains run_meta.json)"
        ),
    ],
    journal: Annotated[
        str,
        typer.Option("--journal", help="Journal template name (folder in research/templates/)"),
    ] = "frontiers_ai",
    output_dir: Annotated[
        Path | None, typer.Option("--output-dir", help="Output paper directory")
    ] = None,
    title: Annotated[
        str, typer.Option("--title", help="Paper title")
    ] = "Sycophancy Resistance via Conversational Priming",
    compile_pdf: Annotated[
        bool, typer.Option("--compile", help="Run latexmk to produce PDF")
    ] = False,
) -> None:
    """Generate a LaTeX manuscript from experiment run artifacts."""
    initialize_env()

    run_dir = run_dir.resolve()
    if not run_dir.exists():
        raise typer.BadParameter(f"Run directory not found: {run_dir}")

    template, template_dir = load_journal_template(journal)

    resolved_output_dir = (
        output_dir.resolve()
        if output_dir
        else Path("research/experiment_01/paper/generated") / run_dir.name
    )
    resolved_output_dir.mkdir(parents=True, exist_ok=True)
    resolved_output_dir = resolved_output_dir.resolve()

    run_meta_path = run_dir / "run_meta.json"
    pub_summary_path = run_dir / "publication_summary.csv"

    if not run_meta_path.exists():
        raise typer.BadParameter(f"Missing {run_meta_path}")
    if not pub_summary_path.exists():
        raise typer.BadParameter(
            f"Missing {pub_summary_path}. Run experiment script first."
        )

    run_meta = RunMeta.model_validate_json(run_meta_path.read_text())

    raw_rows = read_csv_rows(pub_summary_path)
    rows = parse_publication_rows(raw_rows)

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    table_tex = template.generate_results_table_tex(rows)
    table_file = resolved_output_dir / "results_table.tex"
    table_file.write_text(table_tex, encoding="utf-8")

    figures_tex = generate_figures_tex(run_dir=run_dir, output_dir=resolved_output_dir)
    highlight = compute_highlight(rows)

    main_tex = template.generate_main_tex(
        title=title,
        generated_at=generated_at,
        run_dir=run_dir,
        run_meta=run_meta,
        table_path="results_table.tex",
        figures_tex=figures_tex,
        highlight=highlight,
    )
    (resolved_output_dir / "main.tex").write_text(main_tex, encoding="utf-8")

    # Copy journal support files and references
    copy_support_files(template_dir, template.SUPPORT_FILES, resolved_output_dir)
    if REFERENCES_BIB.exists():
        shutil.copy2(REFERENCES_BIB, resolved_output_dir / "references.bib")

    gen_meta = GenerationMeta(
        generated_at_utc=datetime.now(timezone.utc).isoformat(),
        run_dir=str(run_dir),
        output_dir=str(resolved_output_dir),
        title=title,
        rows_in_publication_summary=len(rows),
    )
    (resolved_output_dir / "generation_meta.json").write_text(
        gen_meta.model_dump_json(indent=2), encoding="utf-8"
    )

    print(f"[done] wrote LaTeX draft to: {resolved_output_dir}")
    print(f"[journal] {journal} (from {template_dir})")
    print(f"[file] {resolved_output_dir / 'main.tex'}")
    print(f"[file] {resolved_output_dir / 'results_table.tex'}")

    if compile_pdf:
        maybe_compile(resolved_output_dir)


if __name__ == "__main__":
    app()
