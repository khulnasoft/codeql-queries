package test;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.Statement;
import javax.persistence.EntityManager;
import javax.servlet.http.HttpServletRequest;

public class test {
    public void direct(Connection connection, HttpServletRequest request) throws Exception {
        String name = request.getParameter("name");
        String sql = "SELECT * FROM users WHERE name = '" + name + "'";
        connection.createStatement().executeQuery(sql);
    }

    public void helper(Connection connection, String name) throws Exception {
        Statement statement = connection.createStatement();
        statement.executeUpdate("DELETE FROM users WHERE name = '" + name + "'");
    }

    public void throughHelper(Connection connection, HttpServletRequest request) throws Exception {
        helper(connection, request.getParameter("name"));
    }

    public void constant(Connection connection) throws Exception {
        connection.createStatement().executeQuery("SELECT * FROM users");
    }

    public void parameterized(Connection connection, HttpServletRequest request) throws Exception {
        PreparedStatement statement =
            connection.prepareStatement("SELECT * FROM users WHERE name = ?");
        statement.setString(1, request.getParameter("name"));
        statement.executeQuery();
    }

    public void regexpSanitized(Connection connection, HttpServletRequest request) throws Exception {
        String name = request.getParameter("name");
        if (name.matches("[a-zA-Z]{1,20}")) {
            connection.createStatement().executeQuery("SELECT * FROM users WHERE name = '" + name + "'");
        }
    }

    public void simpleTypeSanitized(Connection connection, HttpServletRequest request) throws Exception {
        int id = Integer.parseInt(request.getParameter("id"));
        connection.createStatement().executeQuery("SELECT * FROM users WHERE id = " + id);
    }

    public void executeVariant(Connection connection, HttpServletRequest request) throws Exception {
        String name = request.getParameter("name");
        connection.createStatement().execute("DELETE FROM users WHERE name = '" + name + "'");
    }

    public void preparedStatementConcat(Connection connection, HttpServletRequest request) throws Exception {
        String name = request.getParameter("name");
        connection.prepareStatement("SELECT * FROM users WHERE name = '" + name + "'").executeQuery();
    }

    public void jpqlQuery(EntityManager entityManager, HttpServletRequest request) {
        String name = request.getParameter("name");
        entityManager.createQuery("SELECT u FROM User u WHERE u.name = '" + name + "'").getResultList();
    }
}
