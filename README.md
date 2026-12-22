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
- Instagram button at the top and end of every page; a "Send a DM" button on every page.
- "Join the conversation on Instagram" after The Last Bite in every article. It opens the article's own post, set in `tools/instagram.json`; until that is set it opens the profile.
- Label every AI-made picture "AI-generated image" next to it, in English. Never present one as a documentary photo.

## Publishing a new article

1. Copy the latest article folder to `NNN-slug/index.html` and replace the content, so the layout stays the same (byline date like `January 5, 2027`) and its photos in `images/`.
2. Add the article to `SERIES` in `tools/build_series.py` (it fills the series page and the home Latest story), then run `python3 tools/build_series.py` and `python3 tools/apply_design.py`.
3. Add a search title, description and share card for it in `tools/seo.json`, and run `node tools/share_card.js`.
4. Last, run `python3 tools/build_seo.py`. It writes the search and share tags, `sitemap.xml` and `robots.txt`. It stops if an article is missing one of the five sections.
5. When the article's Instagram post is up, add its link to `posts` in `tools/instagram.json` (key: the article folder name) and run `python3 tools/apply_design.py`.

Recipe sheets are pinned with dough-shaped magnets (`images/magnets/`, drawn by `tools/dough_magnets.js`); shapes only, never faces.

When an article changes in substance after publication, set its `modified` date in `tools/seo.json` and run step 4 again.
