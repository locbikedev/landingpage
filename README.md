# LocBike

Landing page for LocBikePocos, a cycle-tourism agency and bike rental in Poços de Caldas – MG. Plain HTML + CSS + JS with no build step, hosted on GitHub Pages.

## Structure

```
index.html            # single page, one <section> per block
404.html              # GitHub Pages not-found page (the one file with a <base>, see Deploy)
assets/css/styles.css # tokens, reset, layout, components, sections
assets/js/main.js     # WhatsApp links, mobile nav, footer year
assets/js/motion.js   # scroll-driven cyclists, reveals, link/click effects (decorative)
assets/img/           # images, favicon, og-image.jpg (1200×630 link preview)
assets/img/passeios/  # web-ready tour photos/clips (generated from assets/passeios/)
assets/img/hero/      # hero background video + poster
assets/img/deco/      # decorative background SVGs: topo map, placeholder scene, clouds, step chainring
assets/passeios/      # owner's raw photos/videos + info.txt per itinerary (source material, not served)
robots.txt            # crawler rules + sitemap address (only read once the site is at a domain root)
sitemap.xml           # the one page, for Google Search Console
tools/check.py        # consistency checks: translations, links, card vs dialog, site address (see Checks)
tools/set-domain.py   # moves every absolute URL, 404.html's <base> and CNAME to a new address (see Deploy)
.nojekyll             # serve files as-is (skip Jekyll processing)
```

Pages in `index.html` (each `<section>` is one full-screen page):

| Page | id | Contents |
|---|---|---|
| Hero | `#inicio` | Headline, CTAs, trust strip |
| Bike Tour | `#bike-tour` | The full tour (up to 4h), what's included |
| Roteiros Bike | `#roteiros` | Text blocks: `#urbanos-pocos` (links to Urbanos), `#noturno-pocos` (opens the Passeio Noturno dialog), `#mtb-pocos` (links to MTB pela região) |
| Urbanos | `#urbanos-cidade` | E-Bike cards: `#recanto-japones-fonte-dos-amores`, `#cristo-cristaleria`, `#veu-das-noivas`, `#passeio-noturno` |
| MTB pela região | `#mtb-regiao` | E-Bike cards: `#fazenda-cafe-azeite`, `#pico-do-gaviao`, `#vinicola`, `#santa-clara`, `#serra-da-mantiqueira` |
| Grandes roteiros | `#grandes-roteiros` | Cards: `#caminho-da-fe` (with date list), `#serra-da-canastra`, `#rota-do-vulcao` |
| Locação avulsa | `#locacao` | Price tiles: `#bikes-urbanas`, `#e-bikes-urbanas`, `#locacao-mtb`, `#locacao-e-mtb`, `#locacao-speed`, `#bike-infantil`, `#acessorios`, plus a "Como funciona" tile |
| Passeios 4x4 | `#passeios-4x4` | Cards (one photo each so far): `#fazenda-cafe-azeite-4x4`, `#pico-do-gaviao-4x4`, `#vinicola-4x4` (Vinícola Primeira Estrada), `#expedicoes-4x4` (Expedições with Oficina Arlindo: poster, next departure, WhatsApp and Instagram direct buttons) |
| Quem somos | `#quem-somos` | Story, mission/vision/values |
| Vale-presente | `#vale-presente` | |
| FAQ, Contato | `#faq`, `#contato` | |

The header menu is Roteiros Bike, Locação avulsa, Passeios 4x4, Quem somos, Vale-presente, plus the Reservar button (goes to Contato). Pages follow that order. The menus have dropdowns (desktop, ≥1100px) linking straight to each card. The Roteiros Bike dropdown lists only Urbanos Poços, Noturno Poços, MTB Poços and the Grandes roteiros; the individual urban and MTB pela região tours are reached from their pages and the footer. Text in `[brackets]` is placeholder content still to be written.

### Tours (cards + "Ver detalhes" dialogs)

Each card in Urbanos, MTB pela região, Grandes roteiros, Locação avulsa and Passeios 4x4 has a "Ver detalhes" button (`data-dialog-open`) that opens the `<dialog>` right after it: a photo strip (plus a short clip where there is one), the full description, facts, incluso/não incluso, prices and a WhatsApp button with a prefilled message. The text was copied by hand from `assets/passeios/<folder>/info.txt` into `index.html`. Editing an info.txt does not change the site, so update the matching card and dialog in `index.html` too. Prices and stats appear on both the card and its dialog; `tools/check.py` flags them when they disagree. The info.txt files describe the E-Bike versions. The 4x4 cards have their own text from the owner (not from an info.txt) and one photo each so far. Their prices are for the whole group (up to 4 people). Clicking anywhere on a card with a dialog opens it.

- **Opening and closing**: the dialog fades in with a slight zoom and fades out on close (`openDialog`/`closeDialog` in `main.js`; no animation with reduced motion).
- **Focus and scrolling**: the text column takes focus on open, so the arrow keys, Space and PageUp/PageDown scroll the description. While a dialog is open the page behind it stays put. The listeners that hold it are only attached while a dialog is open, so they never slow down normal scrolling.
- **Booking button**: the WhatsApp button sits in `.tour-dialog__cta` at the end of the text, and stays pinned to the bottom of the column over a fade while the text scrolls.

