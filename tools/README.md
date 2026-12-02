# Site tools

- `posts.json` / `meta.json`: LinkedIn posts (exact text) and their LinkedIn activity IDs.
- `build.py <site_dir>`: rebuilds `posts/*.html`, `writing.html` and the Home page's latest-posts sections.
- `seo.py <site_dir> [base_url]`: adds link-preview tags, preview images (`images/og/`), `sitemap.xml` and `robots.txt`. Run after `build.py`, and again with the new base URL if the domain changes.

## Daily post workflow

1. Add the post text to `posts.json` (next number as key; first line = title) and `{"id": "", "date": "YYYY-MM-DD"}` to `meta.json`.
2. Write a carousel spec (see the top of `carousel.py`) and run `python3 tools/carousel.py spec.json` → `tools/slides/<slug>.pdf` (the file to upload to LinkedIn).
3. `python3 tools/build.py .` → `python3 tools/slides.py .` → `python3 tools/build.py .` → `python3 tools/seo.py .`
4. After it is live on LinkedIn, put the activity ID in `meta.json` and rebuild (build.py, seo.py).

## Sending LinkedIn readers to the website

- Every post has a short link: `custoslaw.github.io/p/<post number>` (built by `build.py` into `p/`). It redirects to the post with `utm_source=linkedin`, so GoatCounter shows these visits as coming from LinkedIn.
- Carousels: put `"key": "<post number>"` in the carousel spec; the last slide then shows the short link in a lime box, and every slide after the cover shows the site address in its footer.
- Post text: end the body (before the hashtags) with a line pointing to the website, e.g. "Full article, sources and the case timeline on my website: link in the first comment."
- After publishing on LinkedIn, add the first comment: "Full article with sources: https://custoslaw.github.io/p/<post number>".

## Cover images

`tools/covers.py` draws a 16:9 cover for every post at `images/covers/<slug>.webp`, coloured and illustrated by the post's topic (eye for surveillance, padlock for data protection, scales for AI and the courts, two faces for deepfakes, phone for platforms, © for copyright, the star for everything else). `build.py` runs it automatically and only redraws a cover when the post's title, topic or kicker changes (`images/covers/stamps.json`). The covers appear at the top of each post, on the home page cards, in the writing and topic lists, and in related-post cards. Link-preview images (`images/og/`) are separate and still come from `seo.py`.

## Website-only analysis queue

`tools/analysis_queue.json` lists analysis pieces that are published on Custos only, never on LinkedIn. A weekday scheduled task publishes one per run: the first item with `"status": "pending"` whose `not_before` date has passed and whose `needs` condition (a reported hearing or vote), if any, has happened. It writes the article into `posts.json` under the next free key, adds `meta.json` (`"id": ""`, today's date), `TOPIC` and `KICKER` entries in `build.py`, rebuilds (`build.py`, then `seo.py`), pushes, and marks the item `"published"` with its key and date. Section headings in the article use a line starting with `## `.
