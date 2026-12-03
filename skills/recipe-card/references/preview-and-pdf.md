# HTML preview and PDF export

After composing a recipe, render a browser preview and (optionally) a downloadable PDF with `scripts/render_recipe_card.py`.

## Dependencies

| Output | Requirement |
| --- | --- |
| HTML preview | Python 3 standard library only |
| PDF via Chrome | Google Chrome or Chromium on `PATH`, or set `CHROME_BIN` |
| PDF via WeasyPrint | `pip install weasyprint` (optional fallback) |

The script prefers Chrome/Chromium headless (`--pdf-engine auto`). Override with `--pdf-engine chrome` or `--pdf-engine weasyprint`.

## Recipe JSON shape

```json
{
  "title": "Dish Name",
  "cuisine": "…",
  "servings": 4,
  "total_time": "30 min",
  "active_time": "20 min",
  "difficulty": "easy",
  "allergens": "dairy",
  "ingredients": ["200 g flour", "1 large egg"],
  "steps": ["Mix dry ingredients.", "Cook until done."],
  "notes": "Optional tip",
  "author": "Shohanur Rahman"
}
```

Ingredient objects like `{"name": "flour", "amount": "200g"}` are also accepted. Default author is **Shohanur Rahman**.

A complete example lives at [assets/sample-recipe.json](../assets/sample-recipe.json).

## Commands

From the skill directory (`skills/recipe-card/`):

```bash
# Preview + PDF from the sample
python3 scripts/render_recipe_card.py \
  --json assets/sample-recipe.json \
  --html /tmp/recipe-preview.html \
  --pdf /tmp/recipe-card.pdf \
  --open-hint

# From stdin
python3 scripts/render_recipe_card.py --stdin --html /tmp/preview.html --pdf /tmp/card.pdf <<'EOF'
{"title":"Quick Pasta","cuisine":"Italian","servings":2,"total_time":"20 min","difficulty":"easy","allergens":"gluten, dairy","ingredients":["200 g pasta","2 tbsp butter"],"steps":["Boil pasta.","Toss with butter."],"author":"Shohanur Rahman"}
EOF

# CLI-only (no JSON file)
python3 scripts/render_recipe_card.py \
  --title "Toast with Eggs" --cuisine "Breakfast" --servings 1 \
  --total-time "10 min" --difficulty easy --allergens "eggs, gluten" \
  --ingredient "2 slices bread" --ingredient "2 eggs" \
  --step "Toast the bread." --step "Fry the eggs; serve on toast." \
  --html /tmp/toast.html --pdf /tmp/toast.pdf
```

## How to preview / download

1. **Open the HTML** in a browser (`file:///…/recipe-preview.html`), or serve the folder:
   ```bash
   python3 -m http.server 8765 --directory /tmp
   # visit http://127.0.0.1:8765/recipe-preview.html
   ```
2. **Download the PDF** from the `--pdf` path (attach it, or print from the browser: File → Print → Save as PDF if the engine is unavailable).
3. The HTML template uses print CSS (A4, light ink) so browser “Print → Save as PDF” remains a reliable fallback.
