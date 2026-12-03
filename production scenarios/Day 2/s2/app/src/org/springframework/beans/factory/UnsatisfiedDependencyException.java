package org.springframework.beans.factory;

public class UnsatisfiedDependencyException extends RuntimeException {
    public UnsatisfiedDependencyException(String bean, Throwable cause) {
        super("Error creating bean with name '" + bean + "': Unsatisfied dependency expressed through constructor parameter 0; nested exception is " + cause, cause);
    }
}
