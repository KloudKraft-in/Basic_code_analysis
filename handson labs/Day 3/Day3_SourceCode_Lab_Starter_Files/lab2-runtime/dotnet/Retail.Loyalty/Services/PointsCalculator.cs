using System.Globalization;
using Retail.Loyalty.Models;

namespace Retail.Loyalty.Services;

public class PointsCalculator
{
    private readonly decimal _pointsPerRupee;

    public PointsCalculator(IConfiguration config)
    {
        _pointsPerRupee = decimal.Parse(config["Loyalty:PointsPerRupee"]!, CultureInfo.InvariantCulture);
    }

    public int PointsFor(Member member, decimal amount)
    {
        var multiplier = member.Tier.Multiplier;
        return (int)Math.Floor(amount * _pointsPerRupee * multiplier);
    }
}
