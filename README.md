# KOREA MEETS THE WORLD

Static magazine site (deployed with Vercel).

- `index.html`: home
- `NNN-slug/index.html`: one folder per article
- `google82e4a142d24fb7b3.html`: proves site ownership to Google Search Console; never remove it
- `images/`: article images, named `KMTW-NNN_slot-country.jpg` (slots: cover 4:5, step 4:3, dish 4:3)

After adding or editing a page, run `python3 tools/apply_design.py`. It applies the shared design and puts the Home buttons (every page except home) and the Instagram buttons (every page) in place.

## Page format (set by the Editor-in-Chief, keep for every article)

- Two photos close together with an even gap, each labelled with dish and country.
- Soft fabric creases on the paper; no straight fold lines or box edges.
- One "Read the story" button on the home story, above the photos.
- Home button at the top and end of every article and series page.
- Instagram button at the top and end of every page.

## Publishing a new article

1. Copy the latest article folder to `NNN-slug/index.html` and replace the content, so the layout stays the same (byline date like `January 5, 2027`) and its photos in `images/`.
2. Add the article to `SERIES` in `tools/build_series.py` (it fills the series page and the home Latest story), then run `python3 tools/build_series.py` and `python3 tools/apply_design.py`.
3. Add a search title, description and share card for it in `tools/seo.json`, and run `node tools/share_card.js`.
4. Last, run `python3 tools/build_seo.py`. It writes the search and share tags, `sitemap.xml` and `robots.txt`.

When an article changes in substance after publication, set its `modified` date in `tools/seo.json` and run step 4 again.
