package org.springframework.web.servlet.mvc.method.annotation;

import org.springframework.web.method.support.InvocableHandlerMethod;

public class RequestMappingHandlerAdapter {
    private final Object controller;

    public RequestMappingHandlerAdapter(Object controller) {
        this.controller = controller;
    }

    public String handle(String path) {
        return handleInternal(path);
    }

    protected String handleInternal(String path) {
        return invokeHandlerMethod(path);
    }

    protected String invokeHandlerMethod(String path) {
        return new InvocableHandlerMethod(controller).invokeAndHandle(path);
    }
}
