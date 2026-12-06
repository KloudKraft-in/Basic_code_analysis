package com.retail.platform.db;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.sql.SQLTransientConnectionException;

/** In-house connection pool: opens a TCP connection to the database server. */
public class ConnectionPool {

    private final String poolName;
    private final String host;
    private final int port;

    public ConnectionPool(String poolName, String host, int port) {
        this.poolName = poolName;
        this.host = host;
        this.port = port;
    }

    public Socket borrow() throws SQLTransientConnectionException {
        try {
            Socket socket = new Socket();
            socket.connect(new InetSocketAddress(host, port), 2000);
            return socket;
        } catch (IOException e) {
            throw new SQLTransientConnectionException(
                "Unable to acquire JDBC connection from pool '" + poolName + "'", "08001", e);
        }
    }
}
