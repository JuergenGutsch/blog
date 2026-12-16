# ASP.NET Hacker
Personal blog about web development based on .NET and .NET Core:<br/>
[https://asp.net-hacker.rocks](https://asp.net-hacker.rocks)

<a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/"><img alt="Creative Commons License" style="border-width:0" src="https://i.creativecommons.org/l/by-sa/4.0/88x31.png" /></a><br /><span xmlns:dct="http://purl.org/dc/terms/" property="dct:title">The ASP.NET Hacker Blog</span> by <a xmlns:cc="http://creativecommons.org/ns#" href="https://asp.net-hacker.rocks" property="cc:attributionName" rel="cc:attributionURL">Jürgen Gutsch</a> is licensed under a <a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/">Creative Commons Attribution-ShareAlike 4.0 International License</a>.

## Building

The blog is built with [Bevel](https://khalidabuhakmeh.github.io/bevel/) (.NET 10 SDK):

```
cd AspNetHacker.Blog
dotnet run                                                          # live preview
dotnet run -c Release --no-launch-profile -- --bevel-build dist     # static export
```
