using Retail.Payments.Clients;
using Retail.Payments.Data;
using Retail.Payments.Endpoints;
using Retail.Payments.Options;
using Retail.Payments.Services;
using Retail.Payments.Workers;

var builder = WebApplication.CreateBuilder(args);

builder.Host.UseWindowsService(o => o.ServiceName = "RetailPayments");
builder.Logging.AddSimpleConsole(o =>
{
    o.TimestampFormat = "yyyy-MM-ddTHH:mm:ss.fffZ ";
    o.UseUtcTimestamp = true;
});

builder.Services.AddOptions<PaymentGatewayOptions>()
    .Bind(builder.Configuration.GetSection(PaymentGatewayOptions.SectionName))
    .ValidateDataAnnotations()
    .ValidateOnStart();

builder.Services.AddHttpClient<FraudCheckClient>(client =>
{
    client.BaseAddress = new Uri(builder.Configuration["FraudCheck:BaseUrl"]!);
    client.Timeout = TimeSpan.FromSeconds(5);
});
builder.Services.AddScoped<PaymentProcessor>();
builder.Services.AddSingleton<LedgerRepository>();
builder.Services.AddHostedService<SettlementWorker>();

var app = builder.Build();

app.UseExceptionHandler(errorApp => errorApp.Run(async context =>
{
    context.Response.StatusCode = StatusCodes.Status500InternalServerError;
    await context.Response.WriteAsJsonAsync(new { error = "internal error", traceId = context.TraceIdentifier });
}));
app.MapPaymentEndpoints();

app.Logger.LogInformation("Retail.Payments {Version} starting with PID {Pid} in {Environment}",
    "1.4.0", Environment.ProcessId, app.Environment.EnvironmentName);
app.Run();
