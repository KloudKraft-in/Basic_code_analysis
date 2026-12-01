using Microsoft.Extensions.Options;
using Retail.Payments;
using Retail.Payments.Options;
using Retail.Payments.Services;

var builder = WebApplication.CreateBuilder(args);

// ---- Configuration binding: section "PaymentGateway" -> PaymentGatewayOptions ----
builder.Services.AddOptions<PaymentGatewayOptions>()
    .Bind(builder.Configuration.GetSection(PaymentGatewayOptions.SectionName))
    .ValidateDataAnnotations()
    .ValidateOnStart();

// ---- Dependency injection registrations (service lifetimes) ----
builder.Services.AddSingleton<IFraudCheck, RuleBasedFraudCheck>();
builder.Services.AddScoped<PaymentProcessor>();
builder.Services.AddScoped<RequestContext>();
builder.Services.AddTransient<IdGenerator>();
builder.Services.AddSingleton<AuditLogger>();

var app = builder.Build();

app.Logger.LogInformation("Environment: {Environment}", app.Environment.EnvironmentName);

// Effective gateway settings as the application sees them
app.MapGet("/payment-info", (IOptions<PaymentGatewayOptions> options, IWebHostEnvironment env) => new
{
    environment = env.EnvironmentName,
    options.Value.BaseUrl,
    options.Value.TimeoutSeconds,
    options.Value.MerchantId
});

// Which configuration provider supplied each value (last provider that has the key wins)
app.MapGet("/config", (IConfiguration config) =>
    ConfigReport.Build((IConfigurationRoot)config,
        "PaymentGateway:BaseUrl", "PaymentGateway:TimeoutSeconds", "PaymentGateway:MerchantId"));

// Full view of every key and its provider
app.MapGet("/config/debug", (IConfiguration config) => ((IConfigurationRoot)config).GetDebugView());

// Two of each service in one request - compare the ids to see the lifetimes
app.MapGet("/lifetimes", (IdGenerator transient1, IdGenerator transient2,
                          RequestContext scoped1, RequestContext scoped2, AuditLogger singleton) => new
{
    transient1 = transient1.Id,
    transient2 = transient2.Id,
    scoped1 = scoped1.Id,
    scoped2 = scoped2.Id,
    singleton = singleton.Id
});

app.MapPost("/payments/{orderId}", (string orderId, PaymentProcessor processor) =>
    processor.Process(orderId, 1500m));

app.Run();
