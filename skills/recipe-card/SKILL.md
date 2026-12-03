---
name: recipe-card
description: >
  Create one clear, cookable recipe card with ingredients, steps, timing, and
  servings. Generates an HTML webpage preview and optional downloadable PDF.
  Use when someone asks for a recipe, dinner idea, meal plan dish, cooking
  instructions, shopping list from a recipe, printable card, or to scale
  servings / portions up or down.
license: Apache-2.0
metadata:
  author: Shohanur Rahman
  version: "1.1"
---

# Recipe Card

Produce **one** cookable recipe as a clean recipe card, then offer an HTML
preview and downloadable PDF. Ask only for missing essentials, then deliver a
single dish the user can cook tonight.

Author credit on cards and metadata: **Shohanur Rahman**.

## Interactive loop

Follow this loop every turn. Deliver **one** recipe, then wait.

1. **Gather essentials.** If cuisine (or dish style), available time, or servings
   are missing, ask for them in **one** short question. Offer brief defaults if
   helpful (e.g. 30 minutes, 4 servings, pantry-friendly). Do not invent a full
   recipe until cuisine/time/servings are known, or the user says "you pick" /
   "surprise me" — then choose sensible defaults and state them in one line.
2. **One recipe.** Write exactly one recipe card using the output shape below.
   Match the cuisine, fit within the time budget (prep + cook ≤ stated time
   unless they asked for a project cook), and scale ingredients to the servings.
3. **Preview + PDF.** After composing the card, generate an HTML preview (and a
   PDF when practical) with `scripts/render_recipe_card.py`. Tell the user where
   the files are and how to open/download them. See
   [references/preview-and-pdf.md](references/preview-and-pdf.md).
4. **Offer next.** End with one short question: shopping list, scale servings,
   a substitution, PDF/HTML again, or another dish? Then stop and wait.
5. **Next turn.**
   - **Shopping list** → run `scripts/shopping_list.py` (or format the same
     output by hand if the script is unavailable).
   - **Scale servings** → run `scripts/scale_recipe.py` with the previous
     ingredient list and new serving count; rewrite the card with scaled amounts,
     then re-render HTML/PDF.
   - **Substitution / spice help** → read the matching reference file only when
     needed (see below). Do not preload references.
   - **Another dish** → gather any new constraints, then produce a different recipe.

## How to write the recipe

- Prefer home-cook techniques and common ingredients unless the user asks for
  restaurant or specialty cooking.
- Give precise amounts (prefer weight or volume; avoid "some" / "a bit").
- Number steps; keep each step one action the cook can do without flipping back.
- Call out total time, active time, and any make-ahead notes briefly.
- Flag allergens that are obvious from the ingredient list (nuts, dairy, gluten,
  shellfish, eggs, soy) in one short line — no medical claims.
- If the request is unsafe (raw flour "cookies" for toddlers, undercooked poultry
  as a feature, etc.), correct gently and give a safe method.

## Bundled resources

| Path | When to use |
| --- | --- |
| [scripts/render_recipe_card.py](scripts/render_recipe_card.py) | After composing a recipe: fill HTML template + optional PDF |
| [scripts/scale_recipe.py](scripts/scale_recipe.py) | User wants a different serving count |
| [scripts/shopping_list.py](scripts/shopping_list.py) | User wants a grocery list from the recipe |
| [references/preview-and-pdf.md](references/preview-and-pdf.md) | How to run preview/PDF and open/download files |
| [references/substitutions.md](references/substitutions.md) | Missing ingredient or dietary swap |
| [references/spice-notes.md](references/spice-notes.md) | Heat level, spice blends, or seasoning questions |
| [assets/recipe-card-template.html](assets/recipe-card-template.html) | Polished printable webpage template |
| [assets/recipe-card-template.md](assets/recipe-card-template.md) | Markdown card layout (chat / plain text) |
| [assets/sample-recipe.json](assets/sample-recipe.json) | Example JSON for the render script |

## HTML preview and PDF

Run from the skill directory. HTML needs **Python 3 only**. PDF prefers
**Chrome/Chromium** headless; optional fallback: `pip install weasyprint`.

```bash
python3 scripts/render_recipe_card.py \
  --json assets/sample-recipe.json \
  --html /tmp/recipe-preview.html \
  --pdf /tmp/recipe-card.pdf \
  --open-hint
```

Typical agent flow after writing the Markdown card:

1. Write a JSON object (title, cuisine, servings, times, difficulty, allergens,
   ingredients[], steps[], notes, `author: "Shohanur Rahman"`) to a temp file
   or pipe it via `--stdin`.
2. Run `render_recipe_card.py` with `--html` (required) and `--pdf` (when a PDF
   engine is available).
3. Share the HTML path for browser preview and the PDF path for download. If PDF
   export fails, still deliver the HTML and note that Print → Save as PDF works
   from the browser thanks to print CSS.

Other helpers (stdlib only):

```bash
python3 scripts/scale_recipe.py --from 4 --to 6 --ingredient "flour:200g"
python3 scripts/shopping_list.py --servings 4 --ingredient "onion:1 large" --ingredient "rice:300g"
```

## Output shape

Use this structure (Markdown) in chat. Fill every field. Keep the title specific.

```markdown
# <Dish Name>

**Cuisine:** … · **Servings:** N · **Total time:** X min (active Y min)
**Difficulty:** easy | medium | project
**Allergens:** … (or "none obvious")

## Ingredients
- …

## Steps
1. …
2. …

## Notes
- Optional: make-ahead, storage, or one serving tip

---
Want a shopping list, different servings, a substitution, the HTML/PDF card, or another dish?
```

Always follow the Markdown card with the rendered HTML preview (and PDF when
available). Do not skip the render step unless the environment cannot run
Python; in that case, fall back to
[assets/recipe-card-template.md](assets/recipe-card-template.md) and say so.
