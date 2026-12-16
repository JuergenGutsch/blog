---
date: 2019-04-16
title: "Sharpcms.Core - Migrating an old ASP.NET CMS to ASP.​NET Core on Twitch"
teaser: "For my Twitch stream I planned to show how to migrate a legacy ASP.NET application to ASP.NET Core, to start a completely new ASP.NET Core project and to show some news about the .NET Developer Community. When I did the first stream and introduced the plans to the audience, it somehow turns into the direction to migrate the legacy application. "
author: "Jürgen Gutsch"
comments: true
image: "/img/cardlogo-dark.png"
tags:
- ASP.NET Core
- Stream
- Sharpcms
---
On [my Twitch stream](https://www.twitch.tv/juergengutsch) I planned to show how to migrate a legacy ASP.NET application to ASP.NET Core, to start a completely new ASP.NET Core project and to show some news about the .NET Developer Community. When I did the first stream and introduced the plans to the audience, it somehow turns into the direction to migrate the legacy application. So I chose the old [Sharpcms](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core) project to show the migration, which is maybe not the best choice because this CMS doesn't use the common ASP.NET patterns. 

## About the sharpcms

Initially the [Sharpcms](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core) was built by a Danish developer. Back when he stopped maintaining it, me and my friend Thomas Huber asked him to take over his project and to continue maintaining this project. He said yes and since than we were the main contributors and coordinators of this project.

> This is where my Twitter handle was born. Initially I planned to use this Twitter account to promote the sharpcms, but I used it off-topic. I promoted blog posts, community events using this account as well did some interesting discussions on twitter. I used it too much, it got linked everywhere and it didn't make sense to change it anymore. 
> Anyway the priorities changed. The sharpcms wasn't the main hobby project anymore, but I still used this Twitter handle. It still kinda makes sense to me, because I work with CSharp and I'm a kind of a CMS expert. (I developed on two different ones for years and used a lot more.)

We had huge plans with this project, but as always plans and priorities change with new family members and new jobs. We haven't done anything on that CMS for years. Actually I'm not sure whether this CMS is still used or not.

Anyway. This is one of the best CMS systems from my perspective. Easy to setup, lightweight and fast to run and easy to use for users without a technical background. Creating templates for this CMS need a good knowledge of XML and XSLT, because XML is the base of this CMS and XSLT is used for the templates. This was super fast with the .NET Framework. Caching wasn't really needed for the sharpcms.

## Juergen.IO.Stream

In the first show on Twitch I introduced the plans about to migrate the sharpcms and the other one about to start a plain new ASP.NET Core project. It turns out that the audience wanted to see the migration project. I introduced the sharpcms, showed the original sources and started to create .NET Standard libraries to show the difficulties.

I wasn't that pessimistic than the audience, cause I still knew that CMS. There where not too much dependencies to the classic ASP.NET and System.Web stuff. And as expected it wasn't that hard.

The rendering of the output in the sharpcms is completely based on XML and XSLT. The sharpcms creates a XML structure that get's interpreted and rendered using XSLT templates. 

> XSLT is a XML based programming language that navigates through XML data and crates any output. It actually is a programming language, you are able to create decision statements, loops, functions and variables. It is limited, but as well as Razor, ASP or PHP you mix the programming language with the output you wanna create, which makes it easy and intuitive to use.

This means there is no rendering logic in the C# codes. All the C# code does is to work on the request and to create the XML data containing the data to show. At the end it transforms the XML using the XSLT templates.

The main work I needed to do to create the Sharpcms running is to wrap the ASP.NET Core request context into a request context that looks similar to the System.Web version that was used inside the Sharpcms. Because it heavily uses the ASP.NET WebForm page object and its properties. 

The migration strategy was to get it running even if it is kinda hacky and to clean it up later on. Know we are in this state. The old Sharpcms sources are working on ASP.NET Core using .NET Standard libraries.

The Sharpcms.Core running on Azure: [https://sharpcms.azurewebsites.net](https://sharpcms.azurewebsites.net/)

## Performance

[Albert Weinert](https://blog.der-albert.com) (a community guy, former MVP and a [Twitch streamer](https://www.twitch.tv/deralbertlive) as well) told me during the first stream, that XSLT isn't that fast in .NET Core. Unfortunately he was right. The transformation speed and the speed of reading the XML data isn't that fast.

We'll need to have a look into the performance and to find a way to speed it up. Maybe to create a alternative view engine to replace the XML and XSLT based view engine somewhen. It would also be possible to have multiple view engines. Razor, Handlebars or Liquid would be an option. All of these already have .NET implementations which can be used here.

## Next steps

Even though the CMS is now running on ASP.NET Core, there's still a lot to do. Here are the next issues I need to work on:

* Build on Azure DevOps [#8](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/8)

* Performance:
  * Get rid of the physical XML data and move the data to a database [#4](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/4)
  * Speed up the XSL transformation [#3](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/3)
  * Find another way to render the UI, maybe using razor, handlebars or liquid [#2](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/2)
  * Add caching [#1](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/1)
* Cleanup the codes [#9](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/9)
* User password encryption [#5](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/5)
* Provide NuGet packages to easily use the sharpcms [#6](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/6)
  * Provide a package for the frontend as well [#7](https://github.com/JuergenGutschOnTwitch/Sharpcms.Core/issues/7)
* Map the Middleware as routed one, like it should work in ASP.NET core 3.0

## Join me

If you like to join me in the stream to work together with me on the Sharpcms.Core, feel free to tell me. I would be super happy to do a pair programming session to work on a specific problem. It would be great to have experts on this topics in the stream:

* Razor or Handlebars to create an alternative view engine 
* Security and Encryption to make this CMS more secure
* DevOps to create a build and release pipeline 

## Summary

Migrating the old Sharpcms to ASP.NET Core was fun, but it's not yet done. There is a lot more to do. I'll continue working on it on my stream, but will also do some other stuff in the streams. 

If you like to work on the Sharpcms to help me to solve some issues or to start creating a modern documentation. Feel free. This would help a lot. 

- Create an Issue and I'll discuss it [in the stream](https://www.twitch.tv/juergengutsch). 
- Create a PR and I'll discuss and merge it during [the stream](https://www.twitch.tv/juergengutsch).