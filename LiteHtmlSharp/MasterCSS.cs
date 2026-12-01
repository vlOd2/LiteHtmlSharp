using System.Reflection;

namespace LiteHtmlSharp;

public class MasterCSS
{
    public static readonly string Contents = Read();

    private static string Read()
    {
        Assembly assembly = Assembly.GetExecutingAssembly();
        using Stream? stream = assembly.GetManifestResourceStream($"{nameof(LiteHtmlSharp)}.master.css")
            ?? throw new FileNotFoundException($"Could not find embedded master css");
        using StreamReader reader = new(stream);
        return reader.ReadToEnd();
    }
}
