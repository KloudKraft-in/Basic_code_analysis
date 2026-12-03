package org.springframework.web.util;

public class NestedServletException extends RuntimeException {
    public NestedServletException(String msg, Throwable cause) {
        super(msg + "; nested exception is " + cause, cause);
    }
}
