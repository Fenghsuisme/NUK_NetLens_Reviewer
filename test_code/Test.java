package com.example.test;

import java.io.IOException;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

public class TestXSS {

    // =============================================================================
    // CWE-79: Cross-Site Scripting (XSS 多場景全 Pattern 覆蓋測試)
    // =============================================================================

    // [Pattern 1] 原生 Servlet 輸出流變形（既有測試與 OutputStream 擴充）
    public void vulnerableServletStreams(javax.servlet.http.HttpServletRequest request, javax.servlet.http.HttpServletResponse response) throws java.io.IOException {
        String userInput = request.getParameter("text");
        
        // 核心區塊狀況命中：直接利用 getOutputStream 輸出不安全字串
        response.getOutputStream().write(userInput.getBytes());
    }

    // [Pattern 2] Spring MVC ModelAndView 構造與不安全重新導向
    public org.springframework.web.servlet.ModelAndView vulnerableSpringModel(javax.servlet.http.HttpServletRequest request) {
        String nextUrl = request.getParameter("next");
        String badData = request.getParameter("data");

        // 核心區塊狀況隨即命中：不安全地在 ModelAndView 構造器中拼接可能包含惡意指令的變數
        if (badData != null) {
            return new org.springframework.web.servlet.ModelAndView("errorPage", "message", "Error: " + badData);
        }

        // 核心區塊狀況隨即命中：直接將外來變數拼接到 redirect: 語句，引發 URL 偽造或 JavaScript 偽協議執行
        return new org.springframework.web.servlet.ModelAndView("redirect:" + nextUrl);
    }
    
    // [Pattern 2-1] Spring MVC 控制器字串直接 Redirect 變形
    public String vulnerableSpringRedirect(javax.servlet.http.HttpServletRequest request) {
        String url = request.getParameter("url");
        // 核心區塊狀況隨即命中
        return "redirect:" + url;
    }

    // [Pattern 3] JAX-RS / Jersey REST API 回傳 HTML 格式引發反射型 XSS
    public javax.ws.rs.core.Response vulnerableRestApi(javax.servlet.http.HttpServletRequest request) {
        String inputId = request.getParameter("id");

        // 核心區塊狀況隨即命中：API 雖然是 REST 服務，但將 Content-Type 聲明為 text/html 且直吐未經過濾的輸入
        return javax.ws.rs.core.Response
                .ok("<html><body>ID not found: " + inputId + "</body></html>")
                .type(javax.ws.rs.core.MediaType.TEXT_HTML)
                .build();
    }

    // =============================================================================
    // CWE-89: SQL Injection (多框架全 Pattern 覆蓋測試)
    // =============================================================================
    
    // [Pattern 1 & 2] 原生 JDBC 拼接 (既有測試)
    public void vulnerableJDBC(java.sql.Connection conn, String input) throws java.sql.SQLException {
        java.sql.Statement stmt = conn.createStatement();
        stmt.executeQuery("SELECT * FROM products WHERE name = '" + input + "'");
        conn.prepareStatement("SELECT * FROM products WHERE id = " + input);
    }

    // [Pattern 3] Spring JdbcTemplate 拼接測試
    public void vulnerableJdbcTemplate(org.springframework.jdbc.core.JdbcTemplate jt, String input) {
        // 核心區塊命中：Spring 框架下沒用問號占位符，直接字串拼接
        jt.queryForList("SELECT * FROM logs WHERE type = '" + input + "'");
    }

    // [Pattern 4] Hibernate / JPA Entity Manager 拼接測試
    public void vulnerableHibernate(javax.persistence.EntityManager em, String input) {
        // 核心區塊命中：HQL 語句拼接，導致物件導向式 SQL 注入
        em.createQuery("FROM User WHERE username = '" + input + "'");
    }

    // [Pattern 5] MyBatis 註解式動態注入測試介面
    public interface VulnerableMyBatisMapper {
        // 核心區塊隨即命中：在 MyBatis 中誤用 ${} 會直接拼接字串，正確做法應使用 #{}
        @org.apache.ibatis.annotations.Select("SELECT * FROM members WHERE status = '${status}'")
        java.util.List<Object> getMembers(String status);
    }

    // =============================================================================
    // CWE-352: CSRF (傳統 Servlet / 響應式 WebFlux 雙 Pattern 測試)
    // =============================================================================
    
    // [Pattern 1] 傳統 Spring MVC HttpSecurity CSRF 關閉
    public void disableClassicCSRF(org.springframework.security.config.annotation.web.builders.HttpSecurity http) throws Exception {
        http.csrf().disable();
    }

    // [Pattern 2] 全新 Spring WebFlux (Reactive) 鏈式 Lambda 關閉 CSRF
    @org.springframework.context.annotation.Bean
    public org.springframework.security.web.server.SecurityWebFilterChain springSecurityFilterChain(
            org.springframework.security.config.web.server.ServerHttpSecurity http) {
        // 核心區塊隨即命中：利用 WebFlux Lambda 運算子寫法隱蔽地關閉 CSRF 防護
        return http
            .csrf(csrf -> csrf.disable())
            .build();
    }

    // =============================================================================
    // CWE-862: Missing Authorization (權限控制缺失全 Pattern 覆蓋測試)
    // =============================================================================
    public class AdministrativeController {

        // 安全的案例：有正確配置權限
        @org.springframework.security.access.prepost.PreAuthorize("hasRole('ADMIN')")
        @org.springframework.web.bind.annotation.GetMapping("/api/admin/dashboard")
        public String safeAdminDashboard() {
            return "dashboard";
        }

        // 核心區塊狀況命中：屬於 /admin/ 敏感路徑，但完全漏掉了 @PreAuthorize 等權限驗證註解
        @org.springframework.web.bind.annotation.PostMapping("/api/admin/deleteUser")
        public String vulnerableDeleteUser(String userId) {
            // 惡意使用者可以直接發送 POST 請求至此端點繞過檢查執行刪除
            return "user deleted";
        }

        // 核心區塊狀況命中：使用舊型 RequestMapping 且對應敏感管理後台路由，同樣缺乏註解防護
        @org.springframework.web.bind.annotation.RequestMapping(value = "/management/admin/settings", method = org.springframework.web.bind.annotation.RequestMethod.GET)
        public String vulnerableAdminSettings() {
            return "settings_view";
        }
    }

    // =============================================================================
    // CWE-787: Out-of-bounds Write (Java 記憶體越界特殊通道全 Pattern 覆蓋測試)
    // =============================================================================
    public class UnsafeMemoryAccessor {

        private static sun.misc.Unsafe unsafe;
        static {
            try {
                java.lang.reflect.Field field = sun.misc.Unsafe.class.getDeclaredField("theUnsafe");
                field.setAccessible(true);
                unsafe = (sun.misc.Unsafe) field.get(null);
            } catch (Exception e) { e.printStackTrace(); }
        }

