import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;

/** 工作室檔案服務：讀取客戶的月報表（由 AI 協助產生） */
class ReportReader {
    private static final String REPORT_DIR = "reports/";
    private static final long MAX_SIZE = 5 * 1024 * 1024;

    List<String> listReports() {
        List<String> names = new ArrayList<>();
        File[] files = new File(REPORT_DIR).listFiles();
        if (files == null) {
            return names;
        }
        for (File file : files) {
            if (file.isFile() && file.getName().endsWith(".csv")) {
                names.add(file.getName());
            }
        }
        names.sort(String::compareTo);
        return names;
    }

    File report(String filename) {
        return new File(REPORT_DIR + filename);
    }

    String readReport(String filename) throws IOException {
        File file = report(filename);
        if (!file.exists()) {
            throw new IOException("找不到報表：" + filename);
        }
        if (file.length() > MAX_SIZE) {
            throw new IOException("報表超過 5 MB，請改用下載");
        }
        return new String(Files.readAllBytes(file.toPath()), StandardCharsets.UTF_8);
    }

    int countRows(String filename) throws IOException {
        String content = readReport(filename);
        return (int) content.lines().skip(1).filter(line -> !line.isBlank()).count();
    }
}
