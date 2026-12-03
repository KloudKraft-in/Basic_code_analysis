# Pricing Rule Implementations (same rule, three languages)

The loyalty-discount rule is implemented once per platform team:

| Platform | File | Owner |
|---|---|---|
| Storefront API (Java) | `java/src/pricing/Discount.java` | Checkout & Orders Squad |
| Back-office (C# / .NET) | `dotnet/Discount.cs` | Finance Systems Team |
| Web basket (Node.js) | `node/discount.js` | Digital Experience Team |

Rule: GOLD = 5%, PLATINUM = 10%, anything else = 0%. Discount = subtotal x rate.
