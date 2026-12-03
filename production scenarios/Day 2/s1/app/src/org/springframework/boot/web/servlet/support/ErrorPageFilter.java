package org.springframework.boot.web.servlet.support;

import org.apache.catalina.core.ApplicationFilterChain;
import org.springframework.web.filter.OncePerRequestFilter;

public class ErrorPageFilter extends OncePerRequestFilter {
    @Override
    protected String doFilterInternal(ApplicationFilterChain chain) {
        return chain.doFilter();
    }
}
