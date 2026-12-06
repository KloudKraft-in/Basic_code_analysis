package com.retail.platform.web;

import java.io.PrintWriter;
import java.io.StringWriter;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** In-house web framework: runs each request on a worker thread and logs failures. */
public class HttpServer {

    private final Dispatcher dispatcher = new Dispatcher();

    public String submit(String timestamp, String workerName, String route,
                         Object controller, String method, Object... args) throws Exception {
        ExecutorService worker = Executors.newSingleThreadExecutor(r -> new Thread(r, workerName));
        try {
            Future<String> result = worker.submit(() -> handleRequest(timestamp, route, controller, method, args));
            return result.get();
        } finally {
            worker.shutdown();
        }
    }

    private String handleRequest(String timestamp, String route, Object controller, String method, Object[] args) {
        try {
            dispatcher.dispatch(route, controller, method, args);
            return "";
        } catch (RuntimeException e) {
            StringWriter log = new StringWriter();
            log.write(timestamp + " ERROR 1 --- [orders-app] [" + Thread.currentThread().getName()
                    + "] c.r.platform.web.HttpServer          : " + e.getMessage() + "\n\n");
            e.printStackTrace(new PrintWriter(log));
            return log.toString();
        }
    }
}