The raw photos/videos in `assets/passeios/` are far too big to serve (2–13 MB photos, up to 85 MB clips). The page uses resized, metadata-free copies in `assets/img/passeios/<slug>/`:

- `NN-800.webp` / `NN-1600.webp`, used through `srcset`. `01` is the card cover.
- `video.mp4`: a 10 s clip at 640px (H.264, made with macOS `avconvert -p Preset640x480 --duration 10`). `video-poster.webp` is its first frame.

To add photos to a tour, export new `NN-800.webp`/`NN-1600.webp` files (EXIF rotation applied, metadata stripped), then add an `<li><img …></li>` to that tour's `tour-gallery__track`.

## Look

Organic shapes and bike motifs. Background pictures live in `assets/img/deco/`. Shapes used as CSS masks (hills, wheels, chainring, chain, stat icons) are inlined in `styles.css` as `data:` URIs, because browsers refuse to load mask images from files when the page is opened straight from disk.

- **Page edges**: each page ends in rolling hills with a dashed tyre track, coloured like the page below. The colour is picked with `:has()` in the "Organic pages" block of `styles.css`. The hills sit inside the page's bottom padding, so page heights and snap points don't change.
- **Backgrounds**: cream pages carry a faint topographic map, and white pages have a giant spoked wheel peeking in from the side.
- **Shapes**: cards have leaf-shaped corners and photos with a hill-shaped bottom edge. Split images are breathing blobs with a yellow shadow, and buttons and FAQ items are pills.
- **Bike details**: a chainring on primary buttons, numbered steps on chainrings joined by a chain, a wheel before each kicker, and icons on the tour stats (`data-icon="distance|elevation|time|level"`). There's a chain line in the footer and a checkered finish flag on the last road stop.
- **Placeholders**: `.placeholder-media` shows an illustrated landscape until a photo replaces it.

## Motion

`assets/js/motion.js` plus the "Motion" block at the end of `styles.css`:

- **Full-screen pages**: on desktop, every `main > section` fills the screen below the header, and scrolling snaps page by page (`scroll-snap-type` on `html`). On phones and touch screens (`max-width: 767px` or `pointer: coarse`), scrolling is free with no snapping, and pages are as tall as their content; only the hero stays full screen.
- **Road strip** under the header: there's a stop for each page, and the cyclist rides from stop to stop as pages change. It turns around when you scroll up, and pops a wheelie while a nav link scrolls the page.
- **Hero video**: the hero background is a silent 22 s loop cut from the LocBike Instagram reel (`assets/img/hero/hero.mp4`, poster `hero-poster.webp`, 720×1280), under a light navy veil.
  - `initHeroVideo()` starts it. If it isn't playing within 5 s (slow connection, blocked autoplay, error), it's dropped and the animated landscape below runs instead.
  - With reduced motion or the browser's data saver on, the video isn't loaded and the landscape shows as a still.
  - Phones (≤767px): it fills the hero. Wider screens: it plays at its own 9:16 shape in the middle, never stretched, between yellow side borders, with a few faint still wheels around it (the same wheel as the white pages, `--wheel` in `styles.css`). The copy is centred over it.
- **Hero landscape** (fallback for the video): `initHero()` draws it on a canvas (`data-hero-land`) from seeded noise, so it never repeats and is different on every visit:
  - Two mountain ranges and hills with araucárias, pines and farmhouses sit behind the road. Fences and yellow trail signs naming the tours line the road.
  - The cyclist rides the road's hills. He tilts with the slope, slows down and spins faster uphill, and coasts with the pedals still on the way down, kicking up dust.
  - Now and then birds fly over, and other cyclists show up: one or two overtake him, he overtakes a slower one, or one rides alongside for a while and then sprints ahead or drops back. Riding alongside only happens on wide screens, where there's room beside him clear of the arrow.
  - On phones he rides on the left, so the centred arrow has the road ahead to itself.
  - Scrolling makes everything ride faster.
  - The road only climbs as high as the space under the hero copy allows.
  - Clouds are still a looping CSS layer: speed is `data-layer`, tile width is `data-tile` (must match the CSS `--tile`).
  - Without JS, the static mountains in `.hero__fallback` show instead.
- **Scroll hint**: a bouncing arrow centred in the hero (`.hero__scroll`) links to the first page, `#bike-tour`.
- **Click effects**: button ripple, heading "swoosh" when you land on a section, active nav link while scrolling.
- **Bike bits**: the big wheels and kicker wheels roll as you scroll (CSS scroll-driven animations; they stay still in browsers without them). Cards lean when hovered, the chainring on buttons turns on hover, split images slowly change shape, and clouds drift across the hero.
- Everything is disabled for visitors with *reduce motion* turned on.

