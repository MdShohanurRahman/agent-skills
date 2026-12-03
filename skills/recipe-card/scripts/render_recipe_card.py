#!/usr/bin/env python3
"""Fill the HTML recipe-card template and optionally export a PDF.

Standard library only for HTML preview. PDF export uses one of:

1. **Chrome / Chromium headless** (preferred when installed) — no Python deps
2. **WeasyPrint** — optional: ``pip install weasyprint``

Examples:
  python3 render_recipe_card.py --json recipe.json --html out/preview.html --pdf out/card.pdf
  python3 render_recipe_card.py --stdin --html preview.html < recipe.json
  python3 render_recipe_card.py \\
    --title "Garlic Butter Shrimp" --cuisine "Coastal" --servings 2 \\
    --total-time "25 min (active 20 min)" --difficulty easy \\
    --allergens "shellfish, dairy" \\
    --ingredient "shrimp:400 g peeled" --ingredient "butter:3 tbsp" \\
    --step "Pat shrimp dry and season." --step "Sauté in butter until pink." \\
    --html /tmp/shrimp.html --pdf /tmp/shrimp.pdf
"""

from __future__ import annotations

import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


DEFAULT_AUTHOR = "Shohanur Rahman"
SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = SKILL_ROOT / "assets" / "recipe-card-template.html"

CHROME_CANDIDATES = (
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "chrome",
)


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def load_recipe(
    json_path: Path | None,
    use_stdin: bool,
    cli: argparse.Namespace,
) -> dict[str, Any]:
    data: dict[str, Any] = {}

    if json_path is not None:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    elif use_stdin:
        raw = sys.stdin.read()
        if not raw.strip():
            raise ValueError("stdin is empty; pass JSON recipe data")
        data = json.loads(raw)

    if not isinstance(data, dict):
        raise ValueError("Recipe JSON must be an object")

    # CLI overrides / fills missing fields.
    mapping = {
        "title": cli.title,
        "cuisine": cli.cuisine,
        "servings": cli.servings,
        "total_time": cli.total_time,
        "difficulty": cli.difficulty,
        "allergens": cli.allergens,
        "notes": cli.notes,
        "author": cli.author,
    }
    for key, value in mapping.items():
        if value is not None:
            data[key] = value

    if cli.ingredient:
        data["ingredients"] = list(cli.ingredient)
    if cli.step:
        data["steps"] = list(cli.step)

    return normalize_recipe(data)


def normalize_recipe(data: dict[str, Any]) -> dict[str, Any]:
    title = str(data.get("title") or data.get("dish") or data.get("name") or "").strip()
    if not title:
        raise ValueError("Recipe requires a title (JSON key 'title' or --title)")

    ingredients = data.get("ingredients") or []
    steps = data.get("steps") or []
    if not isinstance(ingredients, list) or not ingredients:
        raise ValueError("Recipe requires a non-empty ingredients list")
    if not isinstance(steps, list) or not steps:
        raise ValueError("Recipe requires a non-empty steps list")

    def as_text_list(items: list[Any], label: str) -> list[str]:
        out: list[str] = []
        for item in items:
            if isinstance(item, str):
                text = item.strip()
            elif isinstance(item, dict):
                # Support {"name": "flour", "amount": "200g"} or {"text": "..."}.
                if "text" in item:
                    text = str(item["text"]).strip()
                else:
                    name = str(item.get("name") or "").strip()
                    amount = str(item.get("amount") or "").strip()
                    text = f"{amount} {name}".strip() if amount else name
            else:
                text = str(item).strip()
            if not text:
                raise ValueError(f"Empty {label} entry is not allowed")
            out.append(text)
        return out

    servings = data.get("servings", "")
    if isinstance(servings, (int, float)):
        servings_str = str(int(servings)) if float(servings).is_integer() else str(servings)
    else:
        servings_str = str(servings).strip() or "—"

    total_time = str(
        data.get("total_time")
        or data.get("time")
        or "—"
    ).strip()
    active = data.get("active_time")
    if active and "(" not in total_time:
        total_time = f"{total_time} (active {active})"

    notes = data.get("notes")
    if isinstance(notes, list):
        notes_text = " ".join(str(n).strip() for n in notes if str(n).strip())
    else:
        notes_text = str(notes or "").strip()

    return {
        "title": title,
        "cuisine": str(data.get("cuisine") or "—").strip() or "—",
        "servings": servings_str,
        "total_time": total_time or "—",
        "difficulty": str(data.get("difficulty") or "—").strip() or "—",
        "allergens": str(data.get("allergens") or "none obvious").strip() or "none obvious",
        "ingredients": as_text_list(ingredients, "ingredient"),
        "steps": as_text_list(steps, "step"),
        "notes": notes_text,
        "author": str(data.get("author") or DEFAULT_AUTHOR).strip() or DEFAULT_AUTHOR,
    }


