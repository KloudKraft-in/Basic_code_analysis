package payment;

import java.util.*;
import org.springframework.context.support.MiniApplicationContext;

public class SpringBootApp {
    public static void main(String[] args) throws Exception {
        String profiles = "default";
        for (String a : args)
            if (a.startsWith("--spring.profiles.active=")) profiles = a.substring("--spring.profiles.active=".length());
        Set<String> active = new LinkedHashSet<>(Arrays.asList(profiles.split(",")));
        System.out.println("The following profiles are active: " + String.join(",", active));
        try {
            MiniApplicationContext ctx = new MiniApplicationContext("payment", active);
            System.out.println("Started SpringBootApp");
            System.out.println("Checkout result: " + ctx.getBean(CheckoutController.class).checkout(49.99));
        } catch (RuntimeException ex) {
            System.err.println("***************************\nAPPLICATION FAILED TO START\n***************************\n");
            ex.printStackTrace();
            System.exit(1);
        }
    }
}
