namespace Retail.Payments.Models;

public record CardDetails(string Last4, string Network);

public record PaymentRequest(string OrderId, decimal Amount, string Method, CardDetails? Card);

public record PaymentResult(string OrderId, bool Approved, string Reference);

public record SettlementBatch(string BatchId, List<CapturedPayment> Payments);

public record CapturedPayment(string PaymentId, decimal Amount, DateTimeOffset CapturedAt);
