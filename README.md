# TWO TABLES: Korea & the World

Static magazine site (deployed with Vercel).

- `index.html`: home
- `NNN-slug/index.html`: one folder per article
- `google82e4a142d24fb7b3.html`: proves site ownership to Google Search Console; never remove it
- `images/brand/`: logo and round-icon artwork (the site was called KOREA MEETS THE WORLD until December 23, 2026; the `KMTW-` file prefix and the web address stay)
- `images/`: article images, named `KMTW-NNN_slot-country.jpg` (slots: cover 4:5, step 4:3, dish 4:3)

After adding or editing a page, run `python3 tools/apply_design.py`. It applies the shared design and puts the Home buttons (every page except home) and the Instagram buttons (every page) in place.

The series STREET & TAVERN was called SAME, BUT DIFFERENT until it changed; `vercel.json` sends the old series address to the new one. "SAME, BUT DIFFERENT" stays as the heading of section 2 in every article.

## Two languages (decided December 31, 2026)

English is the default. The Korean edition mirrors the same addresses under `ko/` (`ko/index.html`, `ko/NNN-slug/index.html`, `ko/series/...`) with `<html lang="ko">`. Podcast and Instagram stay English.

`tools/apply_design.py` puts the EN | 한국어 button on a page only when the same page exists in the other language, and `tools/build_seo.py` then links the two for search engines.

To open the Korean edition of an article: put the page in `ko/NNN-slug/index.html` (section names as in `SECTIONS` in `tools/build_seo.py`, byline date like `2027년 1월 8일`), add its Korean wording to `KO_ARTICLES` in `tools/build_series.py` and to `tools/seo.json`, then run the three scripts below as usual. A story listed in `KO_ARTICLES` before its Korean page exists links to the English page and says so. The podcast card on `ko/index.html` is edited by hand.

Podcasts keep their English audio in both editions. Korean pages use `media/KMTW-NNN_podcast.ko.mp4` (Korean text on screen), `.ko.vtt` and `-poster.ko.jpg`.

## Page format (set by the Editor-in-Chief, keep for every article)

- Two photos close together with an even gap, each labelled with dish and country.
- Soft fabric creases on the paper; no straight fold lines or box edges.
- One "Read the story" button on the home story, above the photos.
- Home button at the top and end of every article and series page.
- Instagram button at the top and end of every page; a "Send a DM" button on every page.
- "Join the conversation on Instagram" after The Last Bite in every article. It opens the article's own post, set in `tools/instagram.json`; until that is set it opens the profile.
- Recipes: short, on white translucent greaseproof-paper sheets, each pinned by a cute magnet shaped like that recipe's food (see "Recipe sheets").
- Label every AI-made picture "AI-generated image" next to it, in English. Never present one as a documentary photo.

## Publishing a new article

1. Copy the latest article folder to `NNN-slug/index.html` and replace the content, so the layout stays the same (byline date like `January 5, 2027`) and its photos in `images/`.
2. Add the article to `SERIES` in `tools/build_series.py` (it fills the series page and the home Latest story), then run `python3 tools/build_series.py` and `python3 tools/apply_design.py`.
3. Add a search title, description and share card for it in `tools/seo.json`, and run `node tools/share_card.js`.
4. Last, run `python3 tools/build_seo.py`. It writes the search and share tags, `sitemap.xml` and `robots.txt`. It stops if an article is missing one of the five sections, or if a recipe sheet has no magnet or another food's magnet.
5. When the article's Instagram post is up, add its link to `posts` in `tools/instagram.json` (key: the article folder name) and run `python3 tools/apply_design.py`.

## Recipe sheets (standard for every article since December 22, 2026)

1. Copy `tools/templates/recipes.html` into FROM THE KITCHEN, one sheet per recipe. The paper look comes from `.rc` in `tools/newsprint.css`: white and slightly see-through, never cream or a solid white box.
2. Keep each recipe short: ingredients in 2-3 grouped lines, about 4 steps, one key line, all quantities kept.
3. Make a magnet for each food: add an entry to `MAGNETS` in `tools/dough_magnets.js` named `dough-<food>`, with `<food>` as it is written in the article's folder name, and run `node tools/dough_magnets.js`. Very cute, plump and glossy, recognisable as the food; no face, and nothing that reads as eyes, a tooth or a grub. Look at it at phone size before showing it.

When an article changes in substance after publication, set its `modified` date in `tools/seo.json` and run step 4 again.
