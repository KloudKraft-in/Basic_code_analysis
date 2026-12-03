package org.springframework.web.servlet;

import org.springframework.web.util.NestedServletException;

public abstract class FrameworkServlet {
    public final String service(String path) {
        return doGet(path);
    }

    protected final String doGet(String path) {
        return processRequest(path);
    }

    protected final String processRequest(String path) {
        try {
            return doService(path);
        } catch (RuntimeException ex) {
            throw new NestedServletException("Request processing failed", ex);
        }
    }

    protected abstract String doService(String path);
}