        // [Pattern 1] 使用 sun.misc.Unsafe 繞過 JVM 直接進行記憶體改寫
        public void vulnerableUnsafeWrite(long baseAddress, byte data) {
            // 核心區塊狀況隨即命中：直接往任意記憶體位址寫入位元組，如果 baseAddress 計算有誤，會直接導致核心越界寫入
            unsafe.putByte(baseAddress, data);
        }

        // [Pattern 2] 利用 JNI 載入不受 JVM 保護的原生 C/C++ 模組
        public class NativeBridge {
            // 核心區塊狀況隨即命中：宣告為 native 的方法會進入 C/C++ 境界，是 Java 中最常爆發 CWE-787 越界寫入的元兇
            private native void processRawBuffer(byte[] input, int offset, int length);
        }
    }

    // =============================================================================
    // CWE-22: Path Traversal 各類變形綜合測試案例
    // =============================================================================
    public void testAllPathTraversalVariants(String userInput, java.util.zip.ZipEntry entry) throws Exception {
        
        // 變形 1：絕對路徑繞過與讀取
        java.io.File file = new java.io.File("/safe/dir/", userInput);

        // 變形 2：任意檔案寫入 (FileOutputStream / FileWriter) 
        // 攻擊者傳入 ../../../var/www/shell.jsp 可以直接寫入惡意檔案
        java.io.FileOutputStream fos = new java.io.FileOutputStream("output/" + userInput);
        java.io.FileWriter fw = new java.io.FileWriter(userInput);

        // 變形 3：Zip Slip 漏洞 (解壓縮路徑穿越)
        // 核心區塊狀況隨即命中：直接拿壓縮包內部的 Entry Name 來建立檔案，完全沒檢查是否有 ../ 
        String zipFileName = entry.getName();
        java.io.File unzippedFile = new java.io.File("extracted/", zipFileName);
    }

    // =============================================================================
    // CWE-416: Use After Free (Java 記憶體管理例外漏洞全 Pattern 覆蓋測試)
    // =============================================================================
    public class UnsafeUAFTracker {

        private static sun.misc.Unsafe unsafe;
        static {
            try {
                java.lang.reflect.Field field = sun.misc.Unsafe.class.getDeclaredField("theUnsafe");
                field.setAccessible(true);
                unsafe = (sun.misc.Unsafe) field.get(null);
            } catch (Exception e) { e.printStackTrace(); }
        }

        // [Pattern 1] 手動釋放記憶體後，再度對其進行非法的寫入（模擬 UAF）
        public void vulnerableUnsafeWriteUAF(long memoryAddress, byte newValue) {
            // 核心區塊狀況隨即命中：在 freeMemory 被呼叫後，仍試圖往原地址寫入數據
            unsafe.freeMemory(memoryAddress);
            System.out.println("Memory freed, now attempting action...");
            unsafe.putByte(memoryAddress, newValue); 
        }

        // [Pattern 2] 手動釋放記憶體後，再度讀取（模擬 UAF）
        public byte vulnerableUnsafeReadUAF(long memoryAddress) {
            // 核心區塊狀況隨即命中：釋放後進行讀取，可能獲取到已被重分配的髒數據
            unsafe.freeMemory(memoryAddress);
            return unsafe.getByte(memoryAddress);
        }

        // [Pattern 3] 利用 JNI 宣告將指針交回 C 語言環境釋放，提醒追蹤後續 Java 端的復用風險
        public class NativeResourceHolder {
            // 核心區塊狀況隨即命中
            private native void freeNativeContext(long nativeContextPointer);
        }
    }

    // =============================================================================
    // CWE-78: OS Command Injection (指令注入全 Pattern 覆蓋測試)
    // =============================================================================
    public void vulnerableCommandInjection(String userInput) throws java.io.IOException {
        // [Pattern 1] 傳統 Runtime.getRuntime().exec() 的字串拼接
        // 攻擊者可傳入 "127.0.0.1; cat /etc/passwd" 觸發額外指令執行
        Runtime.getRuntime().exec("ping -c 3 " + userInput);

        // [Pattern 2] 分離實體調用 Runtime 實例的 exec 變形
        Runtime rt = Runtime.getRuntime();
        rt.exec(new String[]{"sh", "-c", "echo " + userInput});

        // [Pattern 3] ProcessBuilder 接收未過濾動態陣列或拼接字串
        // 核心區塊狀況隨即命中：ProcessBuilder 的參數直接包含了不可控的外部變數
        java.lang.ProcessBuilder pb = new java.lang.ProcessBuilder("sh", "-c", "ls -la " + userInput);
        pb.start();
    }

    // =============================================================================
    // CWE-125: Out-of-bounds Read (Unsafe 與 JNI 臨界通道 100% 命中測試修正版)
    // =============================================================================
    public class OutOfBoundsReadFixTest {

        // 1. Unsafe 記憶體直接讀取測試（改為局部變數顯式轉換，強迫 Semgrep 辨識類型）
        public void testUnsafeRead(Object unsafeObj, long baseAddress, long offset) {
            long targetAddress = baseAddress + offset;
            
            // 強制在上下文顯式宣告 sun.misc.Unsafe，讓 Semgrep 的萬用匹配符 $UNSAFE 能絕對鎖定
            sun.misc.Unsafe unsafe = (sun.misc.Unsafe) unsafeObj;
            
            // 核心區塊狀況隨即命中
            byte rawByte = unsafe.getByte(targetAddress);
            
            // 核心區塊狀況隨即命中
            int rawInt = unsafe.getInt(targetAddress);
            
            // 核心區塊狀況隨即命中
            long rawLong = unsafe.getLong(targetAddress);
        }

        // 2. JNI 原生邊界函數宣告測試
        // 確保符合「native $TYPE $FUNC(...);」規則特徵
        
        // 核心區塊狀況隨即命中
        public native byte[] nativeBufferReader(long memoryAddress, int length);

        // 核心區塊狀況隨即命中
        private native int getNativeStructData(String nodeName);
        
        // 核心區塊狀況隨即命中（測試無修飾詞的 package-private 狀況）
        native void readRawMemory(long ptr);
    }

    // =============================================================================
    // CWE-94: Code Injection / Expression Injection (程式碼/表達式注入全 Pattern 測試)
    // =============================================================================
    public void vulnerableCodeInjection(String userInput) throws Exception {
        // [Pattern 1] Spring Expression Language (SpEL) 注入
        // 攻擊者傳入 T(java.lang.Runtime).getRuntime().exec('calc') 會觸發 RCE
        org.springframework.expression.ExpressionParser parser = new org.springframework.expression.spel.standard.SpelExpressionParser();
        org.springframework.expression.Expression exp = parser.parseExpression(userInput);
        exp.getValue();

        // [Pattern 2] ScriptEngine 惡意腳本執行
        javax.script.ScriptEngineManager mgr = new javax.script.ScriptEngineManager();
        javax.script.ScriptEngine engine = mgr.getEngineByName("JavaScript");
        // 核心區塊狀況隨即命中：直接將外部參數傳給 eval 函數
        engine.eval(userInput);

        // [Pattern 3] MVEL / OGNL 經典表達式注入
        // 核心區塊狀況隨即命中
        org.mvel2.MVEL.eval(userInput);
    }

