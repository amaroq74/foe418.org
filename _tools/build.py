#!/usr/bin/env python3
"""Refresh the menu on every page and (re)create the photo album pages.

Only needed after changing albums.json or the shared layout below. Text inside
<main> on the ordinary pages is kept as it is, so edit those pages directly.
Needs Python 3 and Pillow.

To add photos, put the originals in originals/<album slug>/. Existing albums use
the web-size copies already in photos/, so their originals are not needed.
"""
import html
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ORIGINALS = ROOT / "originals"
ALBUMS = Path(__file__).parent / "albums.json"
NAME = "Fraternal Order Of Eagles"
LARGE, THUMB = (1600, 1600), (480, 320)

PAGES = [("", "Home", "Welcome"), ("officers", "Officers", "Officers"),
         ("photo-album", "Photo Albums", "Photo Albums"),
         ("hall-rental", "Hall Rental", "Hall Rental"),
         ("links", "Links", "Links"), ("contact-us", "Contact Us", "Contact Us")]

# For search engines, AI tools and link previews. Keep in step with the pages.
SITE = "https://foe418.org/"
DESCRIPTIONS = {
    "": "Fraternal Order of Eagles Aerie 418 in Redwood City, California. Meetings are held "
        "on the 2nd Tuesday of each month; doors open at 6:30pm.",
    "officers": "Names and photos of the officers of Fraternal Order of Eagles Aerie 418 in "
                "Redwood City, California.",
    "photo-album": "Photo albums from Fraternal Order of Eagles Aerie 418 in Redwood City: 4th of "
                   "July, Halloween and Christmas parties, initiations and work parties.",
    "hall-rental": "Rent the Eagles hall in downtown Redwood City: 165 persons dining or 352 in "
                   "assembly, full kitchen, tables and chairs, and plenty of parking.",
    "links": "Links to Fraternal Order of Eagles and Redwood City community websites.",
    "contact-us": "Contact Fraternal Order of Eagles Aerie 418: 1575 Marshall St., Redwood City, "
                  "California. Phone 650-361-9791. Map and driving directions.",
}
CONTACT = {
    "telephone": "+1-650-361-9791",
    "address": {"@type": "PostalAddress", "streetAddress": "1575 Marshall St.",
                "addressLocality": "Redwood City", "addressRegion": "CA",
                "postalCode": "94064", "addressCountry": "US"},
}
STRUCTURED = {
    "": {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "#aerie",
         "name": "Fraternal Order of Eagles, Aerie 418", "alternateName": "FOE 418",
         "url": SITE, "logo": SITE + "assets/header11.jpg", "email": "president@foe418.org",
         **CONTACT, "parentOrganization": {"@type": "Organization",
                                           "name": "Fraternal Order of Eagles",
                                           "url": "https://www.foe.com/"}},
    "hall-rental": {"@context": "https://schema.org", "@type": "EventVenue",
                    "name": "Eagles Hall, Aerie 418", "url": SITE + "hall-rental/",
                    "image": SITE + "assets/hall1.jpg", "maximumAttendeeCapacity": 352, **CONTACT},
}


def head_tags(path, title, description):
    """Description, preferred address, link preview and structured data."""
    url = SITE + (path + "/" if path else "")
    image = SITE + "assets/" + ("hall1.jpg" if path == "hall-rental" else "header11.jpg")
    esc = html.escape
    tags = [f'<meta name="description" content="{esc(description)}">',
            f'<link rel="canonical" href="{url}">',
            '<meta property="og:type" content="website">',
            f'<meta property="og:site_name" content="{NAME}, Aerie 418">',
            f'<meta property="og:title" content="{esc(title)}">',
            f'<meta property="og:description" content="{esc(description)}">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:image" content="{image}">']
    if path in STRUCTURED:
        data = json.dumps(STRUCTURED[path], indent=1).replace("</", "<\\/")
        tags.append(f'<script type="application/ld+json">\n{data}\n</script>')
    return "\n".join(tags)


def write_crawler_files(albums):
    """robots.txt welcomes every crawler; sitemap.xml lists every page."""
    paths = [slug for slug, _, _ in PAGES] + [f"photo-album/{a['slug']}" for a in albums]
    urls = "\n".join(f"<url><loc>{SITE}{p + '/' if p else ''}</loc></url>" for p in paths)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    (ROOT / "robots.txt").write_text(
        "# All crawlers are welcome, including search engines and AI tools.\n"
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")


def menu(path, root, albums):
    def link(target, label):
        here = ' aria-current="page"' if target == path else ""
        href = f"{root}{target}/index.html" if target else f"{root}index.html"
        return f'<a href="{href}"{here}>{html.escape(label)}</a>'

    rows = []
    for slug, label, _ in PAGES:
        sub = ""
        if slug == "photo-album":
            sub = "\n<ul>\n" + "\n".join(
                f"<li>{link('photo-album/' + a['slug'], a['title'])}</li>" for a in albums) + "\n</ul>"
        rows.append(f"<li>{link(slug, label)}{sub}</li>")
    return "\n".join(rows)


def write_page(path, title, description, body, albums):
    root = "../" * len(path.split("/")) if path else ""
    tab = f"{title} | {NAME}" if path else f"{NAME} | Aerie 418"
    page = f"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(tab)}</title>
{head_tags(path, title if path else tab, description)}
<link rel="icon" href="{root}favicon.ico">
<link rel="stylesheet" href="https://fonts.googleapis.com/css?family=Source+Sans+Pro:400,400italic,700,700italic|Varela+Round&amp;display=swap">
<link rel="stylesheet" href="{root}assets/style.css">
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header>
<a class="banner" href="{root}index.html" aria-label="{NAME}, Redwood City, Aerie 418 - Home"></a>
<nav aria-label="Main">
<div class="wrap">
<button type="button" aria-expanded="false">&#9776; Menu</button>
<ul class="menu">
{menu(path, root, albums)}
</ul>
</div>
</nav>
</header>
<main id="content" class="wrap">
{body.strip()}
</main>
<footer><div class="wrap"><p>Copyright &copy; <a href="{root}index.html">{NAME}</a>, Aerie 418.</p></div></footer>
<script src="{root}assets/site.js"></script>
</body>
</html>
"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")


