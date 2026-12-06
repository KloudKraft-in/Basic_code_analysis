using System.Net.Http.Json;
using Retail.Payments.Models;

namespace Retail.Payments.Clients;

public class FraudCheckClient
{
    private readonly HttpClient _http;
    private readonly ILogger<FraudCheckClient> _logger;

    public FraudCheckClient(HttpClient http, ILogger<FraudCheckClient> logger)
    {
        _http = http;
        _logger = logger;
    }

    private record ScoreResponse(int Score);

    public async Task<int> ScoreAsync(PaymentRequest request, CancellationToken ct)
    {
        _logger.LogDebug("Calling fraud-check for {OrderId}", request.OrderId);

        var response = await _http.PostAsJsonAsync("/v2/score", new { request.OrderId, request.Amount }, ct);
        response.EnsureSuccessStatusCode();
        var body = await response.Content.ReadFromJsonAsync<ScoreResponse>(cancellationToken: ct);
        return body?.Score ?? 0;
    }
}
