# {{DISH_NAME}}

| | |
| --- | --- |
| **Cuisine** | {{CUISINE}} |
| **Servings** | {{SERVINGS}} |
| **Total time** | {{TOTAL_TIME}} (active {{ACTIVE_TIME}}) |
| **Difficulty** | {{DIFFICULTY}} |
| **Allergens** | {{ALLERGENS}} |
| **Author** | Shohanur Rahman |

---

## Ingredients

{{#each INGREDIENTS}}
- {{this}}
{{/each}}

<!-- Replace the block above with a plain bullet list, for example:
- 400 g chicken thighs
- 1 large onion, sliced
- 2 tbsp olive oil
-->

## Steps

1. {{STEP_1}}
2. {{STEP_2}}
3. {{STEP_3}}

<!-- Add or remove numbered steps as needed. One action per step. -->

## Notes

- {{NOTE}}

---

*Card by Shohanur Rahman · Prefer the HTML/PDF output from `scripts/render_recipe_card.py` for a printable webpage.*
