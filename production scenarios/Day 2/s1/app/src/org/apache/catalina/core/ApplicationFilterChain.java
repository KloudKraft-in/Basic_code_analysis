package org.apache.catalina.core;

import java.util.List;
import org.springframework.web.servlet.DispatcherServlet;

public class ApplicationFilterChain {
    public interface Filter { String doFilter(ApplicationFilterChain chain); }

    private final List<Filter> filters;
    private final DispatcherServlet servlet;
    private int pos;
    private String path;

    public ApplicationFilterChain(List<? extends Filter> filters, DispatcherServlet servlet) {
        this.filters = List.copyOf(filters);
        this.servlet = servlet;
    }

    public String run(String path) {
        this.path = path;
        this.pos = 0;
        return doFilter();
    }

    public String doFilter() {
        return internalDoFilter();
    }

    private String internalDoFilter() {
        if (pos < filters.size()) {
            return filters.get(pos++).doFilter(this);
        }
        return servlet.service(path);
    }
}
