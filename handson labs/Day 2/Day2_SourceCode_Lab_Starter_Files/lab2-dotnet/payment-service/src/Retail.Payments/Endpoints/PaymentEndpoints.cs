using Retail.Payments.Models;
using Retail.Payments.Services;

namespace Retail.Payments.Endpoints;

public static class PaymentEndpoints
{
    public static void MapPaymentEndpoints(this WebApplication app)
    {
        app.MapPost("/api/payments/authorize", AuthorizeAsync);
        app.MapGet("/health", () => Results.Ok(new { status = "UP" }));
    }

    private static async Task<IResult> AuthorizeAsync(
        PaymentRequest request, PaymentProcessor processor, CancellationToken ct)
    {
        var result = await processor.AuthorizeAsync(request, ct);
        return Results.Ok(result);
    }
}
