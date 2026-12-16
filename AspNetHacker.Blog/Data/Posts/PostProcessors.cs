namespace AspNetHacker.Blog.Data;

/// <summary>
///     Removes drafts (<c>draft: true</c> in the front matter) unless the build-time environment is Development.
///     <c>!IsDevelopment()</c> (not <c>IsProduction()</c>) so Staging and preview builds never publish drafts.
///     Debug builds run build-time code as Development; Release builds run as Production.
/// </summary>
public sealed class DropDrafts(IHostEnvironment env) : IProcessor<BlogPost>
{
    public ProcessResult<BlogPost> Process(BlogPost post)
        => post.Draft && !env.IsDevelopment() ? ProcessResult.Remove : post;
}
