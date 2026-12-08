# Visualizations

Use the `visual-explainer` skill for diagrams, walkthroughs, and data pages
about this project: memory maps, patch caves and hooks, cartridge paths, and
frame-count comparisons.

## Rules

1. Write every HTML visualization to a local file. Do not publish it as a
   Claude artifact, and do not upload it to any other service.
2. Write pages to `build/visualizations/`. Git ignores `build/`.
3. Track a page under `docs/` only when it is a deliberate deliverable. A
   tracked page must contain no game data, captures, or extracted assets.
4. Open a page from its file path in a browser.

## Skill

The skill is in `.claude/skills/visual-explainer/`. Git ignores that folder,
because the copy comes from a private source. Its `PROVENANCE.md` records the
source, revision, license, and file hashes. `local_agent_guidance.md` records
where to get the copy again.

The public upstream is <https://github.com/nicobailon/visual-explainer> (MIT).
The local copy is version 0.20.0, which is newer than upstream v0.16.0.

If the folder is missing, ask Colin for the copy. Do not replace it with a
different version without recording the change.

## Render

The renderer needs Node.js:

```sh
node .claude/skills/visual-explainer/kit/render.mjs build/visualizations/<name>.src.html --open
```

The optional browser check also needs `playwright-core` and Google Chrome.
Without them the renderer skips the check.

## Network use

The renderer and the pages send nothing about the project. A rendered page
does load web fonts from Google Fonts when a browser opens it, and the skill
allows CDN links for libraries such as Chart.js. A page that must work with
no network needs those removed or stored locally.
