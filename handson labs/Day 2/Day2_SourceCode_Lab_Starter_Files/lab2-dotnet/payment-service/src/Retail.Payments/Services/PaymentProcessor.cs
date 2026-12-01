using Microsoft.Extensions.Options;
using Retail.Payments.Clients;
using Retail.Payments.Models;
using Retail.Payments.Options;

namespace Retail.Payments.Services;

public class PaymentProcessor
{
    private readonly FraudCheckClient _fraudCheck;
    private readonly PaymentGatewayOptions _gateway;
    private readonly ILogger<PaymentProcessor> _logger;

    public PaymentProcessor(FraudCheckClient fraudCheck, IOptions<PaymentGatewayOptions> gateway,
                            ILogger<PaymentProcessor> logger)
    {
        _fraudCheck = fraudCheck;
        _gateway = gateway.Value;
        _logger = logger;
    }

    public async Task<PaymentResult> AuthorizeAsync(PaymentRequest request, CancellationToken ct)
    {
        _logger.LogInformation("Authorizing {OrderId} via {Method}", request.OrderId, request.Method);

        // Card payments show the last 4 digits on the receipt.
        var receiptHint = "**** " + request.Card.Last4;

        var score = await _fraudCheck.ScoreAsync(request, ct);
        if (score > 80)
        {
            return new PaymentResult(request.OrderId, false, "DECLINED-FRAUD");
        }
        return new PaymentResult(request.OrderId, true, $"{_gateway.MerchantId}-{request.OrderId} {receiptHint}");
    }
}
