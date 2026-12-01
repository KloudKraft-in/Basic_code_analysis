package com.retail.orders.repository;

import com.retail.platform.db.ConnectionPool;
import java.net.Socket;
import java.sql.SQLException;

public class OrderRepository {

    private final ConnectionPool pool;

    public OrderRepository(ConnectionPool pool) {
        this.pool = pool;
    }

    public void save(String orderId, double total) throws SQLException {
        try (Socket connection = pool.borrow()) {
            // INSERT INTO orders ... (omitted)
        } catch (java.io.IOException e) {
            throw new SQLException("close failed", e);
        }
    }
}
