#!/usr/bin/env python3
"""Build a shopping list from recipe ingredients.

Groups items into produce, dairy/eggs, meat/seafood, pantry, frozen, and other.
Optionally scales amounts when --from and --servings differ.

No third-party dependencies.

Examples:
  python3 shopping_list.py --ingredient "onion:1 large" --ingredient "rice:300g"
  python3 shopping_list.py --from 4 --servings 6 --ingredient "flour:200g"
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from typing import Iterable


AMOUNT_RE = re.compile(
    r"^\s*(?P<qty>\d+(?:\.\d+)?)\s*(?P<unit>[A-Za-zµμ°/%]+)?\s*$"
)

# Keyword → aisle. First match wins; keep specific terms before broad ones.
AISLE_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    (
        "produce",
        (
            "onion",
            "garlic",
            "ginger",
            "potato",
            "tomato",
            "lemon",
            "lime",
            "herb",
            "cilantro",
            "parsley",
            "basil",
            "spinach",
            "lettuce",
            "cabbage",
            "carrot",
            "celery",
            "pepper",
            "chili",
            "chilli",
            "cucumber",
            "avocado",
            "apple",
            "banana",
            "berry",
            "mushroom",
            "scallion",
            "shallot",
            "leek",
            "zucchini",
            "broccoli",
            "cauliflower",
            "fruit",
            "vegetable",
            "greens",
        ),
    ),
    (
        "dairy / eggs",
        (
            "milk",
            "cream",
            "butter",
            "cheese",
            "yogurt",
            "yoghurt",
            "egg",
            "sour cream",
            "parmesan",
            "mozzarella",
        ),
    ),
    (
        "meat / seafood",
        (
            "chicken",
            "beef",
            "pork",
            "lamb",
            "turkey",
            "bacon",
            "sausage",
            "fish",
            "salmon",
            "tuna",
            "shrimp",
            "prawn",
            "crab",
            "mussel",
            "clam",
            "meat",
        ),
    ),
    (
        "frozen",
        ("frozen", "ice cream", "peas", "ice"),
    ),
    (
        "pantry",
        (
            "flour",
            "sugar",
            "salt",
            "pepper",
            "oil",
            "vinegar",
            "rice",
            "pasta",
            "noodle",
            "bean",
            "lentil",
            "chickpea",
            "spice",
            "cumin",
            "paprika",
            "turmeric",
            "cinnamon",
            "soy",
            "sauce",
            "stock",
            "broth",
            "tomato paste",
            "can",
            "bread",
            "tortilla",
            "honey",
            "maple",
            "baking",
            "yeast",
            "cornstarch",
            "cornflour",
        ),
    ),
]


def parse_ingredient(raw: str) -> tuple[str, str]:
    if ":" not in raw:
        raise ValueError(
            f"Ingredient must be 'name:amount' (got {raw!r}). "
            "Example: onion:1 large"
        )
    name, amount = raw.split(":", 1)
    name = name.strip()
    amount = amount.strip()
    if not name or not amount:
        raise ValueError(f"Ingredient must be 'name:amount' (got {raw!r})")
    return name, amount


def scale_amount(amount: str, factor: float) -> str:
    if abs(factor - 1.0) < 1e-12:
        return amount
    match = AMOUNT_RE.match(amount)
    if not match:
        return f"{amount} (×{factor:g}; adjust by hand)"
    qty = float(match.group("qty"))
    unit = match.group("unit") or ""
    scaled = qty * factor
    if abs(scaled - round(scaled)) < 1e-9:
        qty_str = str(int(round(scaled)))
    else:
        qty_str = f"{scaled:.2f}".rstrip("0").rstrip(".")
    return f"{qty_str}{unit}"


def classify_aisle(name: str) -> str:
    lowered = name.lower()
    for aisle, keywords in AISLE_KEYWORDS:
        for keyword in keywords:
            if keyword in lowered:
                return aisle
    return "other"


def build_list(
    ingredients: Iterable[tuple[str, str]],
    from_servings: float,
    to_servings: float,
) -> dict[str, list[tuple[str, str]]]:
    if from_servings <= 0 or to_servings <= 0:
        raise ValueError("Serving counts must be positive numbers")
    factor = to_servings / from_servings
    grouped: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for name, amount in ingredients:
        grouped[classify_aisle(name)].append((name, scale_amount(amount, factor)))
    return grouped


AISLE_ORDER = (
    "produce",
    "dairy / eggs",
    "meat / seafood",
    "pantry",
    "frozen",
    "other",
)


def format_output(
    grouped: dict[str, list[tuple[str, str]]],
    from_servings: float,
    to_servings: float,
) -> str:
    lines = ["# Shopping list", f"Servings: {to_servings:g}"]
    if abs(from_servings - to_servings) > 1e-12:
        lines.append(f"(scaled from {from_servings:g})")
    lines.append("")
    for aisle in AISLE_ORDER:
        items = grouped.get(aisle)
        if not items:
            continue
        lines.append(f"## {aisle.title()}")
        for name, amount in items:
            lines.append(f"- [ ] {name} — {amount}")
        lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate a grocery shopping list from recipe ingredients."
    )
    parser.add_argument(
        "--from",
        dest="from_servings",
        type=float,
        default=None,
        help="Original recipe servings (default: same as --servings)",
    )
    parser.add_argument(
        "--servings",
        type=float,
        default=1.0,
        help="Target servings for the shopping list (default: 1)",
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

    from_servings = args.from_servings if args.from_servings is not None else args.servings
    try:
        parsed = [parse_ingredient(item) for item in args.ingredient]
        grouped = build_list(parsed, from_servings, args.servings)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(format_output(grouped, from_servings, args.servings), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
