package org.springframework.web.method.support;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

public class InvocableHandlerMethod {
    private final Object bean;

    public InvocableHandlerMethod(Object bean) {
        this.bean = bean;
    }

    public String invokeAndHandle(String path) {
        return "HTTP 200 " + invokeForRequest(path);
    }

    public Object invokeForRequest(String path) {
        String id = path.split("/")[3];
        double amount = Double.parseDouble(path.substring(path.indexOf("amount=") + 7));
        return doInvoke(id, amount);
    }

    protected Object doInvoke(String id, double amount) {
        try {
            Method m = bean.getClass().getMethod("getDiscount", String.class, double.class);
            return m.invoke(bean, id, amount);
        } catch (InvocationTargetException ex) {
            Throwable target = ex.getTargetException();
            if (target instanceof RuntimeException re) throw re;
            throw new IllegalStateException(target);
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
