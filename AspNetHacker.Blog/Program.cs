using Bevel.Feeds;
using AspNetHacker.Blog;
using AspNetHacker.Blog.Data;
using AspNetHacker.Blog.Pages;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddSiteMarkdown();

builder.AddBevel(options =>
{
    options.SiteUrl = "https://asp.net-hacker.rocks";
    options.OutputStyle = BevelOutputStyle.DirectoryIndex;
});

var app = builder.Build();

app.UseStaticFiles();
app.UseStatusCodePagesWithReExecute("/404.html");

// Home: first page at "/", the rest at /page/{PageNumber}.
app.MapStaticPaged<HomePage>("/page/{PageNumber}", (ISiteData data) => data.Posts,
    pageSize: 5, mapFirstPageAtRoot: true);

// Posts keep their Pretzel URLs: /2019/01/15/some-slug.html
app.MapStatic<PostPage>("/{Year}/{Month}/{Day}/{Slug}.html", (ISiteData data) => data.Posts);

// Tags
app.MapStatic<TagsPage>("/tags");
app.MapStatic<TagPage>("/tags/{Slug}", (ISiteData data) => data.Posts.Tags);

// Pages keep their old .html URLs
app.MapStatic<ArchivePage>("/archive.html");
app.MapStatic<ContentPage>("/{Slug}.html", (ISiteData data) => data.Pages);
app.MapStatic<NotFoundPage>("/404.html");

// RSS and Atom share one feed definition. Both URLs exist today (Pretzel).
BevelFeed BuildFeed(IServiceProvider sp)
{
    var data = sp.GetRequiredService<ISiteData>();
    var links = sp.GetRequiredService<ISiteLinks>();
    return new BevelFeed(data.Site.Title, data.Posts.OrderByDescending(p => p.Date)
        .Select(p => new BevelFeedItem(links.To(p), p.Title)
        {
            Summary = p.Teaser,
            Published = new DateTimeOffset(p.Date.ToDateTime(TimeOnly.MinValue), TimeSpan.Zero)
        }))
    {
        Description = data.Site.Description,
        MaxItems = 20
    };
}

app.MapRssFeed("/rss.xml", BuildFeed);
app.MapAtomFeed("/atom.xml", BuildFeed);

app.MapSitemap();

app.Run();
