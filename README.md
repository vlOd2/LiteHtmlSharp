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
into a shared and static library that the C# wrapper consumes via P/Invoke.

### Building
Building is done via a python script that wraps CMake (using Ninja) and configures the appropriate toolchain

The following target combinations are supported:
| Platform 	| Arch  	| Notes                      	|
|----------	|-------	|----------------------------	|
| Windows* 	| x64   	| Uses MSVC as the toolchain 	|
| Windows* 	| ARM64 	| Uses MSVC as the toolchain 	|
| Windows* 	| x86   	| Uses MSVC as the toolchain 	|
| Linux    	| x64   	| Uses Zig as the toolchain  	|
| Linux    	| ARM64 	| Uses Zig as the toolchain  	|

>[!IMPORTANT]
>Builds for Windows can only be performed on Windows, as they use MSVC

### Build requirements (Windows)
- CMake (`winget install -e --id Kitware.CMake`)
- Ninja (`winget install -e --id Ninja-build.Ninja`)
- MinGW (`winget install -e --id MartinStorsjo.LLVM-MinGW.UCRT`)
- UV (`winget install -e --id astral-sh.uv`)
- Visual Studio 2026 with C++ workload + any platform specific MSVC support

### Build requirements (Linux)
- `build-essential` (Debian, Ubuntu, etc) or equivalent
- CMake
- Ninja
- UV
- Zig

No installation commands are provided because they differ between distros and package managers

### Build script usage

```bash
# Target is current os and arch
uv run --python 3.12 LiteHtmlLib/build.py
# Target is win-x64
uv run --python 3.12 LiteHtmlLib/build.py --os windows --arch x64
# Target is linux-arm64
uv run --python 3.12 LiteHtmlLib/build.py --os linux --arch arm64
```

```
usage: build.py [-h] [--os {windows,linux}] [--arch {x86,x64,arm64}] [--clean] [--clean-build] [--config-only]
                [--build-only]

Configure and build LiteHtmlLib for Windows or Linux targets using MSVC and Zig.

options:
  -h, --help            show this help message and exit
  --os {windows,linux}  Target operating system
  --arch {x86,x64,arm64}
                        Target architecture
  --clean               Remove the target build directory and exit
  --clean-build         Clean and rebuild the target
  --config-only         Configure without building or installing
  --build-only          Build without installing
```

## LiteHtmlSharp
The main project of these bindings that provides a C# abstract class equivalent of the C++ document_container.
 
Most of the of the structs and class methods have been ported.

It is **native AOT** compatible and also allows for static linking, to produce shared-library free distributions