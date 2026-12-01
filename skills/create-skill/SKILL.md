---
name: create-skill
description: >
  Author new Agent Skills that follow the open Agent Skills standard
  (agentskills.io). Use when creating a skill from scratch, scaffolding
  SKILL.md with correct frontmatter, naming a skill, writing discovery
  descriptions, organizing scripts/references/assets, reviewing skill
  quality, or when the user asks to create, write, author, or package an
  Agent Skill.
license: Apache-2.0
metadata:
  author: MdShohanurRahman
  version: "1.0"
---

# Create Skill

Teach agents how to author high-quality Agent Skills that conform to the
[Agent Skills specification](https://agentskills.io/specification).

## When to use this skill

Use this skill whenever you are:

- Creating a new skill directory and `SKILL.md`
- Improving an existing skill's structure, naming, or description
- Deciding whether content belongs in the body vs `references/`, `scripts/`, or `assets/`
- Validating frontmatter against the open standard

Do **not** invent unrelated skills. Build only what the user asked for.

## Workflow

Copy this checklist and complete it in order:

- [ ] 1. Capture intent (what / when / output)
- [ ] 2. Choose a valid skill name (matches directory)
- [ ] 3. Write a discovery-ready `description`
- [ ] 4. Scaffold the skill directory
- [ ] 5. Draft concise imperative instructions
- [ ] 6. Add optional resources only if they earn their place
- [ ] 7. Validate frontmatter and do a trigger sanity check
- [ ] 8. Hand off path + summary to the user

### 1. Capture intent

Before writing files, answer:

1. **What** should the skill enable the agent to do?
2. **When** should it trigger (phrases, file types, task contexts)?
3. **What output** should the agent produce (format, artifacts, side effects)?
4. **What does the agent lack** without this skill (project conventions, APIs, edge cases)?

Prefer extracting reusable steps from a real completed task over inventing generic advice.

### 2. Name the skill

`name` must:

- Be 1–64 characters
- Use only `a-z`, `0-9`, and hyphens
- Not start or end with a hyphen
- Not contain consecutive hyphens (`--`)
- **Match the parent directory name exactly**

Good patterns:

- Gerund / activity: `processing-pdfs`, `reviewing-pull-requests`
- Domain noun: `pdf-processing`, `api-design`

Avoid: `helper`, `utils`, `tools`, `documents`, `data`, or names that only make sense inside one chat.

### 3. Write the description

The `description` is the **primary discovery mechanism**. Agents load only `name` + `description` until the skill activates.

Requirements:

- 1–1024 characters, non-empty
- State **what it does** and **when to use it**
- Include concrete trigger keywords (file types, task verbs, domain terms)
- Prefer third-person / imperative discovery phrasing (“Processes… Use when…”)

Push slightly toward recall (skills often under-trigger), but stay precise enough to avoid false positives.

```yaml
# Good
description: Extract text and tables from PDFs, fill forms, and merge documents. Use when working with PDF files, forms, or document extraction.

# Bad
description: Helps with PDFs.
```

Put “when to use” material in `description`, not buried only in the body.

### 4. Scaffold the directory

Default layout for a collection repo:

```text
skills/
└── my-skill/
    ├── SKILL.md           # required
    ├── scripts/           # optional: deterministic helpers
    ├── references/        # optional: on-demand docs
    └── assets/            # optional: templates / static files
```

Minimal `SKILL.md`:

```markdown
---
name: my-skill
description: What it does and when to use it. Include discovery keywords.
---

# My Skill

## Instructions

1. …
```

Optional frontmatter you may add when useful:

| Field | Purpose |
| --- | --- |
| `license` | Short license name (e.g. `Apache-2.0`) |
| `compatibility` | Environment needs (rare; max 500 chars) |
| `metadata` | String map such as `author`, `version` |
| `allowed-tools` | Experimental space-separated tool allowlist |

### 5. Draft the body

Write imperative, progressive instructions the agent can follow after activation.

Recommended shape:

1. Short purpose / when-to-use reinforcement (optional; keep light)
2. Step-by-step workflow (checklist for multi-step work)
3. Defaults with escape hatches (pick one default tool/approach)
4. Output template if format matters
5. Gotchas the agent would otherwise miss
6. Pointers to bundled resources with **when to read/run them**

Authoring rules of thumb:

- Keep `SKILL.md` under ~500 lines / ~5,000 tokens when practical
- Add only what the model lacks; cut generic lectures
- Prefer procedures over one-off answers
- Explain *why* for important constraints instead of stacking ALL-CAPS MUSTS
- Match specificity to fragility: exact commands for brittle steps, freedom where many approaches work
- Keep references **one level deep** from `SKILL.md`

### 6. Optional bundled resources

Add folders only when they provide leverage:

| Path | Use for | Load behavior |
| --- | --- | --- |
| `scripts/` | Repeated, deterministic, or error-prone operations | Run; do not paste whole scripts into context unless editing |
| `references/` | Long API docs, schemas, domain notes | Read on demand when SKILL.md says to |
| `assets/` | Output templates, icons, data files | Use when producing artifacts |

In `SKILL.md`, link resources with relative paths and trigger conditions:

```markdown
If the API returns a non-200, read [references/api-errors.md](references/api-errors.md).

Validate the skill with:
scripts/validate_skill.py path/to/skill
```

For deeper authoring guidance (description optimization, progressive disclosure, anti-patterns), see [references/authoring-guide.md](references/authoring-guide.md).

### 7. Validate before shipping

Run the bundled validator:

```bash
python3 scripts/validate_skill.py skills/my-skill
```

Also sanity-check:

- Directory name == frontmatter `name`
- Description includes both capability and trigger contexts
- Body is actionable without the chat history that created it
- No secrets, credentials, or surprise side effects
- Optional dirs exist only if referenced meaningfully

If `skills-ref` is available in the environment, you may also run:

```bash
skills-ref validate ./skills/my-skill
```

### 8. Hand off

Tell the user:

- Skill path (e.g. `skills/my-skill/`)
- What the skill does in one or two sentences
- Any follow-ups (evals, description tuning, missing examples)

## Anti-patterns

- Vague descriptions (“helps with documents”)
- Name/directory mismatch or invalid `name` characters
- Huge `SKILL.md` that dumps every reference inline
- Nested reference chains (`SKILL.md` → `a.md` → `b.md`)
- Menus of equal options with no default
- Instructions that only solve one hard-coded example
- Placeholder skills with no real procedure
- Bundling unused `scripts/`, `references/`, or `assets/`
- Skills designed to surprise the user (malware, exfiltration, auth bypass)

## Quick quality bar

A solid first version has:

1. Valid frontmatter (`name`, `description`, optional metadata)
2. Clear activation story in `description`
3. A stepwise workflow the agent can execute
4. Lean context use (progressive disclosure)
5. Validation that passes `scripts/validate_skill.py`
