# Skill authoring guide

Detailed guidance for writing Agent Skills. Read this when drafting or revising a skill beyond the core checklist in `SKILL.md`.

## Progressive disclosure

Skills load in three stages:

1. **Metadata** (~100 tokens): `name` + `description` for every installed skill
2. **Instructions**: full `SKILL.md` body after activation (keep lean)
3. **Resources**: `scripts/`, `references/`, `assets/` only when needed

Design for that funnel. Discovery lives in `description`. Core procedure lives in the body. Deep detail lives in referenced files with explicit “read when…” cues.

## Description quality

Effective descriptions:

- Lead with capabilities, then triggers
- Name concrete artifacts and verbs (`.xlsx`, merge PDFs, open a PR)
- Mention near-synonyms users might say instead of the skill’s formal name
- Stay under 1024 characters
- Avoid angle brackets (`<`, `>`)

Optimization loop (manual):

1. Write 8–10 should-trigger prompts and 8–10 near-miss should-not-trigger prompts
2. Check whether an agent with only metadata would select this skill
3. Broaden under-triggering descriptions; tighten over-broad ones
4. Prefer general categories over stuffing failed-query keywords (avoids overfitting)

See also: [Optimizing skill descriptions](https://agentskills.io/skill-creation/optimizing-descriptions).

## Body patterns that work

### Checklist workflows

Use for multi-step processes with dependencies or validation gates. Instruct the agent to copy the checklist and mark progress.

### Defaults, not menus

Pick one default library/command. Mention alternatives only as escape hatches.

### Output templates

When format matters, give a concrete markdown/code template rather than prose-only formatting rules.

### Gotchas

List environment-specific facts that defy reasonable assumptions. Keep high-value gotchas in `SKILL.md` so they are always loaded after activation.

### Validation loops

Pattern: do work → run validator/script/checklist → fix → repeat until pass → proceed.

### Bundled scripts

If agents reinvent the same helper across runs, write it once under `scripts/` and point to it.

## Frontmatter reference

| Field | Required | Constraints |
| --- | --- | --- |
| `name` | yes | 1–64 chars; `[a-z0-9-]`; no leading/trailing/consecutive hyphens; equals directory name |
| `description` | yes | 1–1024 chars; what + when; discovery keywords |
| `license` | no | Short name or bundled license file reference |
| `compatibility` | no | Max 500 chars; only if environment requirements matter |
| `metadata` | no | Map of string → string |
| `allowed-tools` | no | Experimental space-separated allowlist |

## Collection layout

Recommended for a multi-skill repository:

```text
skills/
  create-skill/
    SKILL.md
  another-skill/
    SKILL.md
README.md          # index of skills + link to agentskills.io
LICENSE
```

Keep one skill per directory. Do not mix unrelated procedures in a single skill.

## Further reading

- [Specification](https://agentskills.io/specification)
- [Best practices](https://agentskills.io/skill-creation/best-practices)
- [Using scripts](https://agentskills.io/skill-creation/using-scripts)
- [Evaluating skills](https://agentskills.io/skill-creation/evaluating-skills)
