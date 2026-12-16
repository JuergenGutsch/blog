# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The "ASP.NET Hacker" blog (https://asp.net-hacker.rocks) by Jürgen Gutsch. It is a static site generated with **Pretzel** (a Jekyll-like .NET generator, using the DotLiquid engine). Almost all work here is writing or editing Markdown posts. The root-level `*.dll`, `Pretzel.exe`, `Shim.*` (a dummy csproj so MSBuild doesn't fail) and `_cert/` are tooling binaries and certs, not application code. Don't modify them.

## Commands

Run from the repo root (Windows):

- `taste.bat` runs `pretzel taste -d _source`. It builds and serves the site locally for preview.
- `bake.bat` runs `pretzel bake -d _source`. It generates the static site into `_source/_site/` (git-ignored).

The batch files call `pretzel` from PATH. `Pretzel.exe` is also in the repo root and can be used directly. There are no tests or linters.

## Structure

All site content lives in `_source/`:

- `_config.yml` sets the Liquid engine and `baseurl`. It also holds a legacy tag list.
- `_posts/` holds posts named `YYYY-MM-DD-slug.md`. There are about 190.
- `_drafts/` holds drafts and is git-ignored.
- `_layouts/` holds the Liquid layouts. `post.html` wraps `layoutpage`, and `layout.html` is the base.
- `_plugins/MarkdownDeepEngine.csx` is the Markdown engine, MarkdownDeep with ExtraMode.
- `tag/` holds the tag pages. `img/` holds post images. `index.html`, `archive.html`, `atom.xml`, `rss.xml` and `sitemap.xml` are generated from the posts.

## Writing posts

Front matter follows this shape (see the latest posts in `_source/_posts/`):

```yaml
---
layout: post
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

- Link to other posts with Liquid: `{% post_url <file-name>.md %}`.
- Images go in `_source/img/` and are referenced as `/img/<name>`.
- The post's GitHub edit link in `post.html` is derived from the URL, so keep file names and slugs consistent.

## Git workflow

Git-flow style branches. Work happens on `feature/<topic>` branches, which are merged into `develop`. Releases go through `release/x.y.z` branches into `master`, which is the main branch. Commit messages are short and lowercase, for example "new post about AI planner" or "set tags".
