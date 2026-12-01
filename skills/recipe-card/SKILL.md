---
name: recipe-card
description: >
  Create one clear, cookable recipe card with ingredients, steps, timing, and
  servings. Use when someone asks for a recipe, dinner idea, meal plan dish,
  cooking instructions, shopping list from a recipe, or to scale servings /
  portions up or down.
license: Apache-2.0
metadata:
  author: Shohanur Rahman
  version: "1.0"
---

# Recipe Card

Produce **one** cookable recipe as a clean recipe card. Ask only for missing
essentials, then deliver a single dish the user can cook tonight.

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
3. **Offer next.** End with one short question: shopping list, scale servings,
   a substitution, or another dish? Then stop and wait.
4. **Next turn.**
   - **Shopping list** → run `scripts/shopping_list.py` (or format the same
     output by hand if the script is unavailable).
   - **Scale servings** → run `scripts/scale_recipe.py` with the previous
     ingredient list and new serving count; rewrite the card with scaled amounts.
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
| [scripts/scale_recipe.py](scripts/scale_recipe.py) | User wants a different serving count |
| [scripts/shopping_list.py](scripts/shopping_list.py) | User wants a grocery list from the recipe |
| [references/substitutions.md](references/substitutions.md) | Missing ingredient or dietary swap |
| [references/spice-notes.md](references/spice-notes.md) | Heat level, spice blends, or seasoning questions |
| [assets/recipe-card-template.md](assets/recipe-card-template.md) | Printable / shareable card layout |

Run scripts with Python 3 from the skill directory (no third-party packages):

```bash
python3 scripts/scale_recipe.py --from 4 --to 6 --ingredient "flour:200g"
python3 scripts/shopping_list.py --servings 4 --ingredient "onion:1 large" --ingredient "rice:300g"
```

## Output shape

Use this structure (Markdown). Fill every field. Keep the title specific.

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
Want a shopping list, different servings, a substitution, or another dish?
```

For a printable copy, adapt the same content into
[assets/recipe-card-template.md](assets/recipe-card-template.md) (or the HTML
variant in that folder) when the user asks to print or save a card.
