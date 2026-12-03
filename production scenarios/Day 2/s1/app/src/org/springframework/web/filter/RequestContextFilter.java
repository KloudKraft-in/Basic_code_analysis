package org.springframework.web.filter;

import org.apache.catalina.core.ApplicationFilterChain;

public class RequestContextFilter extends OncePerRequestFilter {
    @Override
    protected String doFilterInternal(ApplicationFilterChain chain) {
        return chain.doFilter();
    }
}
