using Retail.Payments.Models;

namespace Retail.Payments.Data;

/// <summary>Reads captured payments that are waiting for settlement (database code omitted).</summary>
public class LedgerRepository
{
    public Task<SettlementBatch> GetPendingBatchAsync(CancellationToken ct)
    {
        // Real implementation queries the ledger database; the batch can be empty.
        return Task.FromResult(new SettlementBatch($"B-{DateTime.UtcNow:yyyyMMddHHmm}", new List<CapturedPayment>()));
    }
}
