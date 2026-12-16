# Migration plan: Pretzel to Bevel

Status: **proposal for review**. This PR contains only this document. No site code changes yet.

## 1. Why

- Pretzel is no longer maintained and the version in this repo is old (vendored DLLs in the repo root).
- Bevel (https://khalidabuhakmeh.github.io/bevel/, v0.13.1 at the time of writing) is a .NET static site generator: Razor components in, plain HTML out.
- Razor layouts and typed content records give more flexibility than Liquid. That includes better tag handling and further record types beyond posts later (talks, projects, and so on).
- Risk: Bevel is pre-1.0 ("APIs may change between minor versions"). Mitigation: pin the exact package version, and fall back to a fork if maintenance stops.

## 2. Decisions already made

| Topic | Decision |
|---|---|
| Templates | Port the Liquid layouts to Razor components |
| Posts | Keep the Markdown files. Change only front matter and links to other posts and images |
| Comments | Keep utterances (GitHub issues, repo `juergengutsch/blog`) |
| Deployment | Keep GitHub to Azure Web App, built by Kudu, if feasible (see risk R1) |
| Tags | Improve over Pretzel using Bevel groups |
| Fallback | Fork Bevel if maintenance stops |

## 3. Current state (facts from this repo)

- About 190 posts in `_source/_posts/`, named `YYYY-MM-DD-slug.md`.
- Pretzel serves posts at `/YYYY/MM/DD/slug.html`. Existing external links use this form.
- Front matter keys in use: `layout`, `title`, `teaser`, `author`, `comments`, `image`, `tags`.
- 302 uses of `{% post_url x.md %}` in posts.
- About 330 image references of the form `{{ site.baseurl }}/img/...` (and a few variants such as `{{ site.baseurl }}im...`, to be found by the script's report).
- Layouts: `layout`, `layouthome`, `layoutpage`, `page`, `post`, `tagpage`. They use only `for`, `if`, `assign`, and the filters `date`, `date_to_rfc822`, `date_to_xmlschema` and `xml_escape`.
- 11 hand-made tag pages in `_source/tag/<Tag>/index.md`.
- Generated feeds from templates: `atom.xml`, `rss.xml`, `sitemap.xml`. Other pages: `index.html`, `archive.html`, `about.md`, `privacy.md`, `sponsors.md`.
- Static assets: `css/` (style, prism, cookiebar, fontawesome), `js/` (jquery, prism, cookiebar), `img/` (about 100 files), favicons, `site.webmanifest`, `browserconfig.xml`, `ads.txt`.
- Build: `taste.bat` / `bake.bat` call `pretzel`. The Pretzel binaries, `Shim.*` and `_cert/` live in the repo root.

## 4. Target architecture

New project in `AspNetHacker.Blog/`, net10.0, `Microsoft.NET.Sdk.Web`:

```
AspNetHacker.Blog/
  AspNetHacker.Blog.csproj                # Bevel + Bevel.Markdown + Bevel.Feeds, pinned versions
  Program.cs                 # AddBevel(...), MapStatic routes, sitemap, robots, feeds
  _Imports.razor
  Data/
    Posts/
      BlogPost.cs            # record, [DataSource("Posts", "./*.md")], processors, groups
      *.md                   # converted posts (moved from _source/_posts)
    Pages/                   # about, privacy, sponsors as Markdown records (or plain razor)
    Site/site.json           # title, author bio, sponsor, social links
  Pages/
    HomePage.razor           # paged list
    PostPage.razor
    TagPage.razor            # one page per tag
    TagsPage.razor           # tag overview with counts
    ArchivePage.razor
    AboutPage.razor, ...
    NotFoundPage.razor       # /404.html
  Layouts/MainLayout.razor   # replaces layout.html / layoutpage.html
  Components/                # AuthorFooter, SponsorBanner, ShareLinks, Utterances, PostList
  wwwroot/                   # css, js, img, favicons, manifest, ads.txt
```

### 4.1 Content model

```csharp
[DataSource("Posts", "./*.md", OrderBy = "Date desc, Title")]
[Process<DropDrafts>(Order = -1)]
public sealed record BlogPost(
    [property: Unique(IgnoreCase = true)] string Slug,
    string Title,
    DateOnly Date,
    string RawMarkdown,
    string Teaser = "",
    string Author = "Jürgen Gutsch",
    string Image = "",
    bool Comments = false,
    bool Draft = false,
    [GroupBy("Tags")] string[] Tags = default!,
    [GroupByDate("Archive", GroupPeriod.Month)] DateOnly ArchiveDate = default);
```

The exact attribute syntax will be fixed in the prototype against the generated API. The docs were read, not executed.

Bevel.Markdown processors add `Html`, `Excerpt`, `ReadingMinutes` and so on. These are optional extras.

### 4.2 Routes

| Page | Route | Notes |
|---|---|---|
| Home | `/` and `/page/{PageNumber}` | `MapStaticPaged`, first page at root |
| Post | `/{Year}/{Month}/{Day}/{Slug}.html` | **Must match the old URLs.** Tokenized `.html` routes are undocumented, so see R2 |
| Tag | `/tags/{Slug}` | generated groups |
| Tag overview | `/tags` | all tags with counts |
| Archive | `/archive` | by year/month |
| About, privacy, sponsors | `/about`, `/privacy`, `/sponsors` | the old URLs need checking, see 6.5 |
| Feeds | `/rss.xml`, `/atom.xml` | same URLs as today |
| Sitemap, robots | `/sitemap.xml`, `/robots.txt` | `MapSitemap`, `MapRobots` |
| 404 | `/404.html` | `MapStatic<NotFoundPage>` |

`OutputStyle` for pages without an extension is decided in the prototype. Old tag URLs (`/tag/<Name>/`) are barely used, so the tag routes follow Bevel conventions and no redirects are needed.

## 5. Conversion script (one-off, dry-run first)

Location: `tools/convert-posts` (small .NET file-based app or PowerShell). Reads `_source/_posts`, writes to `AspNetHacker.Blog/Data/Posts`. It never modifies originals in place until the PR is accepted.

For each post:

1. **File name.** `2019-01-15-slug.md` becomes `slug.md`, with `date: 2019-01-15` and `slug: slug` in the front matter. The original date and slug are the single source for the old URL.
2. **Front matter.** Drop `layout`, keep the rest. Normalise `tags` to a list and trim whitespace. Add `draft: false` only where it is needed.
3. **Post links.** `{% post_url some-file.md %}` is resolved to the target post's old URL, or to a Markdown link to the new route (final form decided in the prototype). Unresolvable ones are listed in the report. Several are known to reference unusual names such as `aspnetcore6-01.md`.
4. **Images.** `{{ site.baseurl }}/img/x.png` becomes `/img/x.png`. Variants are reported.
5. **Other Liquid.** Any remaining `{{`, `{%` outside code fences is reported. Liquid examples inside code fences must be left untouched.
6. **Report.** A markdown report with counts and every unresolved item. The script exits non-zero if anything is unresolved.

Reference-checking later: Bevel fails the export on missing links, which doubles as validation.

## 6. Step-by-step plan

Each step is its own commit, so review is incremental.

1. **Scaffold.** `dotnet new install Bevel.Templates`, `dotnet new bevel-blog`, trimmed to what is needed. Pin versions in the csproj. Add `global.json` pinning the SDK major.
2. **Content model and a sample.** Convert about 10 representative posts (old, new, with code, images, tables, `post_url` links) and render them.
3. **Layouts.** Port `layout`, `layoutpage`, `layouthome`, `page`, `post`, `tagpage` to Razor. Reuse the existing CSS and JS unchanged at first. Port the author footer, sponsor banner, share links and utterances script. Previous/next links are computed from the ordered list.
4. **Routes and URL parity.** Implement the routes in section 4.2. Produce the URL list of the Pretzel build (`bake.bat`) and diff it against the Bevel output.
5. **Feeds and sitemap.** RSS, Atom, sitemap and robots. Validate the feeds.
6. **Tags.** Overview page with counts and per-tag pages, using Bevel conventions.
7. **Convert all posts.** Run the script and fix the report.
8. **Static assets.** Move assets into `wwwroot`, and verify favicons, manifest, `ads.txt`.
9. **Deployment.** See section 7.
10. **Cutover.** Remove Pretzel (`Pretzel.exe`, the DLLs, `Shim.*`, `bake.bat`, `taste.bat`) and `_source/`'s Pretzel config. Delete `_cert/` (confirmed unused). Update `CLAUDE.md` and `README.md`.

## 7. Deployment

Today: GitHub to an Azure Windows App Service, built by Kudu.

- **Option A (preferred, simple):** keep Kudu. Kudu runs a custom deploy command: `dotnet publish -c Release -p:BevelExportOnPublish=true`, then serves the exported HTML. Requires the .NET 10 SDK on the App Service build image.
- **Option B (fallback):** a GitHub Actions workflow builds the site with `dotnet run -c Release -- --bevel-build dist --no-launch-profile` and deploys only the static output to the same Azure site.

Option A is tested first in a throwaway Azure site (R1).

## 8. Risks and open questions

| ID | Risk | How we resolve it |
|---|---|---|
| R1 | Kudu may not have the .NET 10 SDK, and the docs don't say how `BevelExportOnPublish` behaves on an SDK-only host | Test early on a throwaway site. Use Option B if it fails |
| R2 | A tokenized `.html` route (`/{Year}/{Month}/{Day}/{Slug}.html`) is not documented | Test in step 2. Fallback: register one file-style route per post from a generated list |
| R3 | Markdig (Bevel.Markdown) vs MarkdownDeep: tables, fenced code with Prism classes and raw HTML can render differently | Render and compare a sample. Raw HTML passes through by default (`AllowRawHtml = true`) |
| R4 | Tag slugs change (`C#` becomes `c-sharp`), so old tag URLs break | Accepted. Old tag URLs are barely used |
| R5 | Bevel is pre-1.0 | Pin versions, keep a fork as an exit |
| R6 | `Bevel.Feeds` Atom support is unconfirmed (docs not read) | Fall back to `BevelResults.Xml` |
| R7 | The relative image handling the docs mention only matters for images next to a post. We use root-relative `/img/...` | None needed. Confirm in step 2 |

Resolved in review:

1. Project name and folder: `AspNetHacker.Blog`.
2. Old `/tag/<Name>/` URLs are barely used, so tag routes follow Bevel conventions and no redirects are needed.
3. `_cert/` is not needed and was never used. It is deleted at cutover.
4. The Azure site is a Windows App Service. The Kudu SDK check in R1 applies to Windows.

## 9. Definition of done

- Every old URL in the Pretzel build resolves in the new build (or has an explicit redirect), shown by a diff.
- All posts convert with an empty "unresolved" report.
- Feeds and sitemap validate.
- Deployment works on the real Azure site.
- Pretzel files are removed and the docs are updated.
