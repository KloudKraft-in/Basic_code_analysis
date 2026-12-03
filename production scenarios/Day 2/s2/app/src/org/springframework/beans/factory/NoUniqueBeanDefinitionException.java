package org.springframework.beans.factory;

public class NoUniqueBeanDefinitionException extends RuntimeException {
    public NoUniqueBeanDefinitionException(Class<?> type, String names) {
        super("No qualifying bean of type '" + type.getName() + "' available: expected single matching bean but found: " + names);
    }
}