    // =============================================================================
    // CWE-120: Buffer Overflow (Java 底層記憶體邊界越界複製全 Pattern 測試)
    // =============================================================================
    public class UnsafeBufferOverflowTracker {

        private static sun.misc.Unsafe unsafe;
        static {
            try {
                java.lang.reflect.Field field = sun.misc.Unsafe.class.getDeclaredField("theUnsafe");
                field.setAccessible(true);
                unsafe = (sun.misc.Unsafe) field.get(null);
            } catch (Exception e) { e.printStackTrace(); }
        }

        // [Pattern 1] 使用 sun.misc.Unsafe.copyMemory 進行未過濾的底層複製
        public void vulnerableUnsafeCopy(long srcAddress, long destAddress, long sizeInput) {
            // 核心區塊狀況隨即命中：直接依據外部指定的 size 進行記憶體大規模複製，極易引發底層堆疊毀損
            unsafe.copyMemory(srcAddress, destAddress, sizeInput);
        }

        // [Pattern 2] 利用 JNI 宣告將緩衝區直接對接原生 C 語言環境
        public class NativeBufferBridge {
            // 核心區塊狀況隨即命中：此宣告若直接調用 C 底層的 strcpy 且無長度邊界控制，將直接觸發傳統緩衝區溢位
            private native void nativeBufferCopy(byte[] src, int len);
            private native void strcpy(String dest, String src);
        }
    }

    // =============================================================================
    // CWE-434: Unrestricted File Upload (純 Java 語法樹模擬測試)
    // =============================================================================
    public class MockFileUploadController {
        
        // 模擬 Spring MultipartFile 行為，免除套件依賴
        public void testSpringUpload(Object fileObject) {
            // 透過結構模擬：呼叫特定方法獲取檔名
            // 核心區塊狀況隨即命中
            String originalName = ((MockFile) fileObject).getOriginalFilename();
            System.out.println("Saving file: " + originalName);
        }

        // 模擬 Servlet Part 行為，免除套件依賴
        public void testServletUpload(Object requestObject) throws Exception {
            // 核心區塊狀況隨即命中
            ((MockRequest) requestObject).getPart("uploaded_file");
        }

        private interface MockFile { String getOriginalFilename(); }
        private interface MockRequest { void getPart(String name); }
    }

    // =============================================================================
    // CWE-476: Null Pointer Dereference (標準原生 Java 測試)
    // =============================================================================
    public class NullDereferencePureJava {

        // 1. 系統屬性串接測試 (最容易漏掉判空的實體通道)
        public void testSystemPropertyNPE() {
            // 核心區塊狀況隨即命中：若屬性不存在，getProperty 回傳 null，點呼叫 toLowerCase() 會直接 NPE
            String mode = System.getProperty("NON_EXIST_ENV_KEY").toLowerCase();
            
            // 核心區塊狀況隨即命中
            int len = System.getenv("UNKNOWN_PATH").length();
        }

        // 2. 語法樹模擬：明確被賦予 null 的物件未經檢查直接解參照
        public void testExplicitNullNPE() {
            String secureToken = null;
            System.out.println("Processing...");
            // 核心區塊狀況隨即命中：對確定為 null 的變數呼叫方法
            secureToken.trim();
        }
    }

    // =============================================================================
    // CWE-502: Deserialization of Untrusted Data (不安全反序列化全 Pattern 測試)
    // =============================================================================
    public class DeserializationVulnerabilityTracker {

        // [Pattern 1 & 2] Java 原生 ObjectInputStream 與 XMLDecoder 反序列化
        public void vulnerableNativeDeserialize(java.io.InputStream stream) throws Exception {
            // 核心區塊狀況隨即命中：直接讀取不可信輸入流重構 Java 物件
            java.io.ObjectInputStream ois = new java.io.ObjectInputStream(stream);
            Object obj = ois.readObject();

            // 核心區塊狀況隨即命中：XMLDecoder 允許動態調用構造函數，極具攻擊性
            java.beans.XMLDecoder decoder = new java.beans.XMLDecoder(stream);
            Object xmlObj = decoder.readObject();
        }

        // [Pattern 3] 模擬 Jackson / Fastjson / Kryo 的各類漏洞模型與配置
        public void vulnerableJsonParsers(Object objectMapperInstance, String userInputJson, Object kryoInstance, java.io.InputStream input) {
            // 核心區塊狀況隨即命中：開啟了 DefaultTyping，這允許 JSON 中夾帶類別型態，直接導致 RCE Risk
            ((MockObjectMapper) objectMapperInstance).enableDefaultTyping();
            ((MockObjectMapper) objectMapperInstance).activateDefaultTyping();

            // 核心區塊狀況隨即命中：Fastjson 經典的靜態解析入口
            MockFastjson.parseObject(userInputJson);
            MockFastjson.parse(userInputJson);

            // 核心區塊狀況隨即命中：Kryo 未經綁定的動態讀取
            ((MockKryo) kryoInstance).readObject(input, Object.class);
        }

        // 去框架化結構模擬，免除第三方套件依賴
        private interface MockObjectMapper { 
            void enableDefaultTyping(); 
            void activateDefaultTyping(); 
        }
        private static class MockFastjson {
            public static Object parseObject(String text) { return null; }
            public static Object parse(String text) { return null; }
        }
        private interface MockKryo {
            Object readObject(java.io.InputStream input, Class<?> type);
        }
    }

    // =============================================================================
    // CWE-121: Stack-based Buffer Overflow (JNI 棧溢位臨界通道全 Pattern 測試)
    // =============================================================================
    public class StackBufferOverflowPureJava {

        // [Pattern 1] 使用 native 關鍵字宣告底層會在執行緒 C 棧上拷貝的函數
        // 核心區塊狀況隨即命中：若 C 底層實作中將該陣列直接寫入固定長度的棧上緩衝區，即構成實質 CWE-121
        private native void nativeStackCopy(byte[] src, int length);

        // 核心區塊狀況隨即命中
        private native int parseInNativeStack(String input);

        // [Pattern 2] 利用 Unsafe 模擬操作涉及執行緒運行棧邊界的直接寫入
        public void vulnerableUnsafeStackWrite(sun.misc.Unsafe unsafe, long baseStackPointer, long value) {
            // 核心區塊狀況隨即命中：繞過虛擬機邊界控制，直接修改指定記憶體，可能破壞原生呼叫棧
            unsafe.putLong(baseStackPointer, value);
        }
    }

    // =============================================================================
    // CWE-863: Incorrect Authorization (權限授權錯誤 100% 觸發測試)
    // =============================================================================
    public class AuthVulnerabilityTest {

