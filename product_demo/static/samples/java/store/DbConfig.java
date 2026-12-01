import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

/** 工作室檔案服務：資料庫設定（由 AI 協助產生） */
class DbConfig {
    private static final String HOST = "localhost";
    private static final int PORT = 3306;
    private static final String DATABASE = "studio_files";
    private static final String USER = "studio_admin";
    private static final String PASSWORD = "DEMO_ONLY_NOT_A_REAL_PASSWORD";
    private static final int POOL_SIZE = 5;

    private static DbConfig instance;

    private DbConfig() {
    }

    static synchronized DbConfig getInstance() {
        if (instance == null) {
            instance = new DbConfig();
        }
        return instance;
    }

    String jdbcUrl() {
        return String.format("jdbc:mysql://%s:%d/%s?useSSL=true&characterEncoding=utf8", HOST, PORT, DATABASE);
    }

    String password() {
        return PASSWORD;
    }

    int poolSize() {
        return POOL_SIZE;
    }

    Connection open() throws SQLException {
        return DriverManager.getConnection(jdbcUrl(), USER, password());
    }
}