Keep all paths relative (`assets/...`, not `/assets/...`). GitHub Pages serves project sites from `/<repo-name>/`, so absolute paths break. The exceptions are the absolute link-preview URLs (see Link previews) and `404.html`. GitHub Pages serves `404.html` at whatever path was missing, so its `<base href="/landingpage/">` points its relative links back at the site root.

## Configuration

- **WhatsApp:** `WHATSAPP_NUMBER` (currently (35) 9 9779-0123) and the default `WHATSAPP_MESSAGE` are at the top of `assets/js/main.js`. They apply to every element with `data-whatsapp`. Every booking button sets its own prefilled message with `data-whatsapp="..."`, naming the tour or rental it books, so a new card's button needs one too. The `href` in the HTML is a plain `wa.me` fallback for when JS is off.
- **Contacts:** WhatsApp and Instagram (`@locbikepocos`) only. There's no email on purpose.
- **Languages:** Portuguese is written in the HTML; English (`assets/js/i18n-en.js`) and Spanish (`assets/js/i18n-es.js`) are things18n dictionaries keyed by that Portuguese text (elements marked `data-t`, attributes listed in `data-t-attr`). Visitors get their browser's language, or pick PT / EN / ES in the header; `?lang=es` forces one. New or changed text needs an entry in both files, or it shows in Portuguese. `?i18n=debug` outlines anything missing on the page, and `tools/check.py` lists it.
- **Business data for Google:** the `application/ld+json` block in the `<head>` of `index.html` (a `TravelAgency`: name, phone, address, opening hours, Instagram, plus a `WebSite` with the site name). It repeats the Contato page and `OPENING_HOURS` in `main.js`, so change it along with them. Check it with Google's [Rich Results Test](https://search.google.com/test/rich-results).
- **Map:** the Contato page embeds Google Maps (no API key) for Av. Francisco Sales, 969.
- **Link previews:** `og:image` is `assets/img/og-image.jpg` (1200×630, under 300 KB for WhatsApp; made from `caminho-da-fe/04-1600.webp` plus `logo-light.webp`). Crawlers don't resolve relative URLs, so `og:url`, `og:image` and the canonical link in `index.html` are absolute, on the site's current address. Change the address with `tools/set-domain.py`, never by hand. WhatsApp caches previews, so a changed image can take a while to show on links already shared.

## Checks

```sh
python3 tools/check.py
```

No dependencies. It fails (exit code 1) when:

- a `data-t` text or `data-t-attr` value has no English or Spanish entry;
- an id is used twice, or a `#link` or `data-dialog-open` points at a missing id;
- a card disagrees with its own dialog on the title, the price (the lowest dialog price when the card says "a partir de"), the distance, the elevation, the duration or the level;
- the site's own address differs anywhere: canonical, `og:url`, `og:image`, the business data, `robots.txt`, `sitemap.xml`, the `<base>` in `404.html` or `CNAME` (the business data must also be valid JSON).

It also warns about dictionary entries nothing uses any more and `[placeholder]` text still on the page. Run it after editing text or prices.

## Local preview

```sh
python3 -m http.server 8000
# open http://localhost:8000
```

## Deploy (GitHub Pages)

1. Push to `main`.
2. In the repo, open **Settings → Pages**.
3. Under **Source**, choose **Deploy from a branch**, then pick `main` and `/ (root)`.

### Moving to locbikepocos.com.br

Today `locbikepocos.com.br` is only a redirect (on its Locaweb hosting) to the old Loja Integrada store, which is what Google indexes. Don't swap that redirect for one to the github.io address: Google would index the github.io address and the domain would gain nothing. Serve the domain from GitHub Pages directly, all on the same day:

1. **Before touching DNS:** export or screenshot every DNS record in Locaweb (the domain's DNS is hosted there, not at Registro.br). Email runs through the `MX` record on its own server; leave it and the `TXT` (SPF) record as they are.
2. **Verify the domain first** for the `locbikedev` organization (GitHub → organization Settings → Pages → Add a domain, then add the `TXT` record it gives). Visitors don't notice it, and it stops anyone else claiming the domain for their own Pages site while DNS points at GitHub.
3. **DNS in Locaweb:** replace the root `A` record with GitHub Pages' four `A` records (`185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`), optionally the four `AAAA` records (`2606:50c0:8000::153` to `2606:50c0:8003::153`), and point `www` with a `CNAME` at `locbikedev.github.io`. Remove the old redirect in the hosting panel.
4. **In the repo:** `python3 tools/set-domain.py https://locbikepocos.com.br/`, then `python3 tools/check.py`, commit and push. This writes `CNAME`, and from then on GitHub redirects the github.io address to the domain. Don't push it before step 3, or the site goes dark.
5. **Settings → Pages:** confirm the custom domain shows `locbikepocos.com.br`, wait for the certificate, then tick **Enforce HTTPS**.
6. **Google:** add the domain in [Search Console](https://search.google.com/search-console) as a *Domain* property (another `TXT` record), submit `https://locbikepocos.com.br/sitemap.xml`, and request indexing of the home page. Change the website link in the Google Business Profile, on Instagram and anywhere else that points at the store.

Going back is the same script with `https://locbikedev.github.io/landingpage/`.
