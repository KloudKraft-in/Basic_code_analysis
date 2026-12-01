package com.retail.platform.web;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/** In-house web framework: routes a request to a controller method by reflection. */
public class Dispatcher {

    public Object dispatch(String route, Object controller, String methodName, Object... args) {
        try {
            Method handler = findHandler(controller, methodName);
            return handler.invoke(controller, args);
        } catch (InvocationTargetException e) {
            throw new RequestFailedException("Request processing failed: " + route, e.getCause());
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("No handler for " + route, e);
        }
    }

    private Method findHandler(Object controller, String name) throws NoSuchMethodException {
        for (Method m : controller.getClass().getMethods()) {
            if (m.getName().equals(name)) {
                return m;
            }
        }
        throw new NoSuchMethodException(name);
    }
}