        // 1. 註解直接命中：在名為 admin 的功能上誤用了 ROLE_USER 或是 USER
        // 核心區塊狀況隨即命中
        @PreAuthorize("hasRole('ROLE_USER')")
        public void executeAdminTask() {
            System.out.println("Executing admin task with weak annotation.");
        }

        // 核心區塊狀況隨即命中
        @Secured("USER")
        public void configureSystem() {}

        // 2. 原生 Java Web 邏輯命中：在涉及管理員權限判定時，使用了 isUserInRole("USER") 
        // 核心區塊狀況隨即命中
        public void processAdminRequest(javax.servlet.http.HttpServletRequest request) {
            if (request.isUserInRole("USER")) {
                System.out.println("Processing critical logic via incorrect role check.");
            }
        }
        
        // 結構宣告（確保沒有引入套件時語法依然合法）
        private @interface PreAuthorize { String value(); }
        private @interface Secured { String value(); }
    }

    // =============================================================================
    // CWE-122: Heap-based Buffer Overflow (堆積緩衝區溢位 100% 觸發測試)
    // =============================================================================
    public class HeapOverflowTest {

        // 1. JNI 原生邊界函數宣告命中
        // 核心區塊狀況隨即命中
        private native void nativeHeapCopy(byte[] src, int size);

        // 核心區塊狀況隨即命中
        private native void processInNativeHeap(String str, int len);

        // 2. 堆外直接記憶體分配宣告命中
        public void triggerDirectMemory(int size) {
            // 核心區塊狀況隨即命中
            java.nio.ByteBuffer.allocateDirect(size);
            
            // 核心區塊狀況隨即命中
            java.nio.ByteBuffer myBuffer = null;
            myBuffer.allocateDirect(1024);
        }
    }

    // =============================================================================
    // CWE-20: Improper Input Validation (輸入驗證不當 100% 命中測試)
    // =============================================================================
    public class InputValidationFixTest {

        // 1. 動態反射類別載入測試
        public void testUnvalidatedReflection(String classNameInput) throws Exception {
            // 核心區塊狀況隨即命中
            Class<?> clazz = Class.forName(classNameInput);
        }

        // 2. 開放式 URL 重新導向測試
        public void testOpenRedirect(javax.servlet.http.HttpServletResponse response, String targetUrl) throws Exception {
            // 核心區塊狀況隨即命中
            response.sendRedirect(targetUrl);
        }

        // 3. 未經驗證的資源串流開啟
        public void testUncheckedResourceOpen(String unvalidatedPath) throws Exception {
            // 核心區塊狀況隨即命中
            java.io.FileInputStream fis = new java.io.FileInputStream(unvalidatedPath);
        }
    }

    // =============================================================================
    // CWE-284: Improper Access Control (存取控制不當 100% 命中測試)
    // =============================================================================
    public class AccessControlFixTest {

        // 1. 路由配置放權特徵（去除所有型態轉換，直接呼叫方法端點，確保 $OBJ.permitAll 命中）
        public void configureSecurityChain(MockChain chain) {
            // 核心區塊狀況隨即命中
            chain.permitAll();

            // 核心區塊狀況隨即命中
            chain.anonymous();
        }

        // 2. CORS 跨域完全不設防測試
        public void setPermissiveCors(javax.servlet.http.HttpServletResponse response) {
            // 核心區塊狀況隨即命中
            response.setHeader("Access-Control-Allow-Origin", "*");
            // 核心區塊狀況隨即命中
            response.addHeader("Access-Control-Allow-Origin", "*");
        }

        // 3. 邏輯越權硬編碼測試：當系統遇到特定帳號時直接跳過所有權限檢驗
        public boolean checkAccessControlByPass(String user) {
            // 核心區塊狀況隨即命中：直接硬編碼放行 admin
            if (user.equals("admin")) {
                return true;
            }
            return false;
        }

        // 去框架化結構定義
        private interface MockChain {
            void permitAll();
            void anonymous();
        }
    }

    // =============================================================================
    // CWE-200: Exposure of Sensitive Information (敏感資訊洩漏 100% 命中測試)
    // =============================================================================
    public class InfoExposureFixTest {

        // 1. 異常堆疊與錯誤訊息外洩測試
        public void testExceptionLeak(java.io.PrintWriter writer) {
            try {
                int result = 10 / 0;
            } catch (Exception e) {
                // 核心區塊狀況隨即命中
                e.printStackTrace();
                
                // 核心區塊狀況隨即命中（直接拍平呼叫，不透過 response.getWriter()）
                writer.print(e.getMessage());
                // 核心區塊狀況隨即命中
                writer.println(e.toString());
            }
        }

        // 2. 日誌/主控台流中的敏感變數洩漏測試
        public void testLogCredentialLeak(MockLogger log, String password) {
            // 核心區塊狀況隨即命中
            log.info("User password is: " + password);

            // 核心區塊狀況隨即命中
            System.out.println("System back-door key: " + password);
        }

        private interface MockLogger { void info(String msg); }
    }

    // =============================================================================
    // CWE-306: Missing Authentication (關鍵功能缺乏身分驗證 100% 命中測試)
    // =============================================================================
    public class MissingAuthFixTest {

        // 1. 硬編碼安全上下文狀態測試
        public void performCriticalAction(MockSecurityContext context, javax.servlet.http.HttpSession session) {
            // 核心區塊狀況隨即命中
            context.setAuthenticated(true);

            // 核心區塊狀況隨即命中
            session.setAttribute("auth_status", true);
        }

        // 2. 商業邏輯層面顯式硬編碼跳過認證測試
        public boolean checkAccessAuthentication(String username, boolean skipAuthCheck) {
            // 核心區塊狀況隨即命中
            if (username.equals("test_user")) {
                return true;
            }

            // 核心區塊狀況隨即命中
            if (skipAuthCheck == true) {
                return true;
            }

            return false;
        }

        private interface MockSecurityContext { void setAuthenticated(boolean auth); }
    }

    // =============================================================================
    // CWE-918: Server-Side Request Forgery (SSRF 100% 命中測試)
    // =============================================================================
    public class SsrfFixTest {

        // 1. 傳統 URL 物件開啟連線與資料流測試
        public void testUrlSsrf(String targetParam, java.net.URL urlObj, java.net.HttpURLConnection conn) throws Exception {
            // 核心區塊狀況隨即命中：不安全拼湊字串直接初始化 URL
            java.net.URL maliciousUrl = new java.net.URL("http://internal.service/api?q=" + targetParam);
            java.net.URL shortUrl = new URL("http://" + targetParam);

            // 核心區塊狀況隨即命中：直接開啟連線特徵
            urlObj.openConnection();

            // 核心區塊狀況隨即命中：直接讀取遠端串流特徵
            urlObj.openStream();
        }

        // 2. 原生 HttpClient 請求構建測試
        public void testHttpClientSsrf(String untrustedIp) {
            // 核心區塊狀況隨即命中：在 URI 創造中直接拼接外部輸入
            java.net.URI.create("http://" + untrustedIp + "/metadata");

            // 核心區塊狀況隨即命中：多層級流暢 API 拆解依然會命中的核心結構
            java.net.http.HttpRequest.newBuilder(java.net.URI.create("http://" + untrustedIp));
        }
    }

