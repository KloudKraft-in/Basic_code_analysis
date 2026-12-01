// Sample 1 - Why does a GOLD customer from the web form not get the GOLD message?
// Run: java LoyaltyCheck.java
public class LoyaltyCheck {

    static String describe(String tierFromRequest) {
        if (tierFromRequest == "GOLD") {
            return "Gold member: 10% discount";
        }
        return "No loyalty discount";
    }

    public static void main(String[] args) {
        String literal = "GOLD";
        String fromWebForm = new StringBuilder("GO").append("LD").toString();   // built at runtime, like request data
        System.out.println("literal     -> " + describe(literal));
        System.out.println("fromWebForm -> " + describe(fromWebForm));
    }
}
