using Retail.Payments.Data;

namespace Retail.Payments.Workers;

/// <summary>Every 30 minutes, sends captured payments to the bank for settlement.</summary>
public class SettlementWorker : BackgroundService
{
    private readonly LedgerRepository _ledger;
    private readonly ILogger<SettlementWorker> _logger;

    public SettlementWorker(LedgerRepository ledger, ILogger<SettlementWorker> logger)
    {
        _ledger = ledger;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(30));
        while (await timer.WaitForNextTickAsync(stoppingToken))
        {
            OnSettlementTick();
        }
    }

    private async void OnSettlementTick()
    {
        var batch = await _ledger.GetPendingBatchAsync(CancellationToken.None);
        _logger.LogInformation("Settlement tick: batch {BatchId} has {Count} payments",
            batch.BatchId, batch.Payments.Count);

        var oldest = batch.Payments.Min(p => p.CapturedAt);
        var total = batch.Payments.Sum(p => p.Amount);
        _logger.LogInformation("Settling {Total} captured since {Oldest}", total, oldest);
    }
}
