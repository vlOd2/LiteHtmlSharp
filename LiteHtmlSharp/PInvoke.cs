using LiteHtmlSharp;
using System.Runtime.InteropServices;

#pragma warning disable SYSLIB1054

#if AUTO_UTF8
using Utf8Str = System.String;
#else
using Utf8Str = nint;
#endif

internal static class PInvoke
{
    public const string LIB_FILE = "LiteHtmlLib";
#if AUTO_UTF8
    public const CharSet cs = CharSet.Ansi;
#else
    public const CharSet cs = CharSet.Unicode;
#endif
    public const CallingConvention cc = CallingConvention.Cdecl;

    [DllImport(LIB_FILE, CallingConvention = cc, SetLastError = true)]
    public static extern void Init(ref DocumentCalls document, InitCallbacksFunc initFunc);

    [DllImport(LIB_FILE, CallingConvention = cc, SetLastError = true)]
    public static extern int GetWidthTest(Utf8Str docContainer);

    [DllImport(LIB_FILE, CallingConvention = cc, SetLastError = true)]
    public static extern Utf8Str CreateDocContainer();

    [DllImport(LIB_FILE, CallingConvention = cc, SetLastError = true)]
    public static extern Utf8Str EchoTest(Utf8Str testStr);

    [DllImport(LIB_FILE, CallingConvention = cc)]
    public static extern LiteHtmlDiagnostics GetGlobalDiagnostics();
}