# GitHub Pages and spacefarergames.com

The prepared repository name is `spacefarer-games-website` under `spacefarergames`. Publishing requires authenticated GitHub access. The site must be pushed before the workflow can deploy it; preparing these files does not itself publish anything.

## Publish

1. Create the new public repository and push the `main` branch.
2. In **Settings → Pages**, select **GitHub Actions** as the publishing source.
3. Run **Actions → Publish Spacefarer website**, or push another commit to `main`.
4. Check the deployment URL reported by the workflow. The builder supports both the repository preview path and the custom-domain root. Each game and project has its own static entry page, so direct links and refreshes work without a Python server.

## Connect the .com domain

Set **Settings → Pages → Custom domain** to `spacefarergames.com` before changing DNS. GitHub Actions deployments use this setting; a CNAME file alone does not configure the custom domain.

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