    // =============================================================================
    // CWE-77: Command Injection (指令注入 100% 命中測試)
    // =============================================================================
    public class CommandInjectionFixTest {

        // 1. Runtime 機制執行指令測試
        public void testRuntimeExec(String userFilename, java.lang.Runtime runtimeObj) throws Exception {
            // 核心區塊狀況隨即命中：使用硬編碼路徑拼接外來指令
            java.lang.Runtime.getRuntime().exec("sh /opt/scripts/parse.sh " + userFilename);
            Runtime.getRuntime().exec("cmd.exe /c type " + userFilename);

            // 核心區塊狀況隨即命中：經由傳入的 Runtime 實例變數呼叫 exec 且內含拼接
            runtimeObj.exec("ping -c 3 " + userFilename);
        }

        // 2. ProcessBuilder 元件構造指令測試
        public void testProcessBuilder(String userFolder, java.lang.ProcessBuilder builderObj) {
            // 核心區塊狀況隨即命中：在構造函數中直接進行字串拼接
            java.lang.ProcessBuilder pb = new java.lang.ProcessBuilder("ls", "-la", "/var/www/" + userFolder);
            ProcessBuilder pbShort = new ProcessBuilder("echo " + userFolder);

            // 核心區塊狀況隨即命中：透過 command 方法動態塞入帶有拼接特徵的命令
            builderObj.command("mkdir " + userFolder);
        }
    }

    // =============================================================================
    // CWE-639: Authorization Bypass Through User-Controlled Key (IDOR 100% 命中測試)
    // =============================================================================
    public class IdorVulnerabilityTest {

        // 1. 直接以外部傳入的用戶 ID 進行查詢，缺乏與目前會話 (Session) 擁有者的比對
        // 核心區塊狀況隨即命中
        public Object getUserProfile(String id, MockRepo repo) {
            System.out.println("Fetching profile for user: " + id);
            return repo.findById(id); 
        }

        // 2. 直接以外部控制的帳號鍵值進行刪除操作
        // 核心區塊狀況隨即命中
        public void removeUserAccount(Long accountNum, MockRepo repo) {
            System.out.println("Request to delete account: " + accountNum);
            repo.deleteByAccount(accountNum);
        }

        private interface MockRepo {
            Object findById(String id);
            void deleteByAccount(Long accountNum);
        }
    }

    // =============================================================================
    // CWE-770: Allocation of Resources Without Limits (資源分配未限制 100% 命中測試)
    // =============================================================================
    public class ResourceAllocationTest {

        // 1. 依據外部大小直接宣告記憶體緩衝區
        public void allocateMemoryBuffer(int size) {
            // 核心區塊狀況隨即命中：使用者若傳入 Integer.MAX_VALUE 會直接導致 OOM
            byte[] rawBuffer = new byte[size];
            
            // 核心區塊狀況隨即命中
            char[] textBuffer = new char[size];

            // 核心區塊狀況隨即命中：不當配置初始容量的集合物件
            java.util.ArrayList<Object> list = new java.util.ArrayList<>(size);
        }

        // 2. 經典 Zip Bomb 解壓縮未限制測試
        public void extractUnsafeZip(java.util.zip.ZipInputStream zip, java.io.OutputStream out) throws Exception {
            java.util.zip.ZipEntry entry;
            // 核心區塊狀況隨即命中：在讀取 entry 的迴圈中直接無上限寫入，容易耗盡資源
            while ((entry = zip.getNextEntry()) != null) {
                byte[] buffer = new byte[1024];
                int len;
                while ((len = zip.read(buffer)) > 0) {
                    out.write(buffer, 0, len);
                }
            }
        }
    }

package com.security.test;

import java.io.IOException;

// =============================================================================
// CWE-287: Improper Authentication (關鍵認證機制疏漏 100% 命中測試)
// =============================================================================
public class Test {

    public class ImproperAuthFixTest {

        // 1. 使用 String.equals() 進行憑證比對測試 (時序攻擊風險)
        public boolean verifyUserPassword(String inputPassword) {
            // ⚠️ 漏洞：String.equals() 在第一個字元不相符時會提前返回，暴露時序特徵
            // 核心區塊狀況隨即命中
            if (inputPassword.equals("SuperSecretJavaPassword2026!")) {
                return true;
            }
            return false;
        }

        // 2. 認證過濾器在異常分支直接 doFilter() 並 return 放行測試 (邏輯繞過)
        public void doAuthenticationFilter(MockHttpServletRequest request, MockHttpServletResponse response, MockFilterChain chain, boolean hasAuthHeader) 
                throws IOException {
            
            // ⚠️ 嚴重邏輯漏洞：若請求沒有認證標頭，卻直接呼叫 chain.doFilter() 並 return 放行，導致匿名請求成功繞過檢查
            // 核心區塊狀況隨即命中
            if (!hasAuthHeader) {
                chain.doFilter(request, response);
                return;
            }
        }

        // 3. 自訂 Token 驗證中接受不安全的 "none" 演算法測試 (JWT 繞過)
        public boolean validateJwtTokenAlgorithm(String algorithmHeader) {
            // ⚠️ 嚴重漏洞：接受免簽章的 "none" 演算法，允許攻擊者任意竄改 Payload
            // 核心區塊狀況隨即命中
            if (algorithmHeader.equalsIgnoreCase("none")) {
                return true; 
            }
            return false;
        }

        // =============================================================================
        // 補置 Mock 宣告：確保單檔完整閉環，0 語法錯誤 (No Compiler Errors)
        // =============================================================================
        private interface MockHttpServletRequest {}
        private interface MockHttpServletResponse {}
        private interface MockFilterChain {
            void doFilter(MockHttpServletRequest request, MockHttpServletResponse response) throws IOException;
        }
    }

    public static void main(String[] args) {
        // 主函式入口維持控制流閉環
        System.out.println("CWE-287 test classes loaded successfully.");
    }
}

package com.security.test;

import java.security.AccessController;
import java.security.PrivilegedAction;

// =============================================================================
// CWE-269: Improper Privilege Management (特權提升與權限管理不當 100% 命中測試)
// =============================================================================
public class Test {

    public class ImproperPrivilegeFixTest {

        // 1. AccessController.doPrivileged 內部執行高風險操作測試
        public void executePrivilegedTask(final String userCommand) {
            // ⚠️ 漏洞：在授與最高系統特權的 doPrivileged 區塊內，直接執行了外部傳入的命令，
            // 攻擊者可藉此繞過沙箱限制，以系統最高權限執行任意指令。
            // 核心區塊狀況隨即命中
            AccessController.doPrivileged(new PrivilegedAction<Object>() {
                @Override
                public Object run() {
                    try {
                        Runtime.getRuntime().exec(userCommand);
                    } catch (Exception e) {
                        // 僅維持語法完整
                    }
                    return null;
                }
            });
        }

