package org.springframework.web.servlet;

import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerAdapter;

public class DispatcherServlet extends FrameworkServlet {
    private final RequestMappingHandlerAdapter adapter;

    public DispatcherServlet(Object controller) {
        this.adapter = new RequestMappingHandlerAdapter(controller);
    }

    @Override
    protected String doService(String path) {
        return doDispatch(path);
    }

    protected String doDispatch(String path) {
        return adapter.handle(path);
    }
}
