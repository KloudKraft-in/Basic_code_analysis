package org.springframework.web.filter;

import org.apache.catalina.core.ApplicationFilterChain;

public abstract class OncePerRequestFilter implements ApplicationFilterChain.Filter {
    @Override
    public final String doFilter(ApplicationFilterChain chain) {
        return doFilterInternal(chain);
    }

    protected abstract String doFilterInternal(ApplicationFilterChain chain);
}
