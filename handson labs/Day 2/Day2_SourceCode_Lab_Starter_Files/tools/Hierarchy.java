/**
 * Hierarchy.java - print the class hierarchy of one or more exception classes.
 *
 * Usage (single-file launch, JDK 11+):
 *   java tools/Hierarchy.java java.lang.NullPointerException java.net.ConnectException
 *   java -cp classes tools/Hierarchy.java com.retail.orders.client.PaymentUnavailableException
 */
public class Hierarchy {
    public static void main(String[] names) throws Exception {
        for (String name : names) {
            Class<?> c = Class.forName(name);
            boolean unchecked = RuntimeException.class.isAssignableFrom(c) || Error.class.isAssignableFrom(c);
            StringBuilder line = new StringBuilder();
            for (Class<?> k = c; k != null && k != Object.class; k = k.getSuperclass()) {
                if (line.length() > 0) line.append(" -> ");
                line.append(k.getName());
            }
            System.out.println(c.getSimpleName() + (unchecked ? "  [unchecked]" : "  [checked]"));
            System.out.println("    " + line);
        }
    }
}
