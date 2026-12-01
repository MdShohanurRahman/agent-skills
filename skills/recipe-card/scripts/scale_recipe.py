#!/usr/bin/env python3
"""Scale recipe ingredient amounts between serving counts.

No third-party dependencies. Amounts may be plain numbers or number+unit
strings such as ``200g``, ``1.5 cups``, or ``2``.

Examples:
  python3 scale_recipe.py --from 4 --to 6 --ingredient "flour:200g"
  python3 scale_recipe.py --from 2 --to 8 --ingredient "eggs:2" --ingredient "milk:240ml"
"""

from __future__ import annotations

import argparse
import re
import sys
from typing import Iterable


AMOUNT_RE = re.compile(
    r"^\s*(?P<qty>\d+(?:\.\d+)?)\s*(?P<unit>[A-Za-zµμ°/%]+)?\s*$"
)


def parse_ingredient(raw: str) -> tuple[str, str]:
    if ":" not in raw:
        raise ValueError(
            f"Ingredient must be 'name:amount' (got {raw!r}). "
            "Example: flour:200g"
        )
    name, amount = raw.split(":", 1)
    name = name.strip()
    amount = amount.strip()
    if not name or not amount:
        raise ValueError(f"Ingredient must be 'name:amount' (got {raw!r})")
    return name, amount


def scale_amount(amount: str, factor: float) -> str:
    match = AMOUNT_RE.match(amount)
    if not match:
        # Non-numeric amounts (e.g. "to taste", "1 large") stay as notes.
        return f"{amount} (×{factor:g}; adjust by hand)"

    qty = float(match.group("qty"))
    unit = match.group("unit") or ""
    scaled = qty * factor
    if abs(scaled - round(scaled)) < 1e-9:
        qty_str = str(int(round(scaled)))
    else:
        qty_str = f"{scaled:.2f}".rstrip("0").rstrip(".")
    return f"{qty_str}{unit}"


def scale_ingredients(
    ingredients: Iterable[tuple[str, str]], from_servings: float, to_servings: float
) -> list[tuple[str, str]]:
    if from_servings <= 0 or to_servings <= 0:
        raise ValueError("Serving counts must be positive numbers")
    factor = to_servings / from_servings
    return [(name, scale_amount(amount, factor)) for name, amount in ingredients]


def format_output(
    rows: list[tuple[str, str]], from_servings: float, to_servings: float
) -> str:
    factor = to_servings / from_servings
    lines = [
        f"# Scaled ingredients",
        f"From {from_servings:g} → {to_servings:g} servings (×{factor:g})",
        "",
        "## Ingredients",
    ]
    for name, amount in rows:
        lines.append(f"- {name}: {amount}")
    lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scale recipe ingredient amounts between serving counts."
    )
    parser.add_argument(
        "--from",
        dest="from_servings",
        type=float,
        required=True,
        help="Original serving count",
    )
    parser.add_argument(
        "--to",
        dest="to_servings",
        type=float,
        required=True,
        help="Target serving count",
    )
    parser.add_argument(
        "--ingredient",
        action="append",
        default=[],
        metavar="NAME:AMOUNT",
        help="Ingredient as name:amount (repeatable)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.ingredient:
        parser.error("Provide at least one --ingredient NAME:AMOUNT")

    try:
        parsed = [parse_ingredient(item) for item in args.ingredient]
        scaled = scale_ingredients(parsed, args.from_servings, args.to_servings)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(format_output(scaled, args.from_servings, args.to_servings), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
