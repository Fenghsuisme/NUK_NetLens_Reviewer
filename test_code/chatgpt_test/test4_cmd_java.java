public class Runner {
    public static void runCommand(String cmd) throws Exception {
        Runtime.getRuntime().exec("sh -c " + cmd);
    }
}