def render_html(template: str, recipe: dict[str, Any]) -> str:
    ingredient_html = "\n".join(
        f"      <li>{html.escape(item)}</li>" for item in recipe["ingredients"]
    )
    step_html = "\n".join(
        f"      <li>{html.escape(item)}</li>" for item in recipe["steps"]
    )
    notes = recipe["notes"]
    notes_empty = "false" if notes else "true"
    notes_body = html.escape(notes) if notes else ""

    rendered = template
    replacements = {
        "{{TITLE}}": html.escape(recipe["title"]),
        "{{AUTHOR}}": html.escape(recipe["author"]),
        "{{CUISINE}}": html.escape(recipe["cuisine"]),
        "{{SERVINGS}}": html.escape(recipe["servings"]),
        "{{TOTAL_TIME}}": html.escape(recipe["total_time"]),
        "{{DIFFICULTY}}": html.escape(recipe["difficulty"]),
        "{{ALLERGENS}}": html.escape(recipe["allergens"]),
        "{{NOTES}}": notes_body,
        "{{NOTES_EMPTY}}": notes_empty,
    }
    for token, value in replacements.items():
        rendered = rendered.replace(token, value)

    rendered = rendered.replace("      <!-- INGREDIENTS -->", ingredient_html)
    rendered = rendered.replace("      <!-- STEPS -->", step_html)
    return rendered


def find_chrome() -> str | None:
    env = os.environ.get("CHROME_BIN") or os.environ.get("CHROMIUM_BIN")
    if env and Path(env).exists():
        return env
    for name in CHROME_CANDIDATES:
        path = shutil.which(name)
        if path:
            return path
    return None


def html_to_pdf_chrome(html_path: Path, pdf_path: Path, chrome: str, timeout: float) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    if pdf_path.exists():
        pdf_path.unlink()

    # Chrome requires an absolute file URL.
    file_url = html_path.resolve().as_uri()
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path.resolve()}",
        file_url,
    ]
    # Chrome often hangs after writing the PDF in headless CI/sandbox hosts.
    # Poll for a non-empty file, then terminate the browser promptly.
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    deadline = time.monotonic() + timeout
    stderr_tail = ""
    try:
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                break
            if pdf_path.is_file() and pdf_path.stat().st_size > 0:
                # Give Chrome a brief moment to finish flushing, then stop it.
                time.sleep(0.4)
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait(timeout=3)
                return
            time.sleep(0.2)
        else:
            proc.kill()
            _, stderr_tail = proc.communicate()
            if pdf_path.is_file() and pdf_path.stat().st_size > 0:
                return
            raise RuntimeError(
                "Chrome timed out before writing a PDF. "
                f"stderr: {(stderr_tail or '')[-500:]}"
            )

        stdout, stderr = proc.communicate()
        stderr_tail = stderr or ""
        if pdf_path.is_file() and pdf_path.stat().st_size > 0:
            return
        raise RuntimeError(
            f"Chrome PDF export failed (exit {proc.returncode}). "
            f"stderr: {stderr_tail[-500:]}"
        )
    finally:
        if proc.poll() is None:
            proc.kill()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                pass


def html_to_pdf_weasyprint(html_path: Path, pdf_path: Path) -> None:
    try:
        from weasyprint import HTML  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(
            "WeasyPrint is not installed. Install with: pip install weasyprint"
        ) from exc

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    HTML(filename=str(html_path)).write_pdf(str(pdf_path))


