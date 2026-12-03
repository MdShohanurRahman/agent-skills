# agent-skills

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-0A7B6F.svg)](https://agentskills.io)

Reusable [Agent Skills](https://agentskills.io) for compatible AI coding agents — open-standard packages of instructions, scripts, and references that agents load on demand.

This repository follows the [Agent Skills specification](https://agentskills.io/specification). Skills here are meant to travel: author once, use across Cursor and other clients that implement the standard.

## Contents

- [Why this repo](#why-this-repo)
- [Skill structure](#skill-structure)
- [Catalog](#catalog)
- [Install and use](#install-and-use)
- [Contribute a skill](#contribute-a-skill)
- [License](#license)

## Why this repo

AI coding agents are capable, but they still need durable, project- and domain-specific procedure. An Agent Skill packages that procedure as a version-controlled folder:

- **Discovery** — agents see each skill’s `name` and `description` up front
- **Activation** — when a task matches, they load the full `SKILL.md`
- **Execution** — they follow the instructions, optionally running bundled scripts or reading references

The result is specialized behavior without stuffing every workflow into a single system prompt.

## Skill structure

Each skill lives under `skills/<skill-name>/` and includes at least a `SKILL.md` file (YAML frontmatter + Markdown instructions). The directory name must match the frontmatter `name`.

```text
skills/
└── example-skill/
    ├── SKILL.md          # required: metadata + instructions
    ├── scripts/          # optional: executable helpers
    ├── references/       # optional: docs loaded on demand
    └── assets/           # optional: templates and static files
```

| Piece | Role |
| --- | --- |
| `SKILL.md` frontmatter | `name`, `description` (required); optional `license`, `metadata`, and related fields |
| `SKILL.md` body | Step-by-step instructions the agent follows after activation |
| `scripts/` | Deterministic or repetitive operations the agent can run |
| `references/` | Longer material loaded only when needed |
| `assets/` | Templates and other files used when producing output |

Progressive disclosure keeps context lean: metadata for discovery, the body when relevant, resources only as required. See the [specification](https://agentskills.io/specification) for field constraints and layout rules.

## Catalog

<table>
  <thead>
    <tr>
      <th style="min-width: 10rem; white-space: nowrap;">Skill</th>
      <th>Summary</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="min-width: 10rem; white-space: nowrap;"><a href="skills/create-skill/"><code>create-skill</code></a></td>
      <td>Author standards-compliant Agent Skills: naming, discovery descriptions, <code>SKILL.md</code> structure, progressive disclosure, optional resource layout, and validation.</td>
    </tr>
    <tr>
      <td style="min-width: 10rem; white-space: nowrap;"><a href="skills/baby-storyteller/"><code>baby-storyteller</code></a></td>
      <td>Tell one short, gentle story a parent can read aloud to a baby or toddler at bedtime or story time: simple words, soft senses, and an offer of another story or a new theme.</td>
    </tr>
    <tr>
      <td style="min-width: 10rem; white-space: nowrap;"><a href="skills/recipe-card/"><code>recipe-card</code></a></td>
      <td>Create one clear, cookable recipe card with ingredients, steps, timing, and servings; render an HTML webpage preview and downloadable PDF; scale portions or build a shopping list with bundled scripts when asked.</td>
    </tr>
  </tbody>
</table>

More skills will be listed here as the collection grows.

## Install and use

Skills are ordinary folders. Install by placing a skill directory where your agent discovers skills, or by pointing a compatible installer at this repository.

### Cursor

Cursor discovers skills from project and user directories (also reading Claude/Codex paths for compatibility):

| Scope | Paths |
| --- | --- |
| Project | `.agents/skills/`, `.cursor/skills/` |
| User (all local projects) | `~/.agents/skills/`, `~/.cursor/skills/` |

**Copy a skill into a project:**

```bash
mkdir -p .agents/skills
cp -R /path/to/agent-skills/skills/create-skill .agents/skills/
```

**Or clone and link:**

```bash
git clone https://github.com/MdShohanurRahman/agent-skills.git
mkdir -p .agents/skills
ln -s "$(pwd)/agent-skills/skills/create-skill" .agents/skills/create-skill
```

After install, restart Cursor if needed, then open **Customize → Skills** to confirm discovery. In Agent chat, type `/` and search for the skill name to invoke it explicitly; the agent may also select it automatically when the task matches the description.

Docs: [Cursor Agent Skills](https://cursor.com/docs/skills).

### Other compatible agents

Any client that implements the open standard can use these skills. Typical options:

- Copy or symlink `skills/<name>/` into that client’s skills directory
- Use a skills installer that understands GitHub skill collections (for example `npx skills add MdShohanurRahman/agent-skills --skill create-skill`), then select your agent targets as the tool directs

See the [client showcase](https://agentskills.io/clients) for products that support Agent Skills and their install conventions.

## Contribute a skill

New skills should follow the open standard and this repo’s `skills/<name>/` layout.

1. Read [`skills/create-skill`](skills/create-skill/) — use it as the authoring guide (and let a compatible agent load that skill while drafting).
2. Scaffold `skills/<skill-name>/SKILL.md` with a valid `name` and a description that states **what** the skill does and **when** to use it.
3. Keep the body actionable and lean; put long reference material in `references/` and point to it with “read when…” cues.
4. Validate before opening a PR:

```bash
python3 skills/create-skill/scripts/validate_skill.py skills/<skill-name>
```

5. Update the [Catalog](#catalog) in this README when you add a skill.

Prefer one coherent workflow per skill. Do not bundle unrelated procedures in a single directory.

## License

Apache License 2.0. See [LICENSE](LICENSE).
