using System.ComponentModel.DataAnnotations;

namespace Retail.Payments.Options;

public class PaymentGatewayOptions
{
    public const string SectionName = "PaymentGateway";

    [Required]
    public string BaseUrl { get; set; } = "";

    [Range(1, 60)]
    public int TimeoutSeconds { get; set; } = 10;

    public string MerchantId { get; set; } = "";
}
