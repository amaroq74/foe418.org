# foe418.org

Plain HTML version of the Aerie 418 website, replacing the old WordPress site.

`site/` is the website itself: its folders match the site's addresses, so
`site/officers/index.html` is foe418.org/officers/.

**To publish:** copy `deploy.conf.example` to `deploy.conf` and fill in the
host's ssh details (first time only), then run `./deploy.sh`. It rebuilds the
site and uploads what changed. `./deploy.sh --dry-run` shows what would be
sent. The host needs ssh access and rsync, but no database or PHP.
Never upload `old_site/`: it contains the old WordPress configuration file.

**To change something:** edit the files below, then run `./deploy.sh`. Do not
edit `site/` directly; a rebuild overwrites it.

| What | Where |
|------|-------|
| Page text (officers, hall rental, ...) | `pages/` |
| Colors, layout, banner, portraits | `assets/` |
| Photo albums and photo order | `albums.json` |

**To add an album:** put the photos in
`old_site/foe418.org/wp-content/gallery/<album-name>/` and add an entry to
`albums.json`. The menu and album list update themselves.

Keep a backup of `old_site/`: it holds the full-size original photos and is
not stored in git.
