using Microsoft.Extensions.DependencyInjection;

// Stand-in for an EF Core DbContext-backed repository: one instance per scope (per request / per job run).
public interface IOrderRepository { int CountPendingOrders(); }

public class OrderRepository : IOrderRepository
{
    public int CountPendingOrders() => 42;
}

public class ReportGenerationWorker
{
    private readonly IOrderRepository _repo;

    public ReportGenerationWorker(IOrderRepository repo) => _repo = repo;

    public void Execute() => Console.WriteLine($"Report generated for {_repo.CountPendingOrders()} pending orders.");
}

public static class Program
{
    public static int Main()
    {
        Console.WriteLine("Starting Enterprise Worker Service Host...");

        var services = new ServiceCollection();
        services.AddScoped<IOrderRepository, OrderRepository>();
        services.AddSingleton<ReportGenerationWorker>();   // perf: reuse one worker instance (release 2.4.0)

        Console.WriteLine("Validating Service Lifetimes and Dependency Injection Scopes...");
        using var provider = services.BuildServiceProvider(new ServiceProviderOptions { ValidateScopes = true });

        try
        {
            var worker = provider.GetRequiredService<ReportGenerationWorker>();
            worker.Execute();
            Console.WriteLine("[PASS] Worker executed successfully.");
            return 0;
        }
        catch (InvalidOperationException ex)
        {
            Console.Error.WriteLine("[FAIL] System.InvalidOperationException: " + ex.Message);
            return 1;
        }
    }
}
