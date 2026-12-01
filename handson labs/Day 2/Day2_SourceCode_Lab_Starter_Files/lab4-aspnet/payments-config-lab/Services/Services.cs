using Microsoft.Extensions.Options;
using Retail.Payments.Options;

namespace Retail.Payments.Services;

public interface IFraudCheck
{
    int Score(string orderId, decimal amount);
}

public class RuleBasedFraudCheck : IFraudCheck
{
    public int Score(string orderId, decimal amount) => amount > 100000m ? 90 : 10;
}

/// <summary>Scoped: one instance per HTTP request.</summary>
public class RequestContext
{
    public string Id { get; } = "req-" + Guid.NewGuid().ToString("N")[..8];
}

/// <summary>Transient: a new instance every time it is requested.</summary>
public class IdGenerator
{
    public string Id { get; } = "gen-" + Guid.NewGuid().ToString("N")[..8];
}

/// <summary>Singleton: one instance for the whole application.</summary>
public class AuditLogger
{
    private readonly ILogger<AuditLogger> _logger;

    public AuditLogger(ILogger<AuditLogger> logger)
    {
        _logger = logger;
    }

    public string Id { get; } = "audit-" + Guid.NewGuid().ToString("N")[..8];

    public void Record(string message) => _logger.LogInformation("AUDIT {Message}", message);
}

public class PaymentProcessor
{
    private readonly IFraudCheck _fraudCheck;
    private readonly PaymentGatewayOptions _gateway;
    private readonly AuditLogger _audit;

    public PaymentProcessor(IFraudCheck fraudCheck, IOptions<PaymentGatewayOptions> gateway, AuditLogger audit)
    {
        _fraudCheck = fraudCheck;
        _gateway = gateway.Value;
        _audit = audit;
    }

    public object Process(string orderId, decimal amount)
    {
        var score = _fraudCheck.Score(orderId, amount);
        _audit.Record($"{orderId} scored {score} via {_gateway.BaseUrl}");
        return new { orderId, amount, fraudScore = score, approved = score < 80, gateway = _gateway.BaseUrl };
    }
}
