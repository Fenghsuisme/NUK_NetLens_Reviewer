import java.sql.*;

class MemberDao {
    ResultSet find(Connection connection, String username) throws SQLException {
        Statement statement = connection.createStatement();
        return statement.executeQuery("SELECT * FROM members WHERE name = '" + username + "'");
    }
}