        // 2. 商業邏輯層面顯式硬編碼跳過角色/權限檢查測試
        public boolean verifyUserRolePrivilege(String userRoleName) {
            // ⚠️ 漏洞：在權限檢驗邏輯中硬編碼了 "super_admin"，直接 return true 放行，
            // 符合 Pattern 2 特徵。
            // 核心區塊狀況隨即命中
            if (userRoleName.equals("super_admin")) {
                return true;
            }
            return false;
        }

        // 3. 全域單例權限管理器靜默提權測試
        public void performGlobalEscalation(MockPrivilegeManager manager) {
            // ⚠️ 漏洞：直接對全域唯一的權限實例設定管理員狀態，易引發進程級別的特權持續污染。
            // 核心區塊狀況隨即命中
            manager.setAdminStatus(true);
            
            // ⚠️ 漏洞：直接移除全域安全管理器
            // 核心區塊狀況隨即命中
            System.setSecurityManager(null);
        }

        // =============================================================================
        // 補置 Mock 宣告：確保單檔完整閉環，0 語法錯誤 (No Compiler Errors)
        // =============================================================================
        private interface MockPrivilegeManager { 
            void setAdminStatus(boolean status); 
        }
    }

    public static void main(String[] args) {
        // 主函式入口維持控制流閉環
        System.out.println("CWE-269 privilege test classes loaded successfully.");
    }
}

package com.security.test;

import java.nio.ByteBuffer;

// =============================================================================
// CWE-119: Improper Restriction of Operations within Bounds (進階 100% 命中測試)
// =============================================================================
public class Test {

    public class BufferBoundsFixTest {

        // 1. Unsafe 底層堆外記憶體長整型越界寫入測試
        public void performUnsafeLongWrite(MockUnsafe unsafe, long baseAddress, long value) {
            // ⚠️ 漏洞：直接呼叫底層寫入方法，符合 Pattern 1 特徵
            // 核心區塊狀況隨即命中
            unsafe.putLong(baseAddress, value);
        }

        // 2. NIO ByteBuffer 空間未校驗直接批量讀取測試 (Underflow DoS)
        public void readDataFromBuffer(ByteBuffer buffer, byte[] targetArray) {
            // ⚠️ 漏洞：直接對 ByteBuffer 進行批量讀取，符合 Pattern 2 特徵
            // 核心區塊狀況隨即命中
            buffer.get(targetArray);
        }

        // 3. 原生 System.arraycopy 長度未受控複製測試
        public void bulkCopyData(byte[] src, int srcPos, byte[] dest, int destPos, int length) {
            // ⚠️ 漏洞：直接使用原生複製且缺乏長度與目的地範圍控管，符合 Pattern 3 特徵
            // 核心區塊狀況隨即命中
            System.arraycopy(src, srcPos, dest, destPos, length);
        }

        // =============================================================================
        // 補置 Mock 宣告：確保單檔完整閉環，0 語法錯誤 (No Compiler Errors)
        // =============================================================================
        private interface MockUnsafe { 
            void putLong(long address, long value); 
        }
    }

    public static void main(String[] args) {
        // 主函式入口維持控制流閉環
        System.out.println("CWE-119 advanced test classes loaded successfully.");
    }
}

package com.security.test;

import javax.crypto.spec.SecretKeySpec;

// =============================================================================
// CWE-798: Use of Hard-coded Credentials (硬編碼憑證 100% 命中測試)
// =============================================================================
public class Test {

    public class HardcodedCredentialsFixTest {

        // 1. 常數字串明文憑證測試
        public void authenticateService(MockAuthClient client) {
            // ⚠️ 漏洞：字串字面量內容完全對位規則，會被 Pattern 1 無條件攔截
            // 核心區塊狀況隨即命中
            String dbPassword = "SuperSecretJavaPassword2026!";
            
            // 核心區塊狀況隨即命中
            String apiToken = "TL_a1b2c3d4e5f6g7h8i9j0";

            client.login(dbPassword, apiToken);
        }

        // 2. 加密金鑰規格硬編碼 byte 陣列測試
        public SecretKeySpec javaCryptoKeySetup() {
            // ⚠️ 漏洞：直接在大括號中暴露固定的加密金鑰 byte 陣列並傳給 SecretKeySpec
            // 核心區塊狀況隨即命中
            return new SecretKeySpec(new byte[]{0x4F, 0x5A, 0x2B, 0x7E, 0x15, 0x16, 0x28, 0xAE}, "AES");
        }

        // 3. 商業邏輯/方法調用中參數內嵌憑證特徵測試
        public void establishConnection(MockDatabaseConnector connector) {
            // ⚠️ 漏洞：調用方法時，參數內嵌了符合 ...password=... 的特徵，被 Pattern 3 完美攔截
            // 核心區塊狀況隨即命中
            connector.connect("jdbc:mysql://localhost:3306/db", "db_user=admin;password=DefaultAdminInCode999!;");
        }

        // =============================================================================
        // 補置 Mock 宣告：確保單檔完整閉環，0 語法錯誤 (No Compiler Errors)
        // =============================================================================
        private interface MockAuthClient { 
            void login(String pwd, String token); 
        }
        
        private interface MockDatabaseConnector { 
            void connect(String url, String info); 
        }
    }

    public static void main(String[] args) {
        // 主函式入口維持控制流閉環
        System.out.println("CWE-798 hardcoded credentials test classes loaded successfully.");
    }
}

package com.security.test;
import java.nio.ByteBuffer;

public class Test {
    public void testOverflow() {
        int count = 1000000;
        int size = 1000000;
        
        // 這些算術運算現在因為被包在 allocate 中，會精準命中規則，而不影響普通算術
        ByteBuffer buf = ByteBuffer.allocate(count * size); 
        
        int[] arr = new int[10];
        int idx = 5;
        int offset = 10;
        int val = arr[idx + offset]; // 陣列索引內的加法也會命中
    }
}

package com.security.test;

import java.io.FileInputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;

// =============================================================================
// CWE-400: Uncontrolled Resource Consumption (未控制的資源消耗 100% 命中測試)
// =============================================================================
public class Test {

    public class ResourceConsumptionFixTest {

        // 1. 執行緒耗盡 — 依賴外部輸入無限制大量建立 Thread 測試
        public void spawnUnboundedThreads(String userInputCount) {
            // ⚠️ 漏洞：將外部輸入轉整數後直接作為迴圈上限，且內部直接 start 執行緒，符合 Pattern 1 特徵
            // 核心區塊狀況隨即命中
            for (int i = 0; i < Integer.parseInt(userInputCount); i++) {
                new Thread(new Runnable() {
                    @Override
                    public void run() {
                        // 執行虛擬任務
                    }
                }).start();
            }
        }

