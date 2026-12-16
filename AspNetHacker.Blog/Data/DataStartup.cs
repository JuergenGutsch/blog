namespace AspNetHacker.Blog.Data;

// Optional hook (at most one per project) that registers the services your build-time data code can use.
public sealed class DataStartup : IBevelDataStartup
{
    public void ConfigureServices(IServiceCollection services, IConfiguration configuration)
        => services.AddSiteMarkdown();
}
