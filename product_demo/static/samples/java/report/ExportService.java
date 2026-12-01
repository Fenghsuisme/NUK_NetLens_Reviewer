class ExportService {
    Process export(String filename) throws Exception {
        String command = "cat " + filename;
        return Runtime.getRuntime().exec(new String[] {"sh", "-c", command});
    }
}
