namespace Retail.Payments;

public static class ConfigReport
{
    public record Entry(string Key, string? Value, string Source);

    /// <summary>For each key, finds the provider that wins: providers added later override earlier ones.</summary>
    public static IEnumerable<Entry> Build(IConfigurationRoot root, params string[] keys)
    {
        foreach (var key in keys)
        {
            var entry = new Entry(key, null, "(not set)");
            foreach (var provider in root.Providers.Reverse())
            {
                if (provider.TryGet(key, out var value))
                {
                    entry = new Entry(key, value, provider.ToString() ?? provider.GetType().Name);
                    break;
                }
            }
            yield return entry;
        }
    }
}
