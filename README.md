# DRH Website

Source of [drhlauncher.com](https://drhlauncher.com), the site of
[Dungeon Rampage Haxe](https://github.com/Tutez64/Dungeon-Rampage-Haxe) and
[DRH Launcher](https://github.com/Tutez64/DRH-Launcher).

Built with [Zola](https://www.getzola.org/) into static HTML:

```bash
python3 tools/mods.py   # the mods, from the DRH Mods Index
zola serve              # local preview
zola build              # output in public/
```

`tools/mods.py` writes `mods.json` and a page for each mod in `content/mods/`,
which are not committed. It gives each mod its kind, from the words of its id.

The build reads the launcher's `latest.json` and DRH's `manifest.json`, for the
download links and the versions, and the docs from the repositories they are
written in (`content/docs/`): it fails if it cannot read what the catalog or the
docs need.

## Deployment

`.github/workflows/deploy.yml` builds the site at each push, and a few times
a day for what changed in those repositories: it asks for a run every three
hours, and GitHub skips some. The mods index also runs it each time it is
published, for a new mod to have its page within minutes. It runs `tools/check.py` on the
result, then deploys it to Cloudflare Workers as static files
(`wrangler.jsonc`), once the repository's `DEPLOY` variable is `true`.

## Budget

- No JavaScript, but for `static/docs.js`, which marks the section being read in
  the docs, and `static/download.js`, which names the visitor's system on the
  home page's button. The pages do the same without them, in one more click for
  the download.
- No request to another origin while a page loads. The home page's video is
  YouTube's player, which loads on the click.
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
