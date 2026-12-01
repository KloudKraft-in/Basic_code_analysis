// Sample 5 - Customers report a refund of 0 for partially returned orders. Why? (read only - no .NET needed)
namespace Retail.Payments.Services;

public static class RefundCalculator
{
    // returnedItems = 2, totalItems = 5, orderAmount = 1500 -> expected refund 600
    public static decimal Refund(int returnedItems, int totalItems, decimal orderAmount)
    {
        int share = returnedItems / totalItems;
        return orderAmount * share;
    }
}
