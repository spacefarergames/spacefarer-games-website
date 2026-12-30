# GitHub Pages and spacefarergames.com

The prepared repository name is `spacefarer-games-website` under `spacefarergames`. Publishing requires authenticated GitHub access. The site must be pushed before the workflow can deploy it; preparing these files does not itself publish anything.

## Publish

1. Create the new public repository and push the `main` branch.
2. In **Settings → Pages**, select **Deploy from a branch**, using `gh-pages` and `/` as the publishing source.
3. Run **Actions → Publish Spacefarer website**, or push another commit to `main`.
4. Check the deployment URL reported by the workflow. The builder supports both the repository preview path and the custom-domain root. Each game and project has its own static entry page, so direct links and refreshes work without a Python server.

## Connect the .com domain

Set **Settings → Pages → Custom domain** to `spacefarergames.com` before changing DNS. The static publishing branch includes the CNAME file; the custom-domain setting and HTTPS enforcement must remain enabled.

At the domain provider, point the apex `@` A records to:

| Type | Host | Value |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | spacefarergames.github.io |

Keep unrelated mail and verification records. When GitHub finishes its domain and certificate checks, enable **Enforce HTTPS**. DNS and certificate changes can take time to propagate.

GitHub's current documentation: [custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages), [custom domains and DNS](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

## Local build

```powershell
python build_site.py --output _site
```

For the repository preview URL:

```powershell
python build_site.py --output _site --base-path /spacefarer-games-website
```

The builder excludes local-path asset manifests and raw source-discovery caches from the published website. Runtime data, images, fonts and all page modules remain local to the site. GitHub activity refreshes from the public API, with a dated local fallback when GitHub is unavailable.


## Steam news and patches

`/game-updates/` lists official Steam announcements for all 19 games, with a game selector and a patch filter. Individual game pages include their three most recent announcements. `python sync_steam_news.py` refreshes the local snapshot from Valve's official Steam News API; failed requests preserve previous game data. No binaries or media are fetched.

The Pages workflow runs on GitHub-hosted runners on every main-branch push and hourly at minute 17, refreshing Steam news before building and publishing. GitHub may delay scheduled runs. Browsers check the published snapshot every five minutes while a news page is open and provide a manual refresh button. The displayed timestamp distinguishes saved news from a successful new fetch. Steam does not permit direct browser requests from this domain, so the site uses this automatically refreshed snapshot rather than a third-party proxy.

The current Pages source is the prepared `gh-pages` branch. The refresh workflow builds and pushes this branch, then explicitly requests a Pages build. Hosted Actions currently report an account billing lock; until that lock is resolved, hosted scheduled refreshes cannot run. The existing published site and HTTPS remain available.