def export_pdf(
    html_path: Path,
    pdf_path: Path,
    engine: str,
    timeout: float,
) -> str:
    """Return the engine used."""
    if engine == "auto":
        chrome = find_chrome()
        if chrome:
            html_to_pdf_chrome(html_path, pdf_path, chrome, timeout=timeout)
            return f"chrome ({chrome})"
        try:
            html_to_pdf_weasyprint(html_path, pdf_path)
            return "weasyprint"
        except RuntimeError:
            raise RuntimeError(
                "No PDF engine available. Install Google Chrome / Chromium, "
                "or run: pip install weasyprint"
            ) from None

    if engine == "chrome":
        chrome = find_chrome()
        if not chrome:
            raise RuntimeError(
                "Chrome/Chromium not found. Set CHROME_BIN or install a browser."
            )
        html_to_pdf_chrome(html_path, pdf_path, chrome, timeout=timeout)
        return f"chrome ({chrome})"

    if engine == "weasyprint":
        html_to_pdf_weasyprint(html_path, pdf_path)
        return "weasyprint"

    raise ValueError(f"Unknown PDF engine: {engine}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Render a recipe card to HTML preview and optional PDF.",
    )
    src = parser.add_mutually_exclusive_group()
    src.add_argument(
        "--json",
        type=Path,
        help="Path to recipe JSON file",
    )
    src.add_argument(
        "--stdin",
        action="store_true",
        help="Read recipe JSON from stdin",
    )

    parser.add_argument("--title", help="Dish name")
    parser.add_argument("--cuisine", help="Cuisine or style")
    parser.add_argument("--servings", help="Serving count (string or number)")
    parser.add_argument("--total-time", dest="total_time", help="Total time string")
    parser.add_argument("--difficulty", help="easy | medium | project")
    parser.add_argument("--allergens", help="Allergen summary")
    parser.add_argument("--notes", help="Optional notes")
    parser.add_argument(
        "--author",
        default=None,
        help=f"Card author (default: {DEFAULT_AUTHOR})",
    )
    parser.add_argument(
        "--ingredient",
        action="append",
        default=[],
        metavar="TEXT",
        help="Ingredient line (repeatable). Overrides JSON ingredients when set.",
    )
    parser.add_argument(
        "--step",
        action="append",
        default=[],
        metavar="TEXT",
        help="Step line (repeatable). Overrides JSON steps when set.",
    )

    parser.add_argument(
        "--template",
        type=Path,
        default=DEFAULT_TEMPLATE,
        help="HTML template path (default: assets/recipe-card-template.html)",
    )
    parser.add_argument(
        "--html",
        type=Path,
        required=True,
        help="Output path for the preview HTML file",
    )
    parser.add_argument(
        "--pdf",
        type=Path,
        help="Optional output path for a downloadable PDF",
    )
    parser.add_argument(
        "--pdf-engine",
        choices=("auto", "chrome", "weasyprint"),
        default="auto",
        help="PDF backend (default: auto)",
    )
    parser.add_argument(
        "--pdf-timeout",
        type=float,
        default=45.0,
        help="Seconds to wait for Chrome PDF export (default: 45)",
    )
    parser.add_argument(
        "--open-hint",
        action="store_true",
        help="Print how to open/serve the HTML preview",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.json is None and not args.stdin and not (args.title and args.ingredient and args.step):
        parser.error(
            "Provide --json PATH, --stdin, or --title plus --ingredient and --step"
        )

    try:
        recipe = load_recipe(args.json, args.stdin, args)
        template = args.template.read_text(encoding="utf-8")
        rendered = render_html(template, recipe)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        eprint(f"Error: {exc}")
        return 1

    args.html.parent.mkdir(parents=True, exist_ok=True)
    args.html.write_text(rendered, encoding="utf-8")
    print(f"HTML preview: {args.html.resolve()}")

    if args.pdf:
        # Chrome print-to-pdf is more reliable against a real file on disk.
        # If the HTML path is remote/odd, write a temp sibling copy.
        html_for_pdf = args.html
        try:
            engine = export_pdf(
                html_for_pdf,
                args.pdf,
                engine=args.pdf_engine,
                timeout=args.pdf_timeout,
            )
        except RuntimeError as exc:
            eprint(f"Error: {exc}")
            return 1
        print(f"PDF ({engine}): {args.pdf.resolve()}")

    if args.open_hint:
        html_path = args.html.resolve()
        print("")
        print("Preview tips:")
        print(f"  • Open in a browser: file://{html_path}")
        print(f"  • Or serve: python3 -m http.server 8765 --directory {html_path.parent}")
        print(f"    then visit http://127.0.0.1:8765/{html_path.name}")
        if args.pdf:
            print(f"  • Download PDF: {args.pdf.resolve()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
