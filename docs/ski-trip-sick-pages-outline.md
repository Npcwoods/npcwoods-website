# Ski-trip sick place pages (kitchen, 2026-12-06)

Built and pre-flighted (kitchen only, not live):
- /ski-trip-sick/park-city-ut/  (Utah)
- /ski-trip-sick/breckenridge-co/  (Colorado)
- /ski-trip-sick/aspen-co/  (Colorado)

Generator: `scripts/build-ski-trip-sick-pages.py` (chassis = live /uti-treatment/ layout).
Photo credits: `scripts/data/ski-trip-sick-photo-credits.json`.
Launch needs: Chris's "push it live" for each URL, the `$path_map` routes in
`php/npcwoods-static-pages.php` (already on this branch), WP stubs, upload of each page's
images next to its index.html (deploy.py only sends index.html), the share cards in
`assets/img/share/`, a sitemap entry, then pre-flight on the clean URL and an FB debugger re-scrape.

## Outline: next towns (same template, one page each)

| URL | H1 (= the search) | State / license | Landmarks to allude to (photos: Wikimedia Commons, credited) | Local angle |
|---|---|---|---|---|
| /ski-trip-sick/vail-co/ | Sick in Vail? Help is a text message away. | Colorado (Board of Nursing, DORA) | Bridge Street and the covered bridge over Gore Creek; the Vail Village clock tower; I-70 over Vail Pass | "urgent care Vail sinus": dry air at 8,150 ft; snowed-in Vail Pass days; sick in a village hotel with no car |
| /ski-trip-sick/aspen-co/ | Sick in Aspen? Help is a text message away. | Colorado (Board of Nursing, DORA) | **Built in the kitchen 2026-12-06 (not live).** Downtown / Galena Street with the mountain, the brick pedestrian mall on East Cooper, Highway 82 past Mount Sopris, Independence Pass closed in winter, and the valley bus. | ~8,000 ft; long winter drive in on 82. Steamboat remains a later page: Lincoln Ave, the hot springs, F.M. Light & Sons sign (allude only) |
| /ski-trip-sick/sun-valley-id/ | Sick in Sun Valley? Help is a text message away. | Idaho (Board of Nursing, verify via Nursys) | Ketchum Main Street, Bald Mountain from town, Hemingway Memorial, Wood River trail | "telehealth Sun Valley": remote valley, small-town clinic hours, older travelers and families |
| /ski-trip-sick/big-sky-mt/ | Sick in Big Sky? Help is a text message away. | Montana (Board of Nursing) | Lone Peak from the meadow, Gallatin Canyon (US-191), Ousel Falls trail in winter | Far from a big hospital (Bozeman ~1 hr through the canyon), so red flags matter; cross-link /bozeman-text-visit/ |

Rules for every page: headline is the search (no resort names in titles/H1), no resort logos, real photos of Chris only,
credited place photos with 2–3 sentences each, ghosted landmark, direct-answer box, FAQ + FAQPage schema,
911/ER box with altitude and injury warning signs, "$59 flat, and you only pay if I can treat you",
"14 states, including Florida by telehealth registration", no license numbers beyond what /credentials/ publishes,
no banned words, no drug names, no tracking, no noindex.

Optional hub: /ski-trip-sick/ (list of towns) once 3+ town pages are live.
