# foe418.org

Plain HTML website for Aerie 418. This folder is laid out exactly like the
website: `officers/index.html` here is foe418.org/officers/ there.

**Preview:** double-click `index.html`.

**Change a page:** edit its `index.html`, between `<main>` and `</main>`.
Colors and layout are in `assets/style.css`. If you change the address, phone,
meeting time or hall details, also update the search engine text near the top of
`_tools/build.py` and run `python3 _tools/build.py`.

**Publish:** copy `deploy.conf.example` to `deploy.conf` and fill in the host's
ssh details (first time only), then run `./deploy.sh`. Use
`./deploy.sh --dry-run` to see what would be sent. The host needs ssh and rsync.

## Not part of the website (never uploaded)

| What | Purpose |
|------|---------|
| `deploy.sh`, `deploy.conf` | Upload script and its settings |
| `_tools/` | Script and list that create the photo album pages and the menu |
| `originals/` | Full-size photos for albums you are adding. Not in git: keep your own backup |

**Add a photo album** (needs Python 3 with Pillow):

1. Put the full-size .jpg or .png photos in `originals/<album-name>/`, for
   example `originals/4th-of-july-2027/`. They appear in file-name order.
2. Add the album to `_tools/albums.json`. The top of the list is shown first:

       {"slug": "4th-of-july-2027", "title": "4th Of July 2027"},

3. Run `python3 _tools/build.py`. It makes the web-size photos, the album page
   and the menu entries, and fills in the photo list in `albums.json`.
4. Preview, then run `./deploy.sh`.

To add photos to an existing album, put just the new ones in
`originals/<album-name>/` and run the same script. Once built, the originals
are no longer needed here.
