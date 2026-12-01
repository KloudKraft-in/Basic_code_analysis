namespace Retail.Loyalty.Models;

public record Tier(string Name, decimal Multiplier);

// Tier is null until a new member completes their first purchase.
public record Member(string Id, string Name, Tier? Tier);
