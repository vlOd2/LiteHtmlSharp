using LiteHtmlSharp;
using System.Reflection;
using System.Runtime.InteropServices;

namespace SDLTest;

public class LibInterop : ILibInterop
{
    static LibInterop()
    {
        NativeLibrary.SetDllImportResolver(typeof(LibInterop).Assembly, DllImportResolver);
    }

    private static nint DllImportResolver(string libraryName, Assembly assembly, DllImportSearchPath? searchPath)
    {
        if (libraryName != LiteHtmlLibFile)
            return 0;

        // On macOS/Linux, the native library is named liblitehtml.dylib/so
        // On Windows, it's LiteHtmlLib.dll
        string platformLibName = LiteHtmlLibFile;

        if (RuntimeInformation.IsOSPlatform(OSPlatform.OSX) || RuntimeInformation.IsOSPlatform(OSPlatform.Linux))
            platformLibName = "litehtml";

        // Try to load with default resolution first
        if (NativeLibrary.TryLoad(platformLibName, assembly, searchPath, out nint handle))
            return handle;

        // Fallback: Try to construct the path manually based on RID
        string assemblyDir = Path.GetDirectoryName(assembly.Location) ?? "";
        string rid = RuntimeInformation.ProcessArchitecture switch
        {
            Architecture.X64 => RuntimeInformation.IsOSPlatform(OSPlatform.Windows) ? "win-x64" :
                               RuntimeInformation.IsOSPlatform(OSPlatform.OSX) ? "osx-x64" : "linux-x64",
            Architecture.X86 => "win-x86",
            Architecture.Arm64 => RuntimeInformation.IsOSPlatform(OSPlatform.Windows) ? "win-arm64" :
                                 RuntimeInformation.IsOSPlatform(OSPlatform.OSX) ? "osx-arm64" : "linux-arm64",
            _ => ""
        };

        if (string.IsNullOrEmpty(rid))
            throw new DllNotFoundException($"Could not determine RID for current platform and architecture");

        string extension = RuntimeInformation.IsOSPlatform(OSPlatform.Windows) ? ".dll" :
                        RuntimeInformation.IsOSPlatform(OSPlatform.OSX) ? ".dylib" : ".so";
        string libPrefix = RuntimeInformation.IsOSPlatform(OSPlatform.Windows) ? "" : "lib";

        // Simple filename without RID: liblitehtml.dylib or LiteHtmlLib.dll
        string fileName = RuntimeInformation.IsOSPlatform(OSPlatform.Windows)
            ? $"{platformLibName}{extension}"
            : $"{libPrefix}{platformLibName}{extension}";

        // Try in standard NuGet runtimes folder structure first
        string runtimePath = Path.Combine(assemblyDir, "runtimes", rid, "native", fileName);
        if (File.Exists(runtimePath) && NativeLibrary.TryLoad(runtimePath, out handle))
        {
            return handle;
        }

        // Try in RID subdirectory (simplified structure)
        runtimePath = Path.Combine(assemblyDir, rid, fileName);
        if (File.Exists(runtimePath) && NativeLibrary.TryLoad(runtimePath, out handle))
        {
            return handle;
        }

        // Fallback: Try in assembly directory root (for direct file placement)
        runtimePath = Path.Combine(assemblyDir, fileName);
        if (File.Exists(runtimePath) && NativeLibrary.TryLoad(runtimePath, out handle))
        {
            return handle;
        }

        throw new DllNotFoundException($"Unable to load native library '{platformLibName}' for RID '{rid}'.");
    }


}
