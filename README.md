# The Washington Collective

Static site for washingtoncollectiverealestate.com. Deploys as-is on Vercel (no build step on the server).

## Editing content
1. Edit `_src/data.json` (agents, regions, sales, contact).
2. Run `python3 _src/build.py` from the repo root.
3. Commit the regenerated HTML.

## Notes
- Placeholders are off for launch. Set `"show_placeholders": true` to preview layout with sample agents and sales.
- The Sales page and the homepage sales section only appear once `sales` has real entries. The Agents figure appears once there are 3+ agents.
- Add Val's headshot at `assets/img/agents/val-burmester.jpg` (initials show until then).
- Fill in Val's email and bio, and real sales.
- Hero photo is `assets/img/hero.jpg` (Mount Rainier, Unsplash licence). Swap the file and `site.hero_caption` to change it.

## Files
- `index.html`, `team.html`, `areas.html`, `areas/*.html`, `properties.html`, `agents/*.html`: generated, don't hand-edit
- Area pages come from `groups` in data.json: photo, caption, credit, intro, `focus` (CSS background-position) and optional `align: right` / `title_lines` when the headline would cover the subject of the photo. Area photos are Unsplash (Zhifei Zhou, Ryan Stone, Theo Bickel, Dave Hoefler), credited on each page.
- `styles.css`, `main.js`: hand-edited
- `_src/wa-map.js`: Washington outline + county lines (us-atlas, ISC licence, Census boundaries)
- Fonts are self-hosted: Newsreader and Hanken Grotesk (SIL OFL)
