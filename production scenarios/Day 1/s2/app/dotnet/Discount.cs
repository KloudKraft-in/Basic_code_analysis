namespace Pricing;

public static class Discount
{
    private const int GoldPercent = 5;
    private const int PlatinumPercent = 10;

    public static decimal DiscountFor(string? tier, decimal subtotal)
    {
        int percent = tier switch
        {
            "GOLD" => GoldPercent,
            "PLATINUM" => PlatinumPercent,
            _ => 0
        };
        decimal rate = percent / 100m;   // 'm' suffix = decimal literal, so this is NOT integer division
        return subtotal * rate;
    }
}
