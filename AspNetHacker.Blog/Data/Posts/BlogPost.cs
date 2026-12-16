using Bevel.Markdown;

namespace AspNetHacker.Blog.Data;

// Each Markdown file under Data/Posts is one post. The slug comes from the file name; the date comes from the
// front matter (the converter moves it there from the old Pretzel file name 2019-01-15-slug.md).
[DataSource("Posts", "./**/*.md", OrderBy = "Date desc, Title")]
[Process<DropDrafts>(Order = -1)]
public sealed record BlogPost(
    [Unique(IgnoreCase = true)] string Slug,
    string Title,
    DateOnly Date,
    string Teaser,
    [GroupBy("Tags")] string[] Tags,
    string RawMarkdown,
    string Author = "Jürgen Gutsch",
    string Image = "/img/cardlogo-dark.png",
    bool Comments = false,
    [Process<ReadingMinutesProcessor>(nameof(RawMarkdown))] int ReadingMinutes = 0,
    bool Draft = false)
{
    // Route tokens for the old Pretzel URL scheme /yyyy/MM/dd/slug.html
    public string Year => Date.ToString("yyyy");
    public string Month => Date.ToString("MM");
    public string Day => Date.ToString("dd");
}
