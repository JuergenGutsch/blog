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
- `Program.cs` declares all routes (`MapStatic`, `MapStaticPaged`), the RSS/Atom feeds and the sitemap.
- `Pages/` holds the Razor pages, `Components/` the layouts and shared pieces (`SiteShell` is the full HTML shell with header, footer and scripts).
- `wwwroot/` holds the CSS, JS, images, fonts and favicons, copied to the site root as-is.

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

Git-flow style branches. Work happens on `feature/<topic>` branches, which are merged into `develop`. Releases go through `release/x.y.z` branches into `master`, which is the main branch. Commit messages are short and lowercase, for example "new post about AI planner" or "set tags".

## Deployment

The site was built on an Azure Windows App Service through Kudu, using a Pretzel post-build step (`Shim.sln`). That step was removed in the Bevel migration. The replacement Kudu configuration, or a GitHub Actions workflow, still has to be put in place and tested before a release (see `docs/bevel-migration.md`, section 7).
