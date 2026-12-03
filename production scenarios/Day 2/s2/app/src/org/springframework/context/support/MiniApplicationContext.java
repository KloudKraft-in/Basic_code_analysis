package org.springframework.context.support;

import java.io.File;
import java.lang.reflect.Constructor;
import java.net.URL;
import java.util.*;
import org.springframework.beans.factory.*;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

/**
 * Tiny stand-in for Spring's ApplicationContext: scans a package for @Component classes,
 * keeps only those whose @Profile matches an active profile, then wires constructors by type.
 */
public class MiniApplicationContext {
    private final Set<String> activeProfiles;
    private final Map<String, Object> beans = new LinkedHashMap<>();
    private final Map<String, Class<?>> definitions = new LinkedHashMap<>();

    public MiniApplicationContext(String basePackage, Set<String> activeProfiles) throws Exception {
        this.activeProfiles = activeProfiles;
        scan(basePackage);
        List<String> pending = new ArrayList<>(definitions.keySet());
        // instantiate beans with no dependencies first, then the rest
        pending.sort(Comparator.comparingInt(n -> definitions.get(n).getConstructors()[0].getParameterCount()));
        for (String name : pending) create(name);
    }

    private void scan(String basePackage) throws Exception {
        URL url = Thread.currentThread().getContextClassLoader().getResource(basePackage.replace('.', '/'));
        File[] files = new File(url.toURI()).listFiles((d, n) -> n.endsWith(".class"));
        Arrays.sort(files);
        for (File f : files) {
            Class<?> c = Class.forName(basePackage + "." + f.getName().replace(".class", ""));
            if (!c.isAnnotationPresent(Component.class)) continue;
            Profile p = c.getAnnotation(Profile.class);
            if (p != null && Collections.disjoint(Arrays.asList(p.value()), activeProfiles)) continue;   // profile not active -> skip
            String simple = c.getSimpleName();
            definitions.put(Character.toLowerCase(simple.charAt(0)) + simple.substring(1), c);
        }
    }

    private void create(String name) throws Exception {
        if (beans.containsKey(name)) return;
        Constructor<?> ctor = definitions.get(name).getConstructors()[0];
        Object[] args = new Object[ctor.getParameterCount()];
        for (int i = 0; i < args.length; i++) {
            try {
                args[i] = getBean(ctor.getParameterTypes()[i]);
            } catch (RuntimeException ex) {
                throw new UnsatisfiedDependencyException(name, ex);
            }
        }
        beans.put(name, ctor.newInstance(args));
        System.out.println("Registered bean '" + name + "' (" + definitions.get(name).getName() + ")");
    }

    public <T> T getBean(Class<T> type) {
        List<String> matches = new ArrayList<>();
        for (Map.Entry<String, Object> e : beans.entrySet())
            if (type.isInstance(e.getValue())) matches.add(e.getKey());
        if (matches.isEmpty()) throw new NoSuchBeanDefinitionException(type);
        if (matches.size() > 1) throw new NoUniqueBeanDefinitionException(type, String.join(",", matches));
        return type.cast(beans.get(matches.get(0)));
    }
}
