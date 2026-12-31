# Spacefarer website

A pink and purple redesign using the official 2027 Spacefarer identity, original local artwork, current SteamDB box-art references and the studio's public GitHub projects.

Run `python server.py`, then open **http://localhost:5173**. There is no build step or JavaScript dependency installation. All displayed artwork and fonts are served locally.

Game pages include full poster artwork, large screenshot viewers with thumbnail navigation, published minimum/recommended requirements and clear purchase buttons. Remaster pages include project art, source documentation, compatibility notes, latest release downloads and change history. Multi-part releases link to all required archive parts rather than an incomplete download. The studio introduces the game characters and Jake Jackson, using the supplied portrait with a Spacefarer tint and embroidered shirt logo. Site typography is enlarged throughout for readability.

The website includes 19 games with full portrait Steam box art, game descriptions, screenshot galleries and store links. The Retro Remasters catalog includes 21 GitHub projects and two earlier classic projects, each with a local detail page. The retro brand mark is limited to 55–100 pixels rather than filling a content panel. Studio, FAQ, contact, launcher, privacy and license content use recovered source text. Site navigation no longer links to the Internet Archive.

The development journal shows releases and commits from the official `spacefarergames` GitHub account. It checks public activity on load and supports manual refresh, project filtering and release/development filtering. A 15-minute browser cache reduces API requests. If GitHub is offline or rate limited, the dated local snapshot remains visible and the status explains that live refresh is unavailable. New activity links directly to its original release or commit. Project documentation and release notes are available on each project page.

Purchases and software downloads lead to the official storefronts or GitHub releases. This website does not recreate payment processing, user accounts, game activation or original voting services.

## Sources and maintenance

- `public/steamdb-sources.json`: current box-art and hero image references verified from public SteamDB metadata pages. `public/steamdb-art.json` records their downloaded Steam CDN assets and provenance. `python sync_steamdb_art.py` downloads these references again; update the source manifest when SteamDB lists new artwork hashes.
- `public/github.json`: public repository descriptions, project notes, releases, commits and locally saved promotional images. Run `python sync_github.py` to refresh repositories, documented images, releases and commits. It requires Beautiful Soup (`python -m pip install beautifulsoup4`). GitHub API limits apply; existing data is retained on refresh failures.
- `public/project-extra-media.json`: project imagery copied from the supplied local archive. `public/assets/official/` contains the supplied official logos and selected current game graphics.
- `public/store.json`: official Steam descriptions and screenshots. `python recover_store.py` refreshes the 19 games.
- `public/data.json`, `public/extra-pages.json` and `archive/`: recovered August 2026 website text and source HTML. The recovery scripts retain original source URLs for provenance; they are not navigation destinations.

Some historic files no longer exist at their original URLs. Galleries show available source images and the supplied local originals. No game binaries, music, trailers or installers were downloaded. Artwork, text and trademarks belong to their respective owners.

## Verification

`python check_site.py` checks responsive navigation, the 19-game collection, filtering, search, image loading, FAQs and lightboxes. It requires Playwright and Chromium. `check_updates.py` checks the project catalog, GitHub filters, live refresh, offline fallback and internal page destinations. Local previews are saved as `desktop.png` and `mobile.png`.

## Publishing

`python build_site.py` produces the static `_site/` build, with separate entry pages for direct links and a sitemap. The GitHub Actions workflow in `.github/workflows/pages.yml` builds and deploys the site to GitHub Pages. Both a repository preview URL and `spacefarergames.com` are supported. See [DEPLOYMENT.md](DEPLOYMENT.md) for domain configuration.


## Steam news and patches

`/game-updates/` lists official Steam announcements for all 19 games, with a game selector and a patch filter. Individual game pages include their three most recent announcements. `python sync_steam_news.py` refreshes the local snapshot from Valve's official Steam News API; failed requests preserve previous game data. No binaries or media are fetched.

The Pages workflow runs on GitHub-hosted runners on every main-branch push and hourly at minute 17, refreshing Steam news before building and publishing. GitHub may delay scheduled runs. Browsers check the published snapshot every five minutes while a news page is open and provide a manual refresh button. The displayed timestamp distinguishes saved news from a successful new fetch. Steam does not permit direct browser requests from this domain, so the site uses this automatically refreshed snapshot rather than a third-party proxy.


## Coming-soon games

The collection includes 19 Steam titles and two additional coming-soon projects: Todd’s Tales and Merlinborn. Todd’s page reuses the supplied finished promotional web package, including its existing local trailer, screenshots and clearly labelled illustrated map. Merlinborn uses the project’s official logo and emblem. Release dates, platforms, store links and hardware requirements remain unannounced rather than being inferred from development files. Both projects are searchable in the games collection and have a Coming soon filter. Their announcement appears directly below the official studio statement on News.