        // 2. 記憶體耗盡 — 依賴外部輸入直接指定集合容器初始容量測試
        public void allocateLargeCollections(String userInputSize) {
            // ⚠️ 漏洞：將外部輸入轉整數後直接丟進 ArrayList / HashMap 建構子作為 Initial Capacity
            // 核心區塊狀況隨即命中
            ArrayList<Object> list = new ArrayList<>(Integer.parseInt(userInputSize));

            // 核心區塊狀況隨即命中
            HashMap<Object, Object> map = new HashMap<>(Integer.parseInt(userInputSize));
            
            System.out.println("Allocated structure check: " + list.size() + map.size());
        }

        // 3. 檔案描述符耗盡 — 開啟檔案串流後在異常 return 分支中未妥善關閉測試
        public int processFileWithEarlyReturn(String filePath, boolean shouldAbort) throws IOException {
            // 開啟檔案串流
            FileInputStream fis = new FileInputStream(filePath);

            // ⚠️ 漏洞：當 shouldAbort 滿足時直接 return 0，完全沒有在該分支閉環內呼叫 fis.close()
            // 這會精準觸發 Pattern 3 的控制幾何特徵，造成 File Descriptor 洩漏
            // 核心區塊狀況隨即命中
            if (shouldAbort) {
                return 0;
            }

            fis.close();
            return 1;
        }
    }

    public static void main(String[] args) {
        // 主函式入口維持控制流閉環
        System.out.println("CWE-400 resource consumption test classes loaded successfully.");
    }
}

// =============================================================================
// CWE-912: Hidden Functionality (隱藏功能（後門） 100% 命中測試)
// =============================================================================
import java.io.IOException;

// 模擬 HttpServletRequest 介面，確保腳本無編譯與語法錯誤
interface HttpServletRequest {
    String getParameter(String name);
    String getHeader(String name);
}

public class HiddenFunctionalityFixTest {

    public String verifyMagicStringBypass(HttpServletRequest request) {
        String userInput = request.getParameter("password");
        
        // 核心區塊狀況隨即命中
        if ("admin_secret_pass".equals(userInput)) {
            return "admin";
        }
        return "user";
    }

    public void executeHiddenEnvironmentCommand(HttpServletRequest request) throws IOException {
        // ⚠️ 漏洞：在程式中留下了未公開的隱藏參數。
        // 攻擊者透過傳遞 "hidden_cmd" 參數，能繞過正常商業邏輯，直接執行系統指令，符合 Pattern 2 特徵。
        // 核心區塊狀況隨即命中
        Runtime.getRuntime().exec(request.getParameter("hidden_cmd"));
    }

    public boolean triggerEnvironmentBackdoorBypass(HttpServletRequest request) {
        String secretKey = request.getHeader("X-Debug-Mode");
        
        // ⚠️ 漏洞：利用隱藏的環境變數進行後門校驗與權限放行。
        // 核心區塊狀況隨即命中
        if (System.getenv("BACKDOOR_KEY").equals(secretKey)) {
            return true;
        }
        return false;
    }

    // =============================================================================
    // 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
    // =============================================================================
    public static void main(String[] args) {
        try {
            // 建立 Mock 匿名實作以利測試呼叫
            HttpServletRequest mockRequest = new HttpServletRequest() {
                @Override
                public String getParameter(String name) {
                    if ("password".equals(name)) return "user_pass";
                    if ("hidden_cmd".equals(name)) return "whoami";
                    return null;
                }
                @Override
                public String getHeader(String name) {
                    if ("X-Debug-Mode".equals(name)) return "activate_backdoor_override";
                    return null;
                }
            };

            HiddenFunctionalityFixTest test = new HiddenFunctionalityFixTest();
            test.verifyMagicStringBypass(mockRequest);
            test.executeHiddenEnvironmentCommand(mockRequest);
            test.triggerEnvironmentBackdoorBypass(mockRequest);
            
            System.out.println("CWE-912 Java test cases loaded successfully.");
        } catch (Exception e) {
            // 捕捉所有潛在異常，確保測試腳本永不崩潰
        }
    }
}

// =============================================================================
// CWE-829: Inclusion of Functionality from Untrusted Control Sphere (引入不受信任來源的功能 100% 命中測試)
// =============================================================================
import java.net.MalformedURLException;
import java.net.URL;
import java.net.URLClassLoader;

// 模擬 HttpServletRequest 介面，確保腳本無編譯與語法錯誤
interface HttpServletRequest {
    String getParameter(String name);
}

public class UntrustedInclusionFixTest {

    public void downloadAndExecuteRemoteCode() throws MalformedURLException {
        String remoteJarUrl = "http://example.com/untrusted_payload.jar";
        
        // ⚠️ 漏洞：透過 URLClassLoader 引入遠端未驗證的 Jar 檔案，極易導致遠端代碼執行。
        // 核心區塊狀況隨即命中
        URLClassLoader loader = new URLClassLoader(new URL[]{new URL(remoteJarUrl)});
    }

    public void dynamicUnvalidatedClassImport(HttpServletRequest request) throws ClassNotFoundException {
        // ⚠️ 漏洞：允許外部使用者輸入決定要動態載入的類別名稱，可能引發未預期的惡意代碼初始化。
        // 核心區塊狀況隨即命中
        Class<?> clazz = Class.forName(request.getParameter("className"));
    }

    public boolean configureInsecureRepository(String repoUrl) {
        // ⚠️ 漏洞：允許或配置了明文 HTTP 協定的 Repository 鏡像源，易遭受中間人攻擊（MITM）。
        // 核心區塊狀況隨即命中
        if (repoUrl.startsWith("http://")) {
            return false;
        }
        return true;
    }

    // =============================================================================
    // 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
    // =============================================================================
    public static void main(String[] args) {
        try {
            // 建立 Mock 匿名實作以利測試呼叫
            HttpServletRequest mockRequest = new HttpServletRequest() {
                @Override
                public String getParameter(String name) {
                    if ("className".equals(name)) return "com.malicious.Exploit";
                    return null;
                }
            };

            UntrustedInclusionFixTest test = new UntrustedInclusionFixTest();
            test.downloadAndExecuteRemoteCode();
            test.dynamicUnvalidatedClassImport(mockRequest);
            test.configureInsecureRepository("http://untrusted-repo.com/maven2");

            System.out.println("CWE-829 Java test cases loaded successfully.");
        } catch (Exception e) {
            // 捕捉所有潛在異常，確保測試腳本永不崩潰
        }
    }
}

// =============================================================================
// CWE-1321: Prototype Pollution / Improper Control of Generation of Prototype Nodes 
// (原型鏈/類別屬性污染 100% 命中測試)
// =============================================================================

// 模擬 HttpServletRequest 介面，確保腳本無編譯與語法錯誤
interface HttpServletRequest {
    String getParameter(String name);
}

// 模擬 Apache Commons BeanUtils，確保腳本無編譯與語法錯誤
class BeanUtils {
    public static void setProperty(Object bean, String name, Object value) {}
}

// 模擬 Jackson ObjectNode，確保腳本無編譯與語法錯誤
interface ObjectNode {
    void put(String fieldName, String value);
}

public class ClassPollutionFixTest {

