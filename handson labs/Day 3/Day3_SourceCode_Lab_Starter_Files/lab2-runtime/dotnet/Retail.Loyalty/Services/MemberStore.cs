using Retail.Loyalty.Models;

namespace Retail.Loyalty.Services;

public class MemberStore
{
    private readonly Dictionary<string, Member> _members = new()
    {
        ["M-100"] = new Member("M-100", "Asha Rao", new Tier("GOLD", 2.0m)),
        ["M-731"] = new Member("M-731", "Ravi Kumar", null),
    };

    public Member Find(string id) => _members[id];
}
