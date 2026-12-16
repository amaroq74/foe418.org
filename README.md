# foe418.org

Plain HTML website for Aerie 418. This folder is laid out exactly like the
website: `officers/index.html` here is foe418.org/officers/ there.

**Preview:** double-click `index.html`.

**Change a page:** edit its `index.html`, between `<main>` and `</main>`.
Colors and layout are in `assets/style.css`.

**Publish:** copy `deploy.conf.example` to `deploy.conf` and fill in the host's
ssh details (first time only), then run `./deploy.sh`. Use
`./deploy.sh --dry-run` to see what would be sent. The host needs ssh and rsync.

## Not part of the website (never uploaded)

| What | Purpose |
|------|---------|
| `deploy.sh`, `deploy.conf` | Upload script and its settings |
| `_tools/` | Script and list that create the photo album pages and the menu |
| `old_site/` | Old WordPress snapshot with the full-size original photos. Not in git: keep a backup |

**Add a photo album:** put the photos in
`old_site/foe418.org/wp-content/gallery/<album-name>/`, add the album to
`_tools/albums.json`, and run `python3 _tools/build.py`. It makes the web-size
photos and updates the menu on every page; text on the other pages is kept.