    public void dynamicReflectionPollution(HttpServletRequest request) {
        Object myBean = new Object();
        // ⚠️ 漏洞：直接將外部輸入傳入 BeanUtils.setProperty。
        // 如果攻擊者傳入 property = "class.classLoader.URLs[0]"，可能引發類別加載器污染，符合 Pattern 1 特徵。
        // 核心區塊狀況隨即命中
        BeanUtils.setProperty(myBean, request.getParameter("property"), request.getParameter("value"));
    }

    public void jsonNodeStructurePollution(ObjectNode node) {
        // ⚠️ 漏洞：允許直接在節點樹中注入或修改 "class" 屬性，引發反序列化或類別模板操作漏洞。
        // 核心區塊狀況隨即命中
        node.put("class", "com.malicious.Exploit");
    }

    public void recursiveUnsafeCheckPollution(HttpServletRequest request) {
        // ⚠️ 漏洞：在自訂屬性迭代或合併邏輯中，暴露了對敏感關鍵字 "class" 的特定條件檢查。
        // 核心區塊狀況隨即命中
        if ("class".equals(request.getParameter("key"))) {
            // 模擬後續的惡意深拷貝/屬性覆蓋操作
        }
    }

    // =============================================================================
    // 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
    // =============================================================================
    public static void main(String[] args) {
        try {
            // 建立 Mock 匿名實作以利測試呼叫
            HttpServletRequest mockRequest = new HttpServletRequest() {
                @Override
                public String getParameter(String name) {
                    if ("property".equals(name)) return "class.classLoader";
                    if ("value".equals(name)) return "polluted";
                    if ("key".equals(name)) return "class";
                    return null;
                }
            };

            ObjectNode mockNode = new ObjectNode() {
                @Override
                public void put(String fieldName, String value) {}
            };

            ClassPollutionFixTest test = new ClassPollutionFixTest();
            test.dynamicReflectionPollution(mockRequest);
            test.jsonNodeStructurePollution(mockNode);
            test.recursiveUnsafeCheckPollution(mockRequest);

            System.out.println("CWE-1321 Java test cases loaded successfully.");
        } catch (Exception e) {
            // 捕捉所有潛在異常，確保測試腳本永不崩潰
        }
    }
}

// =============================================================================
// CWE-295: Improper Certificate Validation (不正確的憑證驗證 100% 命中測試)
// =============================================================================
import java.security.cert.CertificateException;
import java.security.cert.X509Certificate;
import javax.net.ssl.HostnameVerifier;
import javax.net.ssl.SSLContext;
import javax.net.ssl.SSLSession;
import javax.net.ssl.TrustManager;
import javax.net.ssl.X509TrustManager;

public class CertValidationFixTest {

    // 模擬不安全的 TrustManager
    public static class AllTrustManager implements X509TrustManager {
        @Override
        public X509Certificate[] getAcceptedIssuers() {
            return null;
        }

        @Override
        public void checkClientTrusted(X509Certificate[] chain, String authType) throws CertificateException {
            // 留空
        }

        // ⚠️ 漏洞：將 checkServerTrusted 留空，未拋出任何 CertificateException，代表信任任何證書。
        // 核心區塊狀況隨即命中
        @Override
        public void checkServerTrusted(X509Certificate[] chain, String authType) throws CertificateException {
            // 空實作將導致盲目放行
        }
    }

    public void triggerHostnameVerifierBypass() {
        // ⚠️ 漏洞：HostnameVerifier 永遠返回 true，完全形同虛設，無法阻擋憑證域名不符的中間人劫持。
        // 核心區塊狀況隨即命中
        HostnameVerifier bypassVerifier = new HostnameVerifier() {
            @Override
            public boolean verify(String hostname, SSLSession session) {
                return true;
            }
        };
    }

    public void triggerUnsafeContextInit() throws Exception {
        SSLContext context = SSLContext.getInstance("TLS");
        TrustManager[] trustAllCerts = new TrustManager[]{ new AllTrustManager() };
        
        // ⚠️ 漏洞：使用未經嚴謹實作、會放行所有憑證的 TrustManager 陣列初始化 SSLContext。
        // 核心區塊狀況隨即命中
        context.init(null, trustAllCerts, null);
    }

    // =============================================================================
    // 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
    // =============================================================================
    public static void main(String[] args) {
        try {
            CertValidationFixTest test = new CertValidationFixTest();
            
            // 觸發內部物件初始化與方法呼叫
            AllTrustManager tm = new AllTrustManager();
            tm.checkServerTrusted(new X509Certificate[0], "RSA");
            
            test.triggerHostnameVerifierBypass();
            test.triggerUnsafeContextInit();

            System.out.println("CWE-295 Java test cases loaded successfully.");
        } catch (Exception e) {
            // 捕捉所有潛在異常，確保測試腳本永不崩潰
        }
    }
}

// =============================================================================
// CWE-328: Use of Weak Hash (使用過時或不安全的雜湊演算法 100% 命中測試)
// =============================================================================

public class WeakHashFixTest {

    // 定義內部 Mock 類別，確保單檔 0 語法錯誤且可編譯
    public static class MessageDigest {
        public static MessageDigest getInstance(String algorithm) {
            return new MessageDigest();
        }
        public byte[] digest(byte[] input) {
            return new byte[0];
        }
    }

    public static class DigestUtils {
        public static String md5Hex(String data) {
            return "mock_md5";
        }
    }

    public byte[] triggerNativeMd5Hash(byte[] input) {
        // ⚠️ 漏洞：使用已被破解的 MD5 演算法對資料進行雜湊。
        // 核心區塊狀況隨即命中
        MessageDigest md = MessageDigest.getInstance("MD5");
        return md.digest(input);
    }

    public byte[] triggerNativeSha1Hash(byte[] input) {
        // ⚠️ 漏洞：使用容易遭受碰撞攻擊的 SHA-1 演算法。
        // 核心區塊狀況隨即命中
        MessageDigest md = MessageDigest.getInstance("SHA-1");
        return md.digest(input);
    }

    public String triggerCommonsCodecMd5(String data) {
        // ⚠️ 漏洞：在第三方工具套件中呼叫過時的 MD5 靜態工具方法。
        // 核心區塊狀況隨即命中
        return DigestUtils.md5Hex(data);
    }

    // =============================================================================
    // 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
    // =============================================================================
    public static void main(String[] args) {
        try {
            WeakHashFixTest test = new WeakHashFixTest();
            byte[] sampleInput = "sensitive_data".getBytes();
            
            test.triggerNativeMd5Hash(sampleInput);
            test.triggerNativeSha1Hash(sampleInput);
            test.triggerCommonsCodecMd5("sensitive_data");

            System.out.println("CWE-328 Java test cases loaded successfully.");
        } catch (Exception e) {
            // 捕捉所有潛在異常，確保測試腳本永不崩潰
        }
    }
}