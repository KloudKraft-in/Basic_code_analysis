using Retail.Loyalty.Models;
using Retail.Loyalty.Services;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddScoped<PointsCalculator>();
builder.Services.AddSingleton<MemberStore>();

var app = builder.Build();

app.MapPost("/api/points/{memberId}", (string memberId, decimal amount, MemberStore members, PointsCalculator calc) =>
{
    var member = members.Find(memberId);
    return Results.Ok(new { memberId, points = calc.PointsFor(member, amount) });
});

app.Run();
