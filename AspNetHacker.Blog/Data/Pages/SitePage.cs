namespace AspNetHacker.Blog.Data;

// Static pages (about, privacy, sponsors): /about.html, /privacy.html, /sponsors.html
[DataSource("Pages", "./*.md")]
public sealed record SitePage(
    [Unique(IgnoreCase = true)] string Slug,
    string Title,
    string RawMarkdown,
    string Author = "Jürgen Gutsch",
    bool Comments = false);
