# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The "ASP.NET Hacker" blog (https://asp.net-hacker.rocks) by Jürgen Gutsch. It is a static site generated with **Bevel** (https://khalidabuhakmeh.github.io/bevel/): Razor components in, plain HTML out. The project is `AspNetHacker.Blog/` (net10.0, Bevel pinned in the csproj). It replaced Pretzel; the migration plan and findings are in `docs/bevel-migration.md`.

Almost all day-to-day work is writing Markdown posts.

## Commands

Run from `AspNetHacker.Blog/`:

- `dotnet run` renders the site live in Development, including drafts. `dotnet watch --no-hot-reload` rebuilds on changes. Keep the flag, otherwise edits under `Data/` are ignored.
- `dotnet run -c Release --no-launch-profile -- --bevel-build dist` exports the static site to `dist/` (git-ignored). Release excludes drafts. `--no-launch-profile` stops launchSettings from forcing Development.
- `dotnet publish -c Release -p:BevelExportOnPublish=true` exports to `<publish dir>/wwwroot`.
- To preview an export, serve `dist/` with any static server, for example `python -m http.server 8080` inside it.

There are no tests or linters. A successful export is the check: Bevel fails the build on missing required fields, duplicate slugs and broken `Links.To(...)` links.

## Structure

- `Data/Posts/*.md` holds the posts, one per file, named by slug. The slug is the file name, and `BlogPost` (`Data/Posts/BlogPost.cs`) defines the front matter fields.
- `Data/Pages/*.md` holds the static pages (about, privacy, sponsors), served at `/{slug}.html` through the `SitePage` record.
- `Program.cs` declares all routes (`MapStatic`), the RSS/Atom feeds and the sitemap. The home page shows the 5 latest posts, a list of 10 older titles and a link to the archive. There is no paging, like the old site.
- `Pages/` holds the Razor pages, `Components/` the layouts and shared pieces (`SiteShell` is the full HTML shell with header, footer and scripts).
- Google Analytics is configured by `analyticsId` in `Data/Site/site.yaml` (a `G-…` or the old `UA-…` ID; empty means no tracking code). It runs in consent mode, so analytics storage is granted only after a visitor accepts in the cookie bar.
- `wwwroot/` holds the CSS, JS, images, fonts and favicons, copied to the site root as-is.
- Font Awesome Free lives in `wwwroot/css/fontawesome-<version>/` (CSS and woff2 webfonts only). The version is in the folder name on purpose, so browsers never mix a cached old font file with a new stylesheet. To upgrade, add the new folder, update the link in `Components/SiteShell.razor` and remove the old folder.

### Fonts and CSS match the old site

`wwwroot/css/*.css` are byte-identical to the live site. The live IIS had no MIME types for `.woff`/`.woff2`, so browsers fell back to the `.ttf` files. `wwwroot/web.config` now adds them, so the same Open Sans loads as `woff2`.

### URLs are a compatibility contract

Posts are served at `/{yyyy}/{MM}/{dd}/{slug}.html`, which are the old Pretzel URLs that external links depend on. Do not change the route. `BlogPost` has computed `Year`, `Month` and `Day` properties for it, because routing rejects a repeated `{Date}` token. Static pages keep `/about.html`, `/archive.html` and so on. Tags live at `/tags/{slug}` (the old `/tag/...` URLs were dropped on purpose).

## Writing posts

```yaml
---
date: 2026-07-28
title: "..."
teaser: "..."
author: "Jürgen Gutsch"
comments: true
image: /img/cardlogo-dark.png
tags:
- .NET
- AI
---
```

- `date` is required and is part of the URL. The file name is the slug and must be unique.
- Write `title` and `teaser` as quoted single-line strings. Bevel's YAML reader is strict, and multi-line values break the build.
- `draft: true` hides a post from Release exports. It is visible in `dotnet run`.
- `_drafts/` in the repo root is local only (git-ignored). It holds the new-post template (`2030-07-23-draft.md`) and work in progress. Bevel does not read it. To publish, copy the file to `AspNetHacker.Blog/Data/Posts/<slug>.md`, set `date`, and remove `draft: true`.
- Link to other posts with the plain URL, for example `[text](/2025/07/23/web-api-headers.html)`. There is no `post_url` tag any more.
- Images go in `wwwroot/img/` and are referenced as `/img/<name>`.
- Bevel exports into `dist/`, so avoid committing generated HTML.

## Git workflow

`main` is the main branch (renamed from `master`). Work happens on `feature/<topic>` branches that are merged into `main` through pull requests. The git-flow CLI is no longer used: there is no `develop` and there are no release branches. Pushing to `main` deploys the site (see Deployment). Commit messages are short and lowercase, for example "new post about AI planner" or "set tags".

## Deployment

`.github/workflows/deploy.yml` builds the site on every push to `main` (and on manual dispatch) and deploys `AspNetHacker.Blog/dist` to the Azure Windows App Service `aspnethacker` with a publish profile stored in the repo secret `AZURE_WEBAPP_PUBLISH_PROFILE`. A failed build never reaches the deploy step. There is no PR build; run the export command above locally before merging. `wwwroot/web.config` holds the IIS settings (404 page, MIME types). `global.json` pins the SDK. The Azure Deployment Center GitHub sync must stay disabled, otherwise Kudu builds the repo as well. `*.PublishSettings` files are git-ignored; never commit them.