def web_name(name):
    return re.sub(r"[^a-z0-9]+", "-", Path(name).stem.lower()).strip("-") + ".jpg"


def find_photos(album):
    """Add photos newly placed in originals/ to the album's list, then check that
    every listed photo has either its web-size copies or its original."""
    slug = album["slug"]
    listed = album.setdefault("photos", [])
    folder = ORIGINALS / slug
    if folder.is_dir():
        files = sorted(p.name for p in folder.iterdir() if p.is_file() and p.name[0] != ".")
        bad = [n for n in files if Path(n).suffix.lower() not in (".jpg", ".jpeg", ".png")]
        if bad:
            sys.exit(f"{slug}: only .jpg and .png photos work, please convert: {', '.join(bad)}")
        listed += [n for n in files if n not in listed]
    if not listed:
        sys.exit(f"{slug}: no photos. Put the originals in originals/{slug}/")
    names = [web_name(n) for n in listed]
    if len(set(names)) != len(names):
        twice = sorted({n for n in names if names.count(n) > 1})
        sys.exit(f"{slug}: several photos would get the same name, please rename: {', '.join(twice)}")
    web = ROOT / "photos" / slug
    missing = [p for p, n in zip(listed, names) if not (folder / p).exists()
               and not ((web / n).exists() and (web / "thumbs" / n).exists())]
    if missing:
        sys.exit(f"{slug}: not found in originals/{slug}/: {', '.join(missing)}")


def save_photo(src, large, thumb):
    """Write web-size copies, without camera metadata. Skips up-to-date files."""
    if not src.exists():  # find_photos made sure the copies are there
        return
    if all(p.exists() and p.stat().st_mtime > src.stat().st_mtime for p in (large, thumb)):
        return
    with Image.open(src) as im:
        icc = im.info.get("icc_profile")
        im = ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail(LARGE, Image.LANCZOS)
    im.save(large, quality=82, optimize=True, progressive=True, icc_profile=icc, exif=b"")
    ImageOps.fit(im, THUMB, Image.LANCZOS).save(
        thumb, quality=78, optimize=True, icc_profile=icc, exif=b"")


def album_body(album):
    folder = ROOT / "photos" / album["slug"]
    (folder / "thumbs").mkdir(parents=True, exist_ok=True)
    names = [web_name(p) for p in album["photos"]]
    items = []
    for i, (src, name) in enumerate(zip(album["photos"], names), 1):
        save_photo(ORIGINALS / album["slug"] / src, folder / name, folder / "thumbs" / name)
        url = f"../../photos/{album['slug']}"
        alt = html.escape(f"{album['title']}, photo {i}")
        items.append(f'<a href="{url}/{name}"><img src="{url}/thumbs/{name}" alt="{alt}" '
                     f'width="240" height="160" loading="lazy"></a>')
    return '<div class="photos">\n' + "\n".join(items) + "\n</div>"


def main():
    albums = json.loads(ALBUMS.read_text(encoding="utf-8"))
    for a in albums:
        find_photos(a)
    ALBUMS.write_text(json.dumps(albums, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for slug, _, title in PAGES:
        if slug == "photo-album":
            body = f"<h1>{title}</h1>\n" + '<div class="text">\n<ul>\n' + "\n".join(
                f'<li><a href="{a["slug"]}/index.html">{html.escape(a["title"])}</a></li>'
                for a in albums) + "\n</ul>\n</div>"
        else:
            old = (ROOT / slug / "index.html").read_text(encoding="utf-8")
            body = re.search(r"<main[^>]*>(.*)</main>", old, re.S)[1]
        write_page(slug, title, DESCRIPTIONS[slug], body, albums)
    for a in albums:
        write_page(f"photo-album/{a['slug']}", a["title"],
                   f"{a['title']}: {len(a['photos'])} photos from Fraternal Order of Eagles "
                   "Aerie 418 in Redwood City, California.",
                   f"<h1>{html.escape(a['title'])}</h1>\n{album_body(a)}", albums)
    write_crawler_files(albums)
    print(f"Built {len(PAGES) + len(albums)} pages, {sum(len(a['photos']) for a in albums)} photos")


if __name__ == "__main__":
    main()
