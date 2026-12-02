using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

namespace LiteHtmlSharp;

public class NativeLoader
{
    static NativeLoader()
    {
        if (!RuntimeFeature.IsDynamicCodeSupported)
            return;
        NativeLibrary.SetDllImportResolver(typeof(NativeLoader).Assembly, ResolveDll);
    }

    private static nint ResolveDll(string libraryName, Assembly assembly, DllImportSearchPath? searchPath)
    {
        if (libraryName != PInvoke.LIB_FILE)
            return nint.Zero;

        string rid = RuntimeInformation.RuntimeIdentifier;
        string fileName = GetPlatformFileName(libraryName);
        string fullPath = Path.Combine(AppContext.BaseDirectory, "runtimes", rid, "native", fileName);

        if (File.Exists(fullPath) && NativeLibrary.TryLoad(fullPath, out nint handle))
            return handle;

        return nint.Zero;
    }

    private static string GetPlatformFileName(string name)
    {
        if (RuntimeInformation.IsOSPlatform(OSPlatform.Windows))
            return $"{name}.dll";

        if (RuntimeInformation.IsOSPlatform(OSPlatform.Linux))
            return $"lib{name}.so";

        return name;
    }
}
