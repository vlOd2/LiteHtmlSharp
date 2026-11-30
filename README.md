# LiteHtmlSharp

LiteHtmlSharp is a C# cross-platform library that wraps the fantastic [litehtml](https://github.com/litehtml/litehtml) C++ library

> litehtml is the lightweight HTML rendering engine with CSS2/CSS3 support. Note, litehtml itself does
> not draw any text, pictures or other graphics and litehtml does not depend of any image/draw/font library. 
> You are free to use any library to draw images, fonts and any other graphics. litehtml just parses
> HTML/CSS and places the HTML elements into right position (renders HTML).

## LiteHtmlLib (C++)
The first layer of this library is a C++ project (see the LiteHtmlLib directory) that wraps the litehtml 
[document_container](https://github.com/litehtml/litehtml/wiki/document_container) abstract class
in a way that the C# PInvoke system can interact with. This code along with the litehtml C++ is compiled
into a native binary that our C# wrapper consumes with DLLImports.

## LiteHtmlSharp
Second layer is a C# shared project that provides a C# abstract class equivalent of the C++ document_container. 
Most of the of the structs and class methods have been ported.  
