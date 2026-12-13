# Crown Shisha Catering website

The website for [Crown Shisha Catering](https://crownshisha.ca): premium shisha catering for events across Toronto and the GTA.

This repo replaces two older ones: **Faiaz_Shisha** (the main site at crownshisha.ca) and **flavour_for_shisha** (the flavour menu at flavour.crownshisha.ca). The flavour menu is now a page of this site: `/flavours/`.

## Pages

| Page | Path |
| --- | --- |
| Home | `/` |
| Services overview | `/services/` |
| Corporate events, Weddings, Private parties, Custom events | `/services/<name>/` |
| Flavour menu (filter, search, "build your mix") | `/flavours/` |
| Packages, package planner and comparison table | `/packages/` |
| How it works | `/how-it-works/` |
| Reviews | `/reviews/` |
| FAQ | `/faq/` |
| About | `/about/` |
| Service areas | `/service-areas/` |
| Contact and 4-step booking form | `/contact/` |
| Privacy, Terms, 404 | `/privacy/`, `/terms/`, `/404.html` |

## Editing content

Most content lives in plain JSON, so you rarely need to touch HTML:

- `src/site.json`: name, phone, emails, hours, stats, service areas, menu links
- `src/flavours.json`: the flavour menu (add a flavour here and it appears everywhere, including the structured data and `llms.txt`)
- `src/content.json`: services, packages, the comparison table, reviews and every FAQ
- `src/pages/*.html`: page text. Each page starts with a `<!--page {...} -->` block holding its title, description, breadcrumbs and structured data

Placeholders such as `{{phone}}`, `{{packages}}` or `{{faq:How do I book|Which areas}}` are filled in by `build.py`.

## Build and preview

```sh
python3 build.py               # builds into _site/
python3 tools/check.py         # links, structured data, titles, descriptions
cd _site && python3 -m http.server 8000
```

Pushing to `main` builds, checks and deploys to GitHub Pages (`.github/workflows/pages.yml`). While the site is served from `tyfsadik.github.io/crown-shisha/`, the repository variable `SITE_BASE` is set to `/crown-shisha`; that preview is marked `noindex`. When crownshisha.ca points here, delete the variable.

`tools/make_images.py` regenerates the share image and icons (needs Playwright).

## SEO and AI search

- Unique title, description, canonical URL, Open Graph and Twitter tags on every page; `en-CA` and Toronto geo tags
- schema.org JSON-LD on every page: `LocalBusiness`, `WebSite`, `WebPage`, `BreadcrumbList`, plus `Service` per service page, `FAQPage`, `Menu` for flavours, an `OfferCatalog` of packages and a `ReserveAction` for booking
- `sitemap.xml`, `robots.txt` (search engines and AI assistants explicitly allowed), `llms.txt` and `llms-full.txt` (a plain-text copy of the whole site for AI assistants), web app manifest, `humans.txt`, `.well-known/security.txt`
- Fast: no frameworks, no tracking, icons inline, one CSS and one JS file

Reviews aren't marked up as review structured data on purpose: Google ignores self-published reviews for local businesses, and marking them up can lead to a manual penalty.
