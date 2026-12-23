# DRH Website

Source of [drhlauncher.com](https://drhlauncher.com), the site of
[Dungeon Rampage Haxe](https://github.com/Tutez64/Dungeon-Rampage-Haxe) and
[DRH Launcher](https://github.com/Tutez64/DRH-Launcher).

Built with [Zola](https://www.getzola.org/) into static HTML:

```bash
zola serve   # local preview
zola build   # output in public/
```

The build reads the launcher's `latest.json`, DRH's `manifest.json` and the
mods index, for the download links, the versions and the catalog of mods, and
the docs from the repositories they are written in (`content/docs/`): it fails
if it cannot read what the catalog or the docs need.

## Deployment

`.github/workflows/deploy.yml` builds the site at each push, and every three
hours for what changed in those repositories. It runs `tools/check.py` on the
result, then deploys it to Cloudflare Workers as static files
(`wrangler.jsonc`), once the repository's `DEPLOY` variable is `true`.

## Budget

- No JavaScript, but for `static/docs.js`, which marks the section being read in
  the docs. They read the same without it.
- No request to another origin while a page loads.
- CSS inlined in the pages (`templates/*.css`), pictures in AVIF or SVG.
- For the home page, less than 50 kB transferred before scrolling on a desktop, 110 kB in all.

## Look

The colors, shapes, fonts and icons are the launcher's (`ui/theme.slint`).
Like the launcher, the site ships none of the game's art: the scene behind the
top of the page is its own drawing.

- `tools/scene.py` draws `static/img/scene.svg`.
- `tools/fonts.py` makes `static/fonts/` from the launcher's fonts.
- `tools/og.html` is the picture shown with a shared link.
- `static/img/launcher-mods*.avif` are captures of the launcher's Mods page,
  taken without the game's `Resources/Art2D`, for its art not to show behind
  the page, and with the latest DRH release installed: on a preview, the mods
  not yet marked for it all carry a yellow label.

## License

[GPL-3.0](LICENSE), but for the fonts in `static/fonts/`, under the SIL Open
Font License, which is next to them.
