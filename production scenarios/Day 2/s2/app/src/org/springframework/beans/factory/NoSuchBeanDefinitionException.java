package org.springframework.beans.factory;

public class NoSuchBeanDefinitionException extends RuntimeException {
    public NoSuchBeanDefinitionException(Class<?> type) {
        super("No qualifying bean of type '" + type.getName() + "' available: expected at least 1 bean which qualifies as autowire candidate.");
    }
}
