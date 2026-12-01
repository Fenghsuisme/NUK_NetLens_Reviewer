#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬 C 語言環境下的請求與回應結構
typedef struct {
    const char* (*get_string)();
} Request;

typedef struct {
    void (*send_html_body)(const char*);
} HttpResponse;

const char* mock_input() {
    return "<script>alert('XSS')</script>";
}

// =============================================================================
// CWE-79: Cross-Site Scripting (跨網站指令碼 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_xss_vulnerabilities(Request req, HttpResponse httpResp, FILE* networkStream) {
    char htmlBuffer[1024];
    req.get_string = mock_input;

    // Pattern 1: 直接將外部輸入透過字串格式化輸出到 HTTP 回應
    // 核心區塊狀況隨即命中
    printf("<html><body><h1>Welcome, %s</h1></body></html>", req.get_string());

    // 核心區塊狀況隨即命中
    sprintf(htmlBuffer, "<div>User Profile: %s</div>", req.get_string());


    // Pattern 2: 透過檔案流或網路 Socket 串流不安全寫入外部輸入
    const char* untrustedInput = req.get_string();
    // 核心區塊狀況隨即命中
    fprintf(networkStream, "HTTP/1.1 200 OK\\r\\nContent-Type: text/html\\r\\n\\r\\n%s", untrustedInput);

    // 核心區塊狀況隨即命中
    fputs(untrustedInput, networkStream);


    // Pattern 3: 直接拼接未過濾的外部輸入到 HTML 緩衝區
    char dynamicHtml[512] = "<span>";
    // 核心區塊狀況隨即命中
    strcpy(dynamicHtml, req.get_string());

    // 核心區塊狀況隨即命中
    strcat(dynamicHtml, req.get_string());


    // Pattern 4: 自訂的網頁伺服器回應元件直接發送未校驗的字串
    // 核心區塊狀況隨即命中
    httpResp.send_html_body(req.get_string());
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬 C 語言環境下的請求、資料庫連線與回應結構
typedef struct {
    const char* (*get_string)();
} Request;

typedef struct {
    void (*execute_query)(const char*);
} DbClient;

typedef void* MYSQL;
typedef void* sqlite3;

int mysql_query(MYSQL *conn, const char *q) { return 0; }
int mysql_real_query(MYSQL *conn, const char *q, unsigned long length) { return 0; }
int sqlite3_exec(sqlite3 *db, const char *sql, int (*callback)(void*,int,char**,char**), void *arg, char **errmsg) { return 0; }

const char* mock_user_input() {
    return "1' OR '1'='1";
}

// =============================================================================
// CWE-89: SQL Injection (SQL 注入 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_sql_injection_vulnerabilities(Request req, DbClient dbClient, MYSQL *conn, sqlite3 *db, FILE* dbStream) {
    char sqlQuery[1024];
    req.get_string = mock_user_input;

    // Pattern 1: 使用 sprintf / snprintf 格式化動態拼湊 SQL，並送入資料庫執行
    // 核心區塊狀況隨即命中
    sprintf(sqlQuery, "SELECT * FROM users WHERE username = '%s'", req.get_string());
    mysql_query(conn, sqlQuery);

    // 核心區塊狀況隨即命中
    snprintf(sqlQuery, sizeof(sqlQuery), "SELECT * FROM products WHERE id = %s", req.get_string());
    sqlite3_exec(db, sqlQuery, NULL, NULL, NULL);


    // Pattern 2: 使用傳統 strcpy / strcat 拼接外部輸入到 SQL 緩衝區
    char dynamicSql[512];
    const char* untrustedInput = req.get_string();
    // 核心區塊狀況隨即命中
    strcpy(dynamicSql, "SELECT * FROM logs WHERE level = '");
    strcat(dynamicSql, untrustedInput);
    strcat(dynamicSql, "'");
    mysql_real_query(conn, dynamicSql, strlen(dynamicSql));


    // Pattern 3: 使用 fprintf 將未過濾的查詢內容直接寫入資料庫檔案流或 pipe 串流
    // 核心區塊狀況隨即命中
    fprintf(dbStream, "INSERT INTO audit_table (info) VALUES ('%s');", req.get_string());


    // Pattern 4: 自訂的資料庫封裝元件直接呼叫未參數化的查詢
    // 核心區塊狀況隨即命中
    dbClient.execute_query(req.get_string());
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬嵌入式 Web 伺服器或 CGI 程式的結構
typedef struct {
    const char *method;
    const char* (*get_param)(const char*);
} HttpRequest;

const char* mock_get_param(const char* param) {
    return "change_password";
}

void update_system_config() {
    // 執行敏感的系統配置修改
}

void http_send_header(HttpRequest *req, const char *header) {
    // 發送 HTTP 響應標頭
}

// =============================================================================
// CWE-352: Cross-Site Request Forgery (CSRF 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_csrf_vulnerabilities(HttpRequest req) {
    req.get_param = mock_get_param;
    char cookieBuffer[256];
    const char* sessionId = "xyz123session";

    // -------------------------------------------------------------------------
    // Pattern 1: 接收到 POST 請求進行敏感修改，但只驗證了 action，缺乏 CSRF Token
    // -------------------------------------------------------------------------
    req.method = "POST";
    // 核心區塊狀況隨即命中
    if (strcmp(req.method, "POST") == 0) {
        const char *action = req.get_param("action");
        if (strcmp(action, "change_password") == 0) {
            update_system_config();
        }
    }

    // -------------------------------------------------------------------------
    // Pattern 2: 設定 Session Cookie 時，缺少 SameSite=Strict 或 SameSite=Lax 屬性
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    sprintf(cookieBuffer, "Set-Cookie: session_id=%s; HttpOnly; Secure", sessionId);
    http_send_header(&req, cookieBuffer);

    // -------------------------------------------------------------------------
    // Pattern 3: CGI 程式直接拿環境變數的 Cookie 認證並執行系統高風險指令，無防範偽造
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    char *cgiCookie = getenv("HTTP_COOKIE");
    if (cgiCookie != NULL && strstr(cgiCookie, "auth=true")) {
        // 敏感操作：沒有檢查額外 Token 就允許重啟設備
        system("reboot"); 
    }
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬 C 底層 Web/CGI 環境結構
typedef struct {
    const char *action;
    const char* (*get_param)(const char*);
} CgiRequest;

void do_factory_reset() {
    // 執行重置出廠設定的敏感操作
}

void read_private_file(const char* path) {
    // 讀取內部私密文件
}

const char* mock_get_param_file(const char* p) {
    return "/etc/shadow";
}

// =============================================================================
// CWE-862: Missing Authorization (缺少授權驗證 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_authorization_vulnerabilities(CgiRequest req, void *currentSession) {
    req.get_param = mock_get_param_file;
    char commandBuf[256];

    // -------------------------------------------------------------------------
    // Pattern 1: CGI 直接根據 action 觸發高權限操作，期間漏掉任何權限與角色審查
    // -------------------------------------------------------------------------
    req.action = "factory_reset";
    // 核心區塊狀況隨即命中
    if (strcmp(req.action, "factory_reset") == 0) {
        // ❌ 漏洞：只要連上這個 URL 的人都會觸發，完全沒有檢查是否有管理員權限
        do_factory_reset();
    }


    // -------------------------------------------------------------------------
    // Pattern 2: 只驗證了登入狀態（Session不為空），就直接讓使用者任意傳入路徑讀檔
    //            這屬於「未授權存取特定物件或檔案」（垂直越權）
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    if (currentSession != NULL) {
        const char *targetFile = req.get_param("file_path");
        // ❌ 漏洞：有登入即可讀取。一般使用者也可以傳入特權路徑，缺乏基於檔案擁有者或 ACL 的授權比對
        read_private_file(targetFile);
    }
}

// -----------------------------------------------------------------------------
// Pattern 3: 底層特權控制函式直接對應敏感指令並執行系統呼叫，外部暴露卻無權限屏障
// -----------------------------------------------------------------------------
// 核心區塊狀況隨即命中
void process_network_config(const char *mode) {
    char cmd[128];
    if (strcmp(mode, "set_ip") == 0) {
        // ❌ 漏洞：在執行可能影響整個硬體裝置運作的指令前，並未確認當前線程/用戶的角色權限
        snprintf(cmd, sizeof(cmd), "ifconfig eth0 192.168.1.100");
        system(cmd);
    }
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬接收外部輸入的結構
typedef struct {
    int (*get_int)();
} RequestInput;

int mock_user_index() {
    return 9999; // 惡意超大索引
}

// =============================================================================
// CWE-787: Out-of-bounds Write (記憶體越界寫入 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_oob_write_vulnerabilities(RequestInput req, const char *untrusted_str) {
    req.get_int = mock_index_input;

    // -------------------------------------------------------------------------
    // Pattern 1: 棧記憶體溢位寫入 (Stack-based Buffer Overflow)
    // -------------------------------------------------------------------------
    char stack_buf[32];
    
    // 核心區塊狀況隨即命中
    strcpy(stack_buf, untrusted_str);

    // 核心區塊狀況隨即命中
    sprintf(stack_buf, "%s", untrusted_str);


    // -------------------------------------------------------------------------
    // Pattern 2: 堆記憶體越界寫入 (Heap-based Out-of-bounds Write / Off-by-one)
    // -------------------------------------------------------------------------
    int size = 10;
    // 核心區塊狀況隨即命中
    char *heap_buf = (char *)malloc(size);
    if (heap_buf != NULL) {
        // ❌ 漏洞：迴圈條件 <= size 導致寫入了第 11 個元素（heap_buf[10]），造成越界寫入
        for (int i = 0; i <= size; i++) {
            heap_buf[i] = 'A';
        }
        free(heap_buf);
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 未受信任的外部整數直接充當陣列索引寫入 (Untrusted Array Index)
    // -------------------------------------------------------------------------
    int local_array[10] = {0};
    
    // 核心區塊狀況隨即命中
    int user_index = req.get_int();
    // ❌ 漏洞：完全沒檢查 user_index 是否在 0 到 9 之間，直接進行寫入
    local_array[user_index] = 100;
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>

// 模擬 C 底層 Web 或 CGI 環境結構
typedef struct {
    const char* (*get_string)();
} HttpRequestInput;

const char* mock_traversal_input() {
    return "../../../etc/passwd";
}

// =============================================================================
// CWE-22: Path Traversal (路徑穿越 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_path_traversal_vulnerabilities(HttpRequestInput req) {
    req.get_string = mock_traversal_input;
    char pathBuffer[1024];
    const char* baseDir = "/opt/storage";

    // -------------------------------------------------------------------------
    // Pattern 1: 使用 sprintf / snprintf 組合路徑，未檢查引導序列即調用 fopen
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    sprintf(pathBuffer, "/var/www/html/%s", req.get_string());
    FILE *f1 = fopen(pathBuffer, "r");
    if (f1) { fclose(f1); }

    // 核心區塊狀況隨即命中
    snprintf(pathBuffer, sizeof(pathBuffer), "%s/%s", baseDir, req.get_string());
    FILE *f2 = fopen(pathBuffer, "r");
    if (f2) { fclose(f2); }


    // -------------------------------------------------------------------------
    // Pattern 2: 使用 strcpy / strcat 拼接外部輸入，並送入底層 open 系統呼叫
    // -------------------------------------------------------------------------
    char fileLogPath[512];
    const char* userFile = req.get_string();
    
    // 核心區塊狀況隨即命中
    strcpy(fileLogPath, "/mnt/usb/");
    strcat(fileLogPath, userFile);
    int fd = open(fileLogPath, O_RDONLY);
    if (fd != -1) { close(fd); }


    // -------------------------------------------------------------------------
    // Pattern 3: 直接允許外部輸入控制敏感的檔案刪除/解除連結操作 (remove / unlink)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    const char* targetToDelete = req.get_string();
    // ❌ 漏洞：攻擊者可傳入任意路徑將系統重要檔案移除
    remove(targetToDelete); 
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬複雜資料結構與環境
typedef struct {
    char *name;
    int id;
} UserSession;

void log_debug_message(const char *msg) {
    // 模擬日誌輸出
}

void process_data(char *buffer) {
    // 處理緩衝區資料
}

// =============================================================================
// CWE-416: Use After Free (釋放後記憶體取用 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_uaf_vulnerabilities() {
    
    // -------------------------------------------------------------------------
    // Pattern 1: 釋放記憶體後，直接對該指標進行寫入或解引用讀取
    // -------------------------------------------------------------------------
    char *data_ptr = (char *)malloc(64);
    if (data_ptr != NULL) {
        strcpy(data_ptr, "Sensitive Data");
        free(data_ptr);

        // 核心區塊狀況隨即命中 (釋放後指派寫入)
        data_ptr[0] = 'X'; 

        // 核心區塊狀況隨即命中 (釋放後解引用讀取)
        char first_char = *data_ptr; 
    }

    // -------------------------------------------------------------------------
    // Pattern 2: 釋放指標後，將懸空指標當作參數傳入其他外部函式
    // -------------------------------------------------------------------------
    char *log_buffer = (char *)malloc(128);
    if (log_buffer != NULL) {
        snprintf(log_buffer, 128, "Session started successfully.");
        free(log_buffer);

        // 核心區塊狀況隨即命中 (將釋放後的指標傳給外部函式)
        process_data(log_buffer);
    }

    // -------------------------------------------------------------------------
    // Pattern 3: 釋放結構體內部的指標成員後，再次存取或將其作為參數傳遞
    // -------------------------------------------------------------------------
    UserSession *session = (UserSession *)malloc(sizeof(UserSession));
    if (session != NULL) {
        session->name = (char *)malloc(32);
        if (session->name != NULL) {
            strcpy(session->name, "AdminUser");
            
            free(session->name);

            // 核心區塊狀況隨即命中 (釋放結構體欄位後進行指派寫入)
            session->name = "GuestUser"; 

            // 核心區塊狀況隨即命中 (釋放結構體欄位後傳入其他函式)
            log_debug_message(session->name); 
        }
        free(session);
    }
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬網路封包或外部輸入結構
typedef struct {
    int (*get_int)();
    int (*read_bytes)(char*, int);
} NetworkRequest;

int mock_bad_index() {
    return -5; // 惡意負數索引，或超大索引
}

// =============================================================================
// CWE-125: Out-of-bounds Read (記憶體越界讀取 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_oob_read_vulnerabilities(NetworkRequest req, char *raw_packet, int packet_len) {
    req.get_int = mock_bad_index;
    int local_vector[10] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};

    // -------------------------------------------------------------------------
    // Pattern 1: 未受信任的外部整數直接充當陣列索引讀取 (Untrusted Array Index Read)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    int user_index = req.get_int();
    // ❌ 漏洞：完全沒檢查 user_index 是否在 0 到 9 之間，直接讀取導致記憶體洩漏或崩潰
    int leaked_val = local_vector[user_index]; 


    // -------------------------------------------------------------------------
    // Pattern 2: 邊界計算錯誤（Off-by-one）導致迴圈讀取越界
    // -------------------------------------------------------------------------
    int fixed_buffer[5] = {10, 20, 30, 40, 50};
    int sum = 0;
    
    // 核心區塊狀況隨即命中
    // ❌ 漏洞：迴圈條件 i <= 5 導致讀取了第六個不屬於該陣列的元素（fixed_buffer[5]）
    for (int i = 0; i <= 5; i++) {
        sum += fixed_buffer[i];
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 讀取沒有 Null (\0) 終止符的字串（常見於自訂長度的網路收包）
    // -------------------------------------------------------------------------
    char stack_str[16];
    // 刻意填滿 16 位，不留 \0
    memset(stack_str, 'A', sizeof(stack_str)); 

    // 核心區塊狀況隨即命中
    // ❌ 漏洞：strlen 會一直往後讀取直到在記憶體遇到 \0，造成越界讀取
    int str_len = strlen(stack_str);

    // 核心區塊狀況隨即命中
    // ❌ 漏洞：printf 使用 %s 列印時，同樣會因為沒有 \0 而不斷向後讀取並列印出記憶體鄰近資料
    printf("%s", stack_str);


    // -------------------------------------------------------------------------
    // Pattern 4: 二進位結構/封包解析時，指標不斷往後移動讀取，卻缺乏邊界長度校驗
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    char *curr_ptr = raw_packet;
    while (curr_ptr < (raw_packet + packet_len)) {
        // 讀取當前標頭類型
        char type = *curr_ptr; 
        
        // 假設根據某種協定，每次步進 4 位元組
        // ❌ 漏洞：如果最後剩下不足 4 位元組，下一次迴圈解引用 *curr_ptr 就會發生越界讀取
        curr_ptr += 4; 
        char next_val = *curr_ptr; 
    }
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬 C 底層 Web 或 CGI 環境接收外部輸入的結構
typedef struct {
    const char* (*get_string)();
} CgiInputRequest;

const char* mock_malicious_input() {
    // 惡意輸入：利用分號注入額外的惡意指令
    return "127.0.0.1; cat /etc/passwd";
}

// =============================================================================
// CWE-78: OS Command Injection (作業系統指令注入 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_command_injection_vulnerabilities(CgiInputRequest req, const char *direct_user_input) {
    req.get_string = mock_malicious_input;
    char command_buffer[512];

    // -------------------------------------------------------------------------
    // Pattern 1: 使用 sprintf / snprintf 格式化拼接字串，隨即呼叫 system()
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    sprintf(command_buffer, "ping -c 4 %s", req.get_string());
    system(command_buffer);

    // 核心區塊狀況隨即命中
    const char *base_tool = "/usr/bin/diagnose";
    snprintf(command_buffer, sizeof(command_buffer), "%s %s", base_tool, direct_user_input);
    system(command_buffer);


    // -------------------------------------------------------------------------
    // Pattern 2: 使用 strcpy / strcat 傳統串接函式組合命令，並使用 popen() 執行
    // -------------------------------------------------------------------------
    char lookup_cmd[256];
    const char *target_host = req.get_string();

    // 核心區塊狀況隨即命中
    strcpy(lookup_cmd, "/usr/bin/nslookup ");
    strcat(lookup_cmd, target_host);
    FILE *fp = popen(lookup_cmd, "r");
    if (fp != NULL) {
        // 讀取執行結果...
        pclose(fp);
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 直接將外部輸入毫無保留地當作命令傳給執行函式
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    const char *raw_command = req.get_string();
    // ❌ 漏洞：攻擊者傳入什麼指令，系統就完全照單全收直接執行
    system(raw_command); 
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dlfcn.h>
#include <sys/mman.h>
#include <unistd.h>

// 模擬動態環境接收結構
typedef struct {
    const char* (*get_string)();
} PlatformInput;

// 模擬嵌入式直譯器狀態物件 (如 Lua State)
typedef struct {} lua_State;
int luaL_dostring(lua_State *L, const char *str) { return 0; }

const char* mock_injected_code() {
    // 惡意輸入：指向惡意庫、惡意腳本或注入片段
    return "/tmp/malicious.so";
}

// =============================================================================
// CWE-94: Code Injection (程式碼注入 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_code_injection_vulnerabilities(PlatformInput req, lua_State *L, char *shellcode_buf, size_t page_size) {
    req.get_string = mock_injected_code;

    // -------------------------------------------------------------------------
    // Pattern 1: 外部輸入直接控制動態庫載入路徑 (Shared Object Injection)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    const char *library_path = req.get_string();
    // ❌ 漏洞：任意指定的 .so 檔將被載入，並在初始化時直接執行內部代碼
    void *handle = dlopen(library_path, RTLD_NOW);
    if (handle) { dlclose(handle); }


    // -------------------------------------------------------------------------
    // Pattern 2: 違反 W^X 規則，設定記憶體可寫可執行並直接調用指標執行 (Dynamic Code Execution)
    // -------------------------------------------------------------------------
    void *exec_mem = mmap(NULL, page_size, PROT_READ | PROT_WRITE, MAP_ANONYMOUS | MAP_PRIVATE, -1, 0);
    if (exec_mem != MAP_FAILED) {
        memcpy(exec_mem, shellcode_buf, page_size);

        // 核心區塊狀況隨即命中
        // ❌ 漏洞：使記憶體同時擁有可寫 (PROT_WRITE) 與可執行 (PROT_EXEC) 權限，隨後直接調用指標執行原生機器碼
        mprotect(exec_mem, page_size, PROT_READ | PROT_WRITE | PROT_EXEC);
        void (*func_ptr)() = (void (*)())exec_mem;
        func_ptr(); 
        
        munmap(exec_mem, page_size);
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 內嵌動態直譯器引擎的腳本注入 (Embedded Script Injection)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    const char *untrusted_script = req.get_string();
    // ❌ 漏洞：直接將外部傳入的命令丟給內嵌的 Lua/腳本直譯器執行，達成腳本層面的代碼執行
    luaL_dostring(L, untrusted_script);
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬外部惡意輸入
const char* mock_large_input() {
    // 故意返回長度大於 256 的字串，用來撐爆目標緩衝區
    return "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
           "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
           "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
           "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
           "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB";
}

// =============================================================================
// CWE-120: Buffer Copy without Checking Size of Input (缺陷案例測試 - C 語言)
// =============================================================================
void test_c_buffer_overflow_vulnerabilities() {
    const char *untrusted_src = mock_large_input();
    char dest_buffer[64];
    char stack_buffer[128];

    // -------------------------------------------------------------------------
    // Pattern 1: 經典的無限制複製危險函式 (Unbounded Copy Functions)
    // -------------------------------------------------------------------------
    // ❌ 漏洞：gets 完全不看空間大小，早已被 C 標準庫廢棄
    // 核心區塊狀況隨即命中
    gets(stack_buffer); 

    // ❌ 漏洞：strcpy 會一直複製直到遇到 \0，直接把 64 位元組的 dest_buffer 撐爆
    // 核心區塊狀況隨即命中
    strcpy(dest_buffer, untrusted_src); 

    // ❌ 漏洞：strcat 在既有字串後方繼續拼街，同樣完全不計算目的端殘餘邊界
    // 核心區塊狀況隨即命中
    strcat(dest_buffer, untrusted_src);


    // -------------------------------------------------------------------------
    // Pattern 2: 使用 sprintf 的 %s 進行格式化拼接
    // -------------------------------------------------------------------------
    char path_buffer[128];
    // ❌ 漏洞：sprintf 遇到 %s 時等同於 strcpy，完全不限制寫入上限
    // 核心區塊狀況隨即命中
    sprintf(path_buffer, "/var/log/%s.log", untrusted_src);


    // -------------------------------------------------------------------------
    // Pattern 3: 邏輯錯誤！將限制長度設為來源大小（strlen(src)）
    // -------------------------------------------------------------------------
    char fixed_dest[32];
    
    // ❌ 漏洞：開發者誤以為傳入長度就安全，但傳入的是來源長度，這讓 strncpy 直接退化成 strcpy
    // 核心區塊狀況隨即命中
    strncpy(fixed_dest, untrusted_src, strlen(untrusted_src)); 

    // ❌ 漏洞：memcpy 犯了同樣的邏輯錯誤，指定複製大小為超大的來源大小，導致目的端越界寫入
    // 核心區塊狀況隨即命中
    memcpy(fixed_dest, untrusted_src, strlen(untrusted_src)); 
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬內嵌式 Web 伺服器或 CGI 接收請求的資料結構
typedef struct {
    const char* (*get_upload_filename)();
    const char* (*get_header)(const char* name);
} HttpRequest;

const char* mock_dangerous_filename() {
    // 惡意檔案：企圖上傳一個具有可執行權限的 Shell 腳本到 Web 目錄
    return "backdoor.sh";
}

const char* mock_spoofed_content_type() {
    // 攻擊者手動竄改的 Content-Type 標頭
    return "image/jpeg";
}

// =============================================================================
// CWE-434: Unrestricted Upload of File with Dangerous Type (缺陷案例測試 - C 語言)
// =============================================================================
void test_c_file_upload_vulnerabilities(HttpRequest req) {
    req.get_upload_filename = mock_dangerous_filename;
    req.get_header = mock_spoofed_content_type;

    char file_save_path[256];
    char file_content_buffer[1024];

    // -------------------------------------------------------------------------
    // Pattern 1: 盲目信任並拼接外部傳入的檔名，完全沒有進行任何副檔名檢查
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    const char *uploaded_name = req.get_upload_filename();
    
    // ❌ 漏洞：直接將攻擊者指定的 "backdoor.sh" 拼接進網頁執行根目錄下
    sprintf(file_save_path, "/www/htdocs/uploads/%s", uploaded_name);
    FILE *fp1 = fopen(file_save_path, "wb");
    if (fp1 != NULL) {
        // 寫入上傳的惡意內容...
        fclose(fp1);
    }


    // -------------------------------------------------------------------------
    // Pattern 2: 盲目信任用戶端可以任意偽造的 Content-Type 欄位
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    const char *content_type = req.get_header("Content-Type");
    
    // ❌ 漏洞：只比對了網頁標頭，如果攻擊者上傳一個腳本但在 HTTP 標頭寫 image/jpeg 就能直接繞過
    if (strcmp(content_type, "image/jpeg") == 0) {
        char *target_dest = "/www/htdocs/images/avatar.jpg";
        FILE *fp2 = fopen(target_dest, "wb");
        if (fp2 != NULL) {
            // 寫入惡意內容，導致實質上在圖片區寫入了可執行檔
            fclose(fp2);
        }
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 採用不安全的「黑名單」不完全過濾
    // -------------------------------------------------------------------------
    const char *bad_filename = req.get_upload_filename(); // 拿到 "backdoor.sh"

    // 核心區塊狀況隨即命中
    // ❌ 漏洞：該設備只防禦了傳統的 .cgi 擴充副檔名，卻將其他有執行權限的（如 .sh）直接放行
    if (strstr(bad_filename, ".cgi") != NULL) {
        printf("Upload block: CGI scripts are not allowed!\n");
    } else {
        // 核心區塊狀況隨即命中
        // 攻擊者成功讓含有 .sh 的檔案通過漏洞條件，並直接建立該危險實體檔案
        FILE *fp3 = fopen(bad_filename, "wb");
        if (fp3 != NULL) {
            fclose(fp3);
        }
    }
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    int id;
    char name[32];
} UserSession;

// =============================================================================
// CWE-476: NULL Pointer Dereference (空指標解引用 缺陷案例測試 - C 語言)
// =============================================================================

// -------------------------------------------------------------------------
// Pattern 3: 函式內部直接解引用傳入的指標參數，完全沒有進行防禦性檢查
// -------------------------------------------------------------------------
// 核心區塊狀況隨即命中
void process_user_session(UserSession *session) {
    // ❌ 漏洞：完全沒檢查 session 是否為 NULL，外部若傳入空指標將導致系統直接崩潰
    int current_id = session->id; 
    printf("Processing session for user ID: %d\n", current_id);
}

void test_c_null_pointer_vulnerabilities(const char *user_input) {
    
    // -------------------------------------------------------------------------
    // Pattern 1: 未檢查記憶體配置結果，直接對指標進行寫入
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    UserSession *my_session = (UserSession *)malloc(sizeof(UserSession));
    
    // ❌ 漏洞：在記憶體耗盡（OOM）的情況下，malloc 會傳回 NULL，此處直接寫入會觸發核心崩潰
    my_session->id = 1001; 
    strcpy(my_session->name, "Admin");


    // -------------------------------------------------------------------------
    // Pattern 2: 標準函式（如 getenv、strchr）尋找失敗傳回 NULL，未校驗便直接存取
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    char *path_env = getenv("PATH_CONFIG");
    
    // ❌ 漏洞：若環境變數 "PATH_CONFIG" 不存在，path_env 為 NULL，存取 [0] 索引引發越界崩潰
    if (path_env[0] == '/') {
        printf("Absolute path detected.\n");
    }

    // 核心區塊狀況隨即命中
    char *delim = strchr(user_input, ':');
    
    // ❌ 漏洞：若 user_input 中不包含冒號，delim 會是 NULL，直接對其解引用會發生錯誤
    *delim = '\0'; 


    // 呼叫測試 Pattern 3
    UserSession *null_trigger = NULL;
    process_user_session(null_trigger);
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#if defined(__has_include) && __has_include(<alloca.h>)
#include <alloca.h>
#endif

// 模擬外部輸入獲取結構
typedef struct {
    int (*get_int)();
} InputProvider;

int mock_huge_user_int() {
    // 惡意輸入：一個極大的長度，用來撐爆堆疊空間
    return 9999999;
}

// =============================================================================
// CWE-121: Stack-based Buffer Overflow (缺陷案例測試 - C 語言)
// =============================================================================

// -------------------------------------------------------------------------
// Pattern 1: 本地固定大小堆疊緩衝區的邊界溢位寫入
// -------------------------------------------------------------------------
// 核心區塊狀況隨即命中
void test_stack_write_overflow(const char *untrusted_input, int socket_fd, int user_defined_len) {
    char stack_buffer[32];
    
    // ❌ 漏洞：若輸入大於 32 位元組，直接覆蓋當前函式的返回位址，引發控制流劫持
    strcpy(stack_buffer, untrusted_input);

    // ❌ 漏洞：read 的長度參數由外部傳入，若大於 32 將在堆疊引發越界寫入
    read(socket_fd, stack_buffer, user_defined_len);
}

void test_c_stack_overflow_vulnerabilities(FILE *stream, InputProvider req) {
    req.get_int = mock_huge_user_int;

    // -------------------------------------------------------------------------
    // Pattern 2: 使用 scanf / fscanf 讀取至堆疊，卻使用未設限的 %s 格式化字串
    // -------------------------------------------------------------------------
    char input_buf[16];

    // 核心區塊狀況隨即命中
    // ❌ 漏洞：scanf 遇到空白才停止，使用者輸入超長字串會直接在堆疊上向後肆虐
    scanf("%s", input_buf);

    // 核心區塊狀況隨即命中
    // ❌ 漏洞：fscanf 面臨同樣的問題，完全沒有限制最大讀取寬度
    fscanf(stream, "%s", input_buf);


    // -------------------------------------------------------------------------
    // Pattern 3: 在堆疊上使用由外部控制大小的 C99 可變長度陣列 (VLA) 或 alloca()
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    int calculated_size = req.get_int();

    // ❌ 漏洞：這是配置在堆疊上的可變長度陣列(VLA)。若大小極大，會瞬間越界造成 Stack Overflow 崩潰
    char vla_buffer[calculated_size]; 
    vla_buffer[0] = 'A';

    // 核心區塊狀況隨即命中
    // ❌ 漏洞：alloca 直接在堆疊框架上切出空間，沒有邊界防護，大數值會毀滅相鄰的堆疊頁面
    #if defined(__linux__) || defined(__APPLE__)
    void *dynamic_stack_ptr = alloca(calculated_size);
    #endif
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// =============================================================================
// 基礎環境與結構體宣告
// =============================================================================

// 模擬一個開源 C 語言 JSON 解析器結構 (如 cJSON)
typedef struct cJSON {
    int valueint;
    char *valuestring;
} cJSON;

cJSON* cJSON_Parse(const char *value) { return (cJSON*)malloc(sizeof(cJSON)); }
cJSON* cJSON_GetObjectItemCaseSensitive(const cJSON *object, const char *string) { 
    static cJSON mock_item = { .valueint = 99999, .valuestring = "payload" };
    return &mock_item; 
}

// 模擬包含指標的物件結構（不安全的二進位序列化物件）
typedef struct {
    int object_id;
    char *callback_function_ptr; 
} SerializedPayload;

// 模擬自訂序列化節點結構（用於 Pattern 3）
typedef struct CustomNode {
    int type;
    struct CustomNode *next_node;
} CustomNode;

// 模擬網路接收
int recv(int sockfd, void *buf, size_t len, int flags) { return 0; }

// =============================================================================
// CWE-502: Pattern 3 - 自訂序列化解析器的遞迴未校驗漏洞
// =============================================================================
// 核心區塊狀況隨即命中 (完美符合 Pattern 3 語法)
void recursive_parse_custom_object(CustomNode *node) {
    if (node == NULL) return;

    // ❌ 漏洞：不安全的反序列化狀態機。若惡意序列化資料建立了一個無限循環或極深的巢狀鏈结，
    // 會直接耗盡系統堆疊空間（Stack Exhaustion）導致崩潰。
    recursive_parse_custom_object(node->next_node);
}

// =============================================================================
// CWE-502: Pattern 1 & Pattern 2 缺陷案例測試
// =============================================================================
void test_c_deserialization_vulnerabilities(int socket_fd, FILE *file_stream, const char *untrusted_json_str) {
    
    // -------------------------------------------------------------------------
    // Pattern 1: 將外部直接流入的二進位序列化資料，直接讀入含有指標的結構體
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (網路接收情境)
    SerializedPayload *payload = (SerializedPayload *)malloc(sizeof(SerializedPayload));
    recv(socket_fd, payload, sizeof(SerializedPayload), 0);
    // ❌ 攻擊者可以自由控制二進位資料中的 callback_function_ptr 欄位
    payload->callback_function_ptr = "malicious_address"; 

    // 核心區塊狀況隨即命中 (檔案讀取情境)
    SerializedPayload *disk_payload = (SerializedPayload *)malloc(sizeof(SerializedPayload));
    fread(disk_payload, sizeof(SerializedPayload), 1, file_stream);
    disk_payload->callback_function_ptr = "malicious_address_2";


    // -------------------------------------------------------------------------
    // Pattern 2: 盲目信任 JSON/XML 等反序列化文本資料中的陣列長度、配置欄位
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    cJSON *json = cJSON_Parse(untrusted_json_str);
    
    // 核心區塊狀況隨即命中 (利用反序列化長度進行記憶體分配)
    cJSON *length_item = cJSON_GetObjectItemCaseSensitive(json, "length");
    // ❌ 漏洞：反序列化時直接使用外部提供的長度值（例如攻擊者傳入 -1），
    // 導致整數溢位後配置出極小的 Heap 空間，隨後爆發 Heap 溢位
    char *data_pool = (char *)malloc(length_item->valueint);

    // 核心區塊狀況隨即命中 (利用反序列化型態作為陣列索引)
    cJSON *type_item = cJSON_GetObjectItemCaseSensitive(json, "type");
    int global_array[100];
    // ❌ 漏洞：直接拿反序列化出來的型態/索引欄位進行記憶體存取，造成越界寫入
    global_array[type_item->valueint] = 502;


    // -------------------------------------------------------------------------
    // 觸發探針執行
    // -------------------------------------------------------------------------
    CustomNode *mock_node = (CustomNode *)malloc(sizeof(CustomNode));
    recursive_parse_custom_object(mock_node);
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬外部輸入獲取結構
typedef struct {
    int (*get_int)();
    const char* (*get_string)();
} NetworkProvider;

int mock_attacker_count() {
    // 惡意輸入：大數值，用來觸發 32 位元整數溢位 (例如 2^30，相乘乘 4 就會變成 0)
    return 1073741825; 
}

const char* mock_large_str() {
    return "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";
}

// =============================================================================
// CWE-122: Heap-based Buffer Overflow (缺陷案例測試 - C 語言)
// =============================================================================
void test_c_heap_overflow_vulnerabilities(NetworkProvider req, int external_len, int malicious_offset) {
    req.get_int = mock_attacker_count;
    req.get_string = mock_large_str;

    // -------------------------------------------------------------------------
    // Pattern 1: Heap 緩衝區上的不安全無限制複製 (Unbounded Copy on Heap)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (strcpy)
    char *heap_str = (char *)malloc(32);
    if (heap_str != NULL) {
        // ❌ 漏洞：若來源字串長度大於 32，直接溢位並摧毀相鄰的 Heap 區塊
        strcpy(heap_str, req.get_string());
        free(heap_str);
    }

    // 核心區塊狀況隨即命中 (memcpy)
    char *heap_data = (char *)malloc(64);
    if (heap_data != NULL) {
        // ❌ 漏洞：長度參數由外部傳入，若 external_len 大於 64 將引發 Heap 越界寫入
        memcpy(heap_data, req.get_string(), external_len);
        free(heap_data);
    }


    // -------------------------------------------------------------------------
    // Pattern 2: 整數溢位導致分配空間過小 (Integer Overflow to Heap Overflow)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    int count = req.get_int(); 
    int total_size = count * sizeof(int); // ❌ 漏洞：相乘發生整數溢位繞回，total_size 變得很小 (如 4)
    
    int *heap_array = (int *)malloc(total_size); 
    if (heap_array != NULL) {
        // ❌ 漏洞：由於 heap_array 實際空間極小，迴圈寫入時立刻在 Heap 發生嚴重的越界寫入
        for (int i = 0; i < count; i++) {
            heap_array[i] = 99; 
        }
        free(heap_array);
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 指標步進計算錯誤導致 Heap 越界寫入 (Bad Pointer Arithmetic)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    char *chunk = (char *)malloc(128);
    if (chunk != NULL) {
        // ❌ 漏洞：未檢查 malicious_offset 是否大於 128 或小於 0，直接進行指標位移
        char *current_pos = chunk + malicious_offset;
        
        // ❌ 漏洞：直接解引用寫入，造成 Heap 越界寫入缺陷
        *current_pos = 'Z'; 
        free(chunk);
    }
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

// 模擬內嵌式 Web 或系統請求結構
typedef struct {
    int is_admin;
    void (*execute_action)(const char*);
    int (*get_int_param)(const char*);
    const char* (*get_str_param)(const char*);
} UserRequest;

void modify_system_setting(const char* setting) {
    // 敏感操作：修改系統核心設定
}

void allow_admin_access() {
    // 敏感操作：放行管理者專屬頁面/功能
}

void perform_user_action() {
    // 執行一般普通使用者操作
}

int check_auth(UserRequest r) {
    return 0; // 模擬驗證失敗
}

void mock_action(const char* cmd) {}

// =============================================================================
// CWE-863: Incorrect Authorization (授權錯誤 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_authorization_vulnerabilities(UserRequest req, int target_uid) {
    req.execute_action = mock_action;

    // -------------------------------------------------------------------------
    // Pattern 1: 授權檢查邏輯顛倒（先執行敏感操作，後檢查權限）
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (修改設定情境)
    modify_system_setting("DNS_SERVER=8.8.8.8");
    // ❌ 漏洞：已經完成敏感操作了才做權限判斷，此時傷害已造成
    if (req.is_admin == 0) {
        printf("Access Denied!\n");
    }

    // 核心區塊狀況隨即命中 (執行動作情境)
    req.execute_action("reboot");
    // ❌ 漏洞：先執行了動作，後續才做權限檢查
    if (check_auth(req) == 0) {
        printf("Unauthorized!\n");
    }


    // -------------------------------------------------------------------------
    // Pattern 2: 盲目信任外部請求帶來的參數（Client-Side Authorization Check）
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (整數參數情境)
    int user_is_admin = req.get_int_param("is_admin");
    // ❌ 漏洞：攻擊者可以直接在 HTTP 請求或封包中手動加入 is_admin=1 來繞過權限控制
    if (user_is_admin == 1) {
        allow_admin_access();
    }

    // 核心區塊狀況隨即命中 (字串參數情境)
    const char *user_role = req.get_str_param("role");
    // ❌ 漏洞：直接信任外部傳入的角色字串
    if (strcmp(user_role, "admin") == 0) {
        allow_admin_access();
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 特權撤銷（Privilege Dropping）未檢查傳回值
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    // ❌ 漏洞：在 Linux/Unix 系統中，如果遭遇系統資源限制，setuid 可能會執行失敗。
    // 如果沒有檢查傳回值，程式會誤以為已經降權，並以原本的 root 身份繼續執行後續的使用者代碼，
    // 這將導致嚴重提權風險。
    setuid(target_uid); 
    perform_user_action();
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬不可信的輸入來源結構
typedef struct {
    int (*get_int)();
    char* (*get_str)();
} InputProvider;

int mock_negative_input() { return -5; } // 惡意輸入：負數
char* mock_payload_input() { return "; rm -rf / ;"; } // 惡意輸入：特殊字元指令

// 模擬通訊協定封包表頭
typedef struct {
    int magic_number;
    int length; // 封包內部宣告的資料長度
} PacketHeader;

// =============================================================================
// CWE-20: Improper Input Validation (輸入驗證不當 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_input_validation_vulnerabilities(InputProvider req, char *packet_raw) {
    req.get_int = mock_negative_input;
    req.get_str = mock_payload_input;

    int global_table[100];
    char local_buffer[256];
    char dest_buffer[512];

    // -------------------------------------------------------------------------
    // Pattern 1: 未檢查數值邊界與正負號 (Missing Range & Signedness Check)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (陣列索引)
    int user_index = req.get_int();
    // ❌ 漏洞：完全沒檢查 user_index 是否小於 0 或大於 99，直接寫入導致記憶體任意位置損毀
    global_table[user_index] = 1024;

    // 核心區塊狀況隨即命中 (記憶體操作長度)
    int custom_size = req.get_int();
    // ❌ 漏洞：如果 custom_size 是負數，傳入 memset 會被轉型為極大的 size_t 負整數，引發 Segfault 崩潰
    memset(local_buffer, 0, custom_size);


    // -------------------------------------------------------------------------
    // Pattern 2: 未過濾危險字元或格式 (Missing Character/Format Sanitization)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (命令注入)
    char *untrusted_cmd = req.get_str();
    // ❌ 漏洞：直接將未驗證字元的字串傳給系統 Shell 執行，造成命令注入
    system(untrusted_cmd);

    // 核心區塊狀況隨即命中 (格式化字串漏洞)
    char *untrusted_format = req.get_str();
    // ❌ 漏洞：直接把外部輸入當成 printf 的第一個參數，攻擊者可用 %x 或 %n 洩漏與竄改 Stack 資料
    printf(untrusted_format);


    // -------------------------------------------------------------------------
    // Pattern 3: 盲目信任協議內部長度欄位 (Missing Protocol Length Validation)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    PacketHeader *header = (PacketHeader *)packet_raw;
    
    // ❌ 漏洞：直接從外部封包結構中取出長度欄位，卻沒有校驗該長度是否大於實際接收的緩衝區大小
    int embedded_len = header->length;
    
    // ❌ 漏洞：使用未經驗證的長度進行複製，極易引發越界讀取或 Heap/Stack 溢位
    memcpy(dest_buffer, packet_raw + sizeof(PacketHeader), embedded_len);
}

#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

void execute_firmware_update(const char* path) {
    // 敏感操作：寫入快閃記憶體
}

void write_hardware_register(int reg, int val) {
    // 敏感操作：控制底層 GPIO 或硬體暫存器
}

void process_untrusted_input() {
    // 處理不可信的用戶端輸入
}

// =============================================================================
// CWE-284: Improper Access Control (存取控制不當 缺陷案例測試 - C 語言)
// =============================================================================

// -------------------------------------------------------------------------
// Pattern 1: 完全遺漏存取控制檢查 (Missing Access Control Guard)
// -------------------------------------------------------------------------

// 核心區塊狀況隨即命中 (韌體更新情境)
void handle_update_request(const char* file_path) {
    // ❌ 漏洞：此為公開 API/函式，卻完全沒有呼叫 check_login() 或 verify_signature()
    // 任何內部或外部組件只要能調用到此函式，就能強制更新系統韌體
    execute_firmware_update(file_path);
}

// 核心區塊狀況隨即命中 (暫存器控制情境)
void set_device_voltage(int voltage) {
    // ❌ 漏洞：缺乏呼叫身分檢查（如確認目前是否為管理者狀態），直接允許更改硬體電壓
    write_hardware_register(0x3F40, voltage);
}


// -------------------------------------------------------------------------
// Pattern 2: 不安全的預設權限配置 (Weak Default Permissions)
// -------------------------------------------------------------------------
void save_system_secret(const char* secret_data) {
    // 核心區塊狀況隨即命中 (open 0666 情境)
    // ❌ 漏洞：使用 0666 建立金鑰檔案，這代表系統上的任何本機使用者（包括 low-privilege 的 guest）
    // 都可以任意讀取、篡改該金鑰
    int fd1 = open("/etc/app_secret.key", O_CREAT | O_WRONLY, 0666);
    if (fd1 != -1) {
        write(fd1, secret_data, 32);
        close(fd1);
    }

    // 核心區塊狀況隨即命中 (creat 0666 情境)
    // ❌ 漏洞：以 0666 模式建立敏感設定檔
    int fd2 = creat("/etc/global_config.conf", 0666);
    if (fd2 != -1) {
        close(fd2);
    }
}


// -------------------------------------------------------------------------
// Pattern 3: 未維持特權狀態一致性 / 不完整的降權 (Temporary Privilege Drop)
// -------------------------------------------------------------------------
void handle_user_session(uid_t low_privilege_uid) {
    // 核心區塊狀況隨即命中
    // ❌ 漏洞：seteuid() 只會更改「有效使用者 ID (EUID)」，而原本的「真實使用者 ID (RUID)」依然是 root。
    // 如果隨後執行的 process_untrusted_input() 存在其他漏洞（如 Buffer Overflow），
    // 攻擊者可以透過 shellcode 重新呼叫 seteuid(0) 輕鬆切回 root 權限，造成沙盒逃逸。
    // 正確做法應使用 setuid() 進行永久降權。
    seteuid(low_privilege_uid);
    
    process_untrusted_input();
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <sys/socket.h>

// 模擬含有隱式 Padding 的結構體
typedef struct {
    char type;     // 1 byte
                   // ❌ 隱式填補 (Padding): 3 bytes，編譯器為了對齊會留空，這段空間會殘留之前的記憶體垃圾
    int data_len;  // 4 bytes
} ResponsePacket;

// 模擬內核/系統調用複製
long copy_to_user(void *to, const void *from, unsigned long n) {
    return 0;
}

// =============================================================================
// CWE-200: Exposure of Sensitive Information (資訊洩漏 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_info_disclosure_vulnerabilities(int client_fd, void *user_space_ptr) {
    
    // -------------------------------------------------------------------------
    // Pattern 1: 結構體未全清空即發送導致記憶體殘留外洩 (Padding / Uninitialized Leak)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (網路發送)
    ResponsePacket pkt;
    pkt.type = 'A';
    pkt.data_len = 100;
    // ❌ 漏洞：pkt 沒有經過 memset 初始化，結構體中的 3 位元組對齊空白區（Padding）
    // 包含的是 Stack 上先前的殘留資料（可能包含其他函式的區域變數或指標），直接 write 會將其洩漏給外圍
    write(client_fd, &pkt, sizeof(ResponsePacket));

    // 核心區塊狀況隨即命中 (內核空間向用戶空間複製)
    ResponsePacket kernel_pkt;
    kernel_pkt.type = 'B';
    kernel_pkt.data_len = 200;
    // ❌ 漏洞：常見於作業系統驅動程式漏洞，直接將未徹底初始化的內核結構體發給用戶態，導致核心洩漏
    copy_to_user(user_space_ptr, &kernel_pkt, sizeof(ResponsePacket));


    // -------------------------------------------------------------------------
    // Pattern 2: 敏感資料使用後未擦除就釋放 (Sensitive Data Remanence)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    char *session_key = (char *)malloc(32);
    if (session_key != NULL) {
        strncpy(session_key, "SUPER_SECRET_SESSION_KEY_12345", 31);
        // 使用金鑰進行加解密操作...
        
        // ❌ 漏洞：直接呼叫 free() 釋放動態記憶體，記憶體中的金鑰內容並不會被自動清空。
        // 下一個調用 malloc 的模組有可能重新分配到這塊記憶體，並直接讀取到這個殘留的金鑰。
        // 正確做法應該在 free 之前調用 secure_memzero 或 memset 清空。
        free(session_key);
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 詳細底層錯誤訊息/系統指標外洩 (Detailed Error / Pointer Exposure)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (洩漏系統底層錯誤)
    if (open("/etc/private_config", O_RDONLY) == -1) {
        char *err_msg = strerror(errno);
        // ❌ 漏洞：直接將系統內部錯誤（例如包含完整檔案路徑或系統特性的訊息）經由 Socket 回傳給不信任的用戶端
        send(client_fd, err_msg, strlen(err_msg), 0);
    }

    // 核心區塊狀況隨即命中 (洩漏內部記憶體指標)
    char log_buffer[128];
    int *internal_ptr = (int *)malloc(sizeof(int));
    if (internal_ptr != NULL) {
        // ❌ 漏洞：將原始記憶體指標位址（%p）格式化到輸出訊息中並傳給外部，
        // 這為攻擊者提供了繞過 ASLR (位址空間隨機化) 防禦所需的關鍵記憶體基底佈局資訊
        sprintf(log_buffer, "Error at address: %p", (void*)internal_ptr);
        send(client_fd, log_buffer, strlen(log_buffer), 0);
        free(internal_ptr);
    }
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬系統關鍵操作函式
void factory_reset_device() {
    // 敏感操作：清空所有快閃記憶體分割區
}

void change_admin_password(const char *pwd) {
    // 敏感操作：變更管理者密碼
}

void apply_network_config(const char *ip) {
    // 敏感操作：修改系統網路介面
}

void spawn_root_shell() {
    // 敏感操作：直接開啟具備 root 特權的終端機
}

// =============================================================================
// CWE-306: Missing Authentication for Critical Function (缺乏身分驗證 缺陷案例測試)
// =============================================================================
void test_c_missing_authentication_vulnerabilities(const char *incoming_cmd, int opcode, const char *new_password) {
    
    // -------------------------------------------------------------------------
    // Pattern 1: 控制流程直接呼叫關鍵功能而無認證攔截 (Missing Guard in Control Flow)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中 (字串指令情境)
    if (strcmp(incoming_cmd, "FACTORY_RESET") == 0) {
        // ❌ 漏洞：系統收到網路指令後，直接判斷字串就去執行工廠重設，
        // 完全沒有檢查該連線或發送者是否具備合法的管理者登入身分
        factory_reset_device();
    }

    // 核心區塊狀況隨即命中 (代碼數字情境)
    if (opcode == 0x99) {
        // ❌ 漏洞：未經驗證直接允許透過控制封包變更管理員密碼
        change_admin_password(new_password);
    }


    // -------------------------------------------------------------------------
    // Pattern 2: 關鍵操作函式未綁定或驗證認證狀態 (Unverified Session/State Linkage)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    // ❌ 漏洞：此函式作為對外的 API 或 CGI 處理進入點，內部卻只接收了 IP 參數。
    // 由於它缺乏對當前使用者工作階段（Session）或權限憑證的校驗機制，
    // 導致任何惡意客戶端只要建構出合法的參數格式傳入，就能任意修改系統網路組態。
    void update_system_ip(char *new_ip) {
        apply_network_config(new_ip);
    }

    // 模擬調用
    update_system_ip("192.168.1.1");


    // -------------------------------------------------------------------------
    // Pattern 3: 除錯或後門指令完全免認證 (Bypass via Hardcoded Debug/Backdoor)
    // -------------------------------------------------------------------------
    // 核心區塊狀況隨即命中
    if (strcmp(incoming_cmd, "DEBUG_ROOT") == 0) {
        // ❌ 漏洞：程式碼中殘留了開發測試用的「超級指令」，比對成功後直接賦予系統最高存取權限（Root Shell），
        // 這種邏輯完全繞過了標準的帳號密碼認證機制，常被駭客用來當作隱藏後門。
        spawn_root_shell();
    }
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬 libcurl 函式庫結構與常數
typedef void CURL;
#define CURLOPT_URL 10002

CURL* curl_easy_init() { return (CURL*)1; }
void curl_easy_setopt(CURL *curl, int option, const void *param) {}
void curl_easy_perform(CURL *curl) {}
void curl_easy_cleanup(CURL *curl) {}

// 模擬不可信的輸入來源結構
typedef struct {
    char* (*get_str)();
} InputProvider;

char* mock_ssrf_url() { return "file:///etc/passwd"; } // 惡意輸入 1：讀取本地檔案
char* mock_ssrf_host() { return "127.0.0.1:6379"; }   // 惡意輸入 2：探測內網 Redis
char* mock_ssrf_crlf() { return "v1?param=1 HTTP/1.1\r\nHost: evil.com\r\n\r\n"; } // 惡意輸入 3：協定走私

// =============================================================================
// CWE-918: Server-Side Request Forgery (SSRF 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_ssrf_vulnerabilities(InputProvider req) {
    CURL *curl = curl_easy_init();
    if (!curl) return;

    char url_buffer[512];

    // -------------------------------------------------------------------------
    // Pattern 1: 完全信任外部輸入的完整 URL (Full URL Control)
    // -------------------------------------------------------------------------
    req.get_str = mock_ssrf_url;
    // 核心區塊狀況隨即命中
    char *user_url = req.get_str();
    
    // ❌ 漏洞：直接將使用者傳入的字串當作 URL 請求目標。
    // 如果攻擊者傳入 "file:///etc/passwd" 或 "http://169.254.169.254/"（雲端環境元數據），
    // 伺服器將會代替攻擊者去讀取機密檔案或內部基礎設施。
    curl_easy_setopt(curl, CURLOPT_URL, user_url);
    curl_easy_perform(curl);


    // -------------------------------------------------------------------------
    // Pattern 2: 接受外部輸入拼接主機名或 IP (Host/IP Injection)
    // -------------------------------------------------------------------------
    req.get_str = mock_ssrf_host;
    // 核心區塊狀況隨即命中
    char *user_host = req.get_str();
    
    // ❌ 漏洞：雖然限制了 http 前綴，但主機名稱（Host）由使用者完全控制。
    // 攻擊者傳入 "127.0.0.1:6379" 或內部開發機 IP，會將伺服器作為跳板，繞過防火牆限制對內網進行通訊埠掃描。
    sprintf(url_buffer, "http://%s/api/v1/data", user_host);
    
    curl_easy_setopt(curl, CURLOPT_URL, url_buffer);
    curl_easy_perform(curl);


    // -------------------------------------------------------------------------
    // Pattern 3: 路徑參數未過濾 CR-LF 導致協定篡改 (Protocol Manipulation via CR-LF)
    // -------------------------------------------------------------------------
    req.get_str = mock_ssrf_crlf;
    // 核心區塊狀況隨即命中
    char *user_path = req.get_str();
    
    // ❌ 漏洞：雖然指定了內部信任的伺服器，但在拼接 URL 後半段 Path 時完全沒有驗證特殊字元。
    // 若輸入中含有 \r\n，會導致產生的 HTTP 請求封包被提前截斷並注入惡意 Header，進而產生 HTTP 請求走私或控制其他純文字協議。
    sprintf(url_buffer, "http://internal-service.local/%s", user_path);
    
    curl_easy_setopt(curl, CURLOPT_URL, url_buffer);
    curl_easy_perform(curl);

    curl_easy_cleanup(curl);
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

// 模擬不可信的輸入來源結構
typedef struct {
    char* (*get_str)();
} InputProvider;

char* mock_injection_input1() { return "8.8.8.8; rm -rf /"; }       // 惡意輸入 1：命令分號截斷
char* mock_injection_input2() { return "filename.txt && id"; }       // 惡意輸入 2：邏輯運算子注入
char* mock_injection_input3() { return "test_file; uname -a"; }      // 惡意輸入 3：Shell 執行注入

// =============================================================================
// CWE-77: Command Injection (命令注入 缺陷案例測試 - C 語言)
// =============================================================================
void test_c_command_injection_vulnerabilities(InputProvider req) {
    char cmd_buffer[1024];
    extern char **environ;

    // -------------------------------------------------------------------------
    // Pattern 1: 直接將外部字串拼接進 system() / popen() 執行
    // -------------------------------------------------------------------------
    req.get_str = mock_injection_input1;
    // 核心區塊狀況隨即命中 (system 情境)
    char *user_ip = req.get_str();
    
    // ❌ 漏洞：直接將使用者輸入用 sprintf 拼接到 ping 指令中。
    // 如果傳入 "8.8.8.8; rm -rf /"，Shell 就會依序執行兩條獨立的命令，造成系統被破壞。
    sprintf(cmd_buffer, "ping -c 4 %s", user_ip);
    system(cmd_buffer);


    // 核心區塊狀況隨即命中 (popen 情境)
    req.get_str = mock_injection_input2;
    char *file_name = req.get_str();
    
    // ❌ 漏洞：使用 popen 讀取文件狀態，同樣會喚醒底層 Shell，
    // 傳入 "filename.txt && id" 將會直接在伺服器端觸發 id 指令並回傳結果。
    sprintf(cmd_buffer, "ls -l %s", file_name);
    FILE *fp = popen(cmd_buffer, "r");
    if (fp) {
        pclose(fp);
    }


    // -------------------------------------------------------------------------
    // Pattern 2: 使用 strcat 進行無過濾的指令串接 (String Concatenation Injection)
    // -------------------------------------------------------------------------
    req.get_str = mock_injection_input1;
    // 核心區塊狀況隨即命中
    char *tail_input = req.get_str();
    
    // ❌ 漏洞：即使基底指令寫死，使用 strcat 動態追加不信任的字串到尾端，
    // 只要沒有對特殊符號（;, |, &）做檢查或白名單過濾，就會產生一樣的命令注入缺陷。
    strcpy(cmd_buffer, "/usr/bin/nslookup ");
    strcat(cmd_buffer, tail_input);
    system(cmd_buffer);


    // -------------------------------------------------------------------------
    // Pattern 3: 間接透過 `/bin/sh -c` 引發 Shell 呼叫 (Indirect Exec via Shell)
    // -------------------------------------------------------------------------
    req.get_str = mock_injection_input3;
    // 核心區塊狀況隨即命中
    char *exec_input = req.get_str();
    
    // ❌ 漏洞：雖然防範意識提升改用 execl()，但卻錯誤地將目標設為 "/bin/sh" 搭配 "-c"。
    // 這樣做實質上還是建立了一個完整的 Shell 解析環境來執行動態拼接的 cmd_buffer，
    // 攻擊者依然可以透過惡意特殊字元成功實現命令劫持。
    // 正確安全做法是直接執行具體程式（如 execl("/bin/cat", "cat", exec_input, NULL)）。
    sprintf(cmd_buffer, "cat /var/log/app/%s", exec_input);
    execl("/bin/sh", "sh", "-c", cmd_buffer, NULL);
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 模擬不可信的輸入來源結構
typedef struct {
    char* (*get_str)();
    int (*get_int)();
} InputProvider;

// 模擬使用者資料結構
typedef struct {
    int user_id;
    char username[32];
    char sensitive_token[64];
} UserProfile;

// 全局用戶快取陣列
UserProfile user_table[100];

// 模擬惡意輸入：目前的登入者是 ID 5，但他們故意請求 ID 99 的資料
char* mock_attacker_controlled_key() { return "99"; }
int mock_attacker_controlled_index() { return 99; }

// 模擬敏感的操作功能
void delete_profile_by_key(const char *key) {
    // 執行刪除特定 Key 的邏輯...
    printf("Profile for key %s deleted.\n", key);
}

// =============================================================================
// CWE-639: Authorization Bypass Through User-Controlled Key (缺陷案例測試 - C 語言)
// =============================================================================
void test_c_idor_vulnerabilities(InputProvider req, int current_session_uid) {
    char path_buffer[256];

    // -------------------------------------------------------------------------
    // Pattern 1: 直接將外部 ID 拼接為檔案路徑讀寫 (Direct File Path Insecure Reference)
    // -------------------------------------------------------------------------
    req.get_str = mock_attacker_controlled_key;
    // 核心區塊狀況隨即命中
    char *input_user_id = req.get_str();
    
    // ❌ 漏洞：程式直接使用了從前端或網路封包拿到的 input_user_id 拼接到路徑。
    // 雖然目前的 session 是 low-privileged 的 current_session_uid，但因為完全沒有
    // 檢查 input_user_id 是否等於 current_session_uid，導致任何登入用戶只要修改參數
    // 就能讀取到任意其他用戶的隱私設定檔案。
    sprintf(path_buffer, "/var/config/user_%s.dat", input_user_id);
    FILE *fp = fopen(path_buffer, "r");
    if (fp) {
        // 讀取並洩漏資料...
        fclose(fp);
    }


    // -------------------------------------------------------------------------
    // Pattern 2: 使用外部控制的索引值直接讀取陣列 (Array Indexing via User Input)
    // -------------------------------------------------------------------------
    req.get_int = mock_attacker_controlled_index;
    // 核心區塊狀況隨即命中
    int requested_index = req.get_int();
    
    // ❌ 漏洞：直接將外部傳入的整數當作 user_table 的 Array Index。
    // 沒有加入「當前登入者是否等於該索引擁有者」的權限邏輯 (例如：if (requested_index != current_session_uid) 拒絕)
    // 導致嚴重的垂直/水平越權，攻擊者可以自由遍歷（Enumerate）整個記憶體陣列。
    UserProfile target_user = user_table[requested_index];
    printf("Fetched Username: %s\n", target_user.username);


    // -------------------------------------------------------------------------
    // Pattern 3: 資料移除/更新操作缺乏權限關聯校驗 (Unvalidated Key Operation)
    // -------------------------------------------------------------------------
    req.get_str = mock_attacker_controlled_key;
    // 核心區塊狀況隨即命中
    char *target_key = req.get_str();
    
    // ❌ 漏洞：呼叫了關鍵的 delete_profile_by_key() 功能。
    // 此函式只接收了 target_key，在整個調用鏈中，開發者完全沒有將 current_session_uid 
    // 傳進去作為權限審查的依據，導致任何人只要知道目標的 Key 值，就可以越權刪除他人的設定。
    delete_profile_by_key(target_key);
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <malloc.h>
#else
#include <alloca.h>
#endif

// 模擬不可信的輸入來源結構
typedef struct {
    int (*get_int)();
} InputProvider;

// 模擬惡意輸入：攻擊者傳入極大的數值企圖耗盡資源
int mock_huge_resource_size() { return 2147483647; } // INT_MAX
void process_packet_data(int index) { /* 模擬處理 */ }

// =============================================================================
// CWE-770: Resource Allocation Without Limits (缺陷案例測試 - C 語言)
// =============================================================================
void test_c_resource_allocation_vulnerabilities(InputProvider req) {
    
    // -------------------------------------------------------------------------
    // Pattern 1: 未限制上限的動態記憶體分配 (Unbounded Heap Allocation)
    // -------------------------------------------------------------------------
    req.get_int = mock_huge_resource_size;
    // 核心區塊狀況隨即命中 (malloc 情境)
    int dynamic_size = req.get_int();
    
    // ❌ 漏洞：程式直接拿 dynamic_size 去做 malloc。
    // 當攻擊者傳入極大的數值時，系統可能因為記憶體不足直接回傳 NULL。
    // 如果後續沒有嚴格檢查 NULL（或即使檢查了也會因為記憶體耗盡導致其他服務被 OOM Killer 砍掉），將引發 DoS。
    char *heap_buffer = (char *)malloc(dynamic_size);
    if (heap_buffer != NULL) {
        free(heap_buffer);
    }

    // 核心區塊狀況隨即命中 (calloc 情境)
    int element_count = req.get_int();
    // ❌ 漏洞：同樣未對元素數量做上限約束
    int *array_buffer = (int *)calloc(element_count, sizeof(int));
    if (array_buffer != NULL) {
        free(array_buffer);
    }


    // -------------------------------------------------------------------------
    // Pattern 2: 外部控制的迴圈迭代次數 (User-Controlled Loop Count)
    // -------------------------------------------------------------------------
    req.get_int = mock_huge_resource_size;
    // 核心區塊狀況隨即命中
    int loop_limit = req.get_int();
    
    // ❌ 漏洞：迴圈結束條件完全取決於外部傳入的 loop_limit。
    // 攻擊者傳入 20 億次，該執行緒就會在一段時間內無休止地狂飆 CPU，
    // 在單執行緒或資源有限的嵌入式系統中，這會直接導致整台設備卡死。
    for (int i = 0; i < loop_limit; i++) {
        process_packet_data(i);
    }


    // -------------------------------------------------------------------------
    // Pattern 3: 動態堆疊分配且長度不受控 (Unbounded Stack Allocation)
    // -------------------------------------------------------------------------
    req.get_int = mock_huge_resource_size;
    // 核心區塊狀況隨即命中 (變長陣列 VLA 情境)
    int stack_array_size = req.get_int();
    
    // ❌ 漏洞：C99 支援的變長陣列（Variable Length Array）。
    // 在堆疊（Stack）空間配置大容量記憶體是非常危險的，一般作業系統的執行緒堆疊只有 1MB ~ 8MB。
    // 當 stack_array_size 傳入幾十百萬時，一宣告就會立刻引發 Segment Fault (Stack Overflow) 崩潰。
    char stack_vla_buffer[stack_array_size];
    stack_vla_buffer[0] = 'A'; 


    // 核心區塊狀況隨即命中 (alloca 情境)
    int alloca_size = req.get_int();
    // ❌ 漏洞：使用 alloca 在堆疊上動態配置空間，一樣缺乏上限限制，極易引發安全災難
    char *alloca_buffer = (char *)alloca(alloca_size);
    if (alloca_buffer != NULL) {
        alloca_buffer[0] = 'B';
    }
}

#include <stdio.h>
#include <string.h>
#include <stdbool.h>

// 顯式宣告輔助函式，確保任何編譯器與 IDE 都 100% 認得
void grant_access(const char* username);
int verify_user_password(const char* password);

// =============================================================================
// CWE-287: Improper Authentication (身分驗證不當多場景全 Pattern 覆蓋測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 在 if 條件中使用 strcmp 進行敏感比對
bool authenticate_via_strcmp(const char* input_password) {
    const char* stored_password = "SuperSecurePassword123!";
    
    // ⚠️ 漏洞：strcmp 會因為逐字元比對時間不同而遭受時序攻擊（Timing Attack）
    if (strcmp(stored_password, input_password) == 0) {
        return true;
    }
    return false;
}

// ❌ 應該命中 Pattern 2: 呼叫了驗證函式，卻完全「忘記檢查回傳值」就直接執行登入成功
void login_workflow(const char* username, const char* input_password) {
    
    // ⚠️ 嚴重邏輯漏洞：呼叫了 verify，但後面緊接著執行 grant_access，完全沒有任何 if 檢查
    verify_user_password(input_password);
    grant_access(username);
}

// ❌ 應該命中 Pattern 3: 比對二進位 Key 時，長度錯誤地使用了 strlen
bool verify_binary_key(const unsigned char* saved_key, const unsigned char* user_key) {
    
    // ⚠️ 漏洞：memcmp 的長度傳入了 strlen。如果遇到 '\0' 會被惡意截斷繞過
    if (memcmp(saved_key, user_key, strlen((const char*)saved_key)) == 0) {
        return true;
    }
    return false;
}

// =============================================================================
// 補置宣告區：用來騙過編譯器，確保 100% 零語法錯誤 (No Compiler Warnings/Errors)
// =============================================================================
void grant_access(const char* username) {
    printf("Access granted to user: %s\n", username);
}

int verify_user_password(const char* password) {
    if (password != NULL && password[0] == 'A') {
        return 1;
    }
    return 0;
}

#include <stdio.h>
#include <stdlib.h>

// =============================================================================
// 補置 POSIX 宣告區：用來騙過編編器，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
typedef int uid_t;
typedef int gid_t;

int setuid(uid_t uid);
int seteuid(uid_t uid);
int setgid(gid_t gid);
uid_t getuid(void);
void do_sensitive_file_write(const char* path);

// =============================================================================
// CWE-269: Improper Privilege Management (權限管理不當多場景全 Pattern 覆蓋測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 呼叫 setuid 與 setgid 卻完全「忘記檢查回傳值」
void drop_privileges_unchecked(uid_t target_uid, gid_t target_gid) {
    
    // ⚠️ 漏洞：獨立呼叫，沒有將回傳值放入 if 條件中檢查
    setgid(target_gid);
    setuid(target_uid);
}

// ❌ 應該命中 Pattern 2: 臨時提升權限為 root (0) 後，執行敏感操作，卻忘記降權（特權洩漏）
void process_root_log(const char* path) {
    
    // 臨時將有效使用者提升為 root
    seteuid(0);

    // 執行敏感寫入
    do_sensitive_file_write(path);

    // ⚠️ 漏洞：函式結束了，卻完全沒有呼叫 seteuid(getuid()) 將權限切換回普通的非特權用戶
}

// ❌ 應該命中 Pattern 3: 錯誤的降權順序（先放棄 uid，導致 gid 無法變更）
void wrong_drop_order_workflow(gid_t normal_gid) {
    
    // ⚠️ 漏洞：先執行了 setuid 降回普通用戶。此時進程已經失去 root 特權
    setuid(getuid());

    // ⚠️ 由於已經是普通用戶，這一行緊鄰的 setgid 將會無條件失敗（Operation not permitted）
    setgid(normal_gid);
}

// =============================================================================
// 虛擬功能實作，維持 100% 編譯閉環
// =============================================================================
int setuid(uid_t uid) { return 0; }
int seteuid(uid_t uid) { return 0; }
int setgid(gid_t gid) { return 0; }
uid_t getuid(void) { return 1000; }
void do_sensitive_file_write(const char* path) {
    printf("Writing to: %s\n", path);
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// =============================================================================
// CWE-119: Improper Restriction of Operations within Bounds (廣義緩衝區溢位全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 使用不安全的 strcpy 與 strcat
void test_unsafe_string_copy(const char* user_input) {
    char local_buffer[16];
    
    // ⚠️ 漏洞：如果 user_input 長度大於 15 位元組，strcpy 會直接踩壞堆疊上的返回位址（Stack Smash）
    strcpy(local_buffer, user_input);

    // ⚠️ 漏洞：未經容量確認直接進行字串串接
    strcat(local_buffer, "!");
}

// ❌ 應該命中 Pattern 2: 使用不安全的 memcpy 與 sprintf
void test_unsafe_memory_copy(const void* raw_data, int incoming_len, const char* name) {
    char dest_buffer[32];
    char log_buffer[64];

    // ⚠️ 漏洞：直接信任傳入的 incoming_len。若長度大於 32，memcpy 將引發記憶體越界寫入
    memcpy(dest_buffer, raw_data, incoming_len);

    // ⚠️ 漏洞：sprintf 格式化輸出未限制長度，若 name 字串極長，將導致 log_buffer 溢位
    sprintf(log_buffer, "%s", name);
}

// ❌ 應該命中 Pattern 3: 未經邊界校驗的指標加法位移與陣列下標寫入
void test_unsafe_pointer_indexing(int* int_array, int offset, int val) {
    
    // ⚠️ 漏洞：指標加法後直接進行間接參照寫入，完全不確認 offset 是否在合法配置範圍內
    *(int_array + offset) = val;

    // ⚠️ 漏洞：陣列下標直接寫入
    int_array[offset] = val;
}

// =============================================================================
// 主函式入口：確保單檔完整閉環，0 語法錯誤 (No Compiler Warnings)
// =============================================================================
int main(int argc, char* argv[]) {
    int safe_array[5] = {1, 2, 3, 4, 5};
    
    if (argc > 1) {
        test_unsafe_string_copy(argv[1]);
        test_unsafe_memory_copy(argv[1], 100, argv[1]);
        test_unsafe_pointer_indexing(safe_array, 10, 999);
    }
    
    return 0;
}

#include <stdio.h>
#include <stdlib.h>

// 顯式宣告輔助函式，確保編譯器與 IDE 完全認得
void fake_db_connect(const char* connection_string);
void fake_initialize_crypto(const unsigned char* key, int key_len);

// =============================================================================
// CWE-798: Use of Hard-coded Credentials (使用寫死的身分憑證全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 將密碼與 API 金鑰字串內容直接硬編碼
void test_hardcoded_string_variables(void) {
    // ⚠️ 漏洞：字串內容完全對位規則，會被 Pattern 1 無條件攔截
    const char* default_password = "SuperAdminPassword2026!";
    char my_api_key[] = "AIzaSyA1234567890-B_ExampleKeyString";

    printf("Loading key: %s\n", my_api_key);
    (void)default_password; // 避免未使用的變數警告紅線
}

// ❌ 應該命中 Pattern 2: 呼叫了硬編碼金鑰初始化函式
void test_hardcoded_byte_keys(void) {
    unsigned char secret_aes_key[] = { 0x2B, 0x7E, 0x15, 0x16, 0x28, 0xAE, 0xD2, 0xA6 };

    // ⚠️ 漏洞：呼叫了高風險的金鑰初始化結構，會被 Pattern 2 的全引數模糊比對 (...) 精準捕獲
    fake_initialize_crypto(secret_aes_key, sizeof(secret_aes_key));
}

// ❌ 應該命中 Pattern 3: 直接內嵌寫有 password= 的常數字串
void test_hardcoded_inline_credentials(void) {
    // ⚠️ 漏洞：字串符合 ...password=... 的特徵，被 Pattern 3 完美攔截
    fake_db_connect("Server=10.0.0.5;User Id=admin;password=MySecretPassword999;");
}

// =============================================================================
// 補置宣告區與模擬實作：用來騙過編譯器，確保 100% 零語法錯誤 (No Compiler Warnings)
// =============================================================================
void fake_db_connect(const char* connection_string) {
    if (connection_string != NULL) {
        printf("Connected.\n");
    }
}

void fake_initialize_crypto(const unsigned char* key, int key_len) {
    if (key != NULL && key_len > 0) {
        printf("Crypto initialized.\n");
    }
}

int main(void) {
    test_hardcoded_string_variables();
    test_hardcoded_byte_keys();
    test_hardcoded_inline_credentials();
    return 0;
}

#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

// 顯式宣告輔助功能，確保編譯器不會報錯
void do_memory_buffer_write(void* buffer, int size);

// =============================================================================
// CWE-190: Integer Overflow or Wraparound (整數溢位與迴繞多場景全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 計算總大小時直接進行乘法，隨後用於 malloc
void test_malloc_overflow(int count, int item_size) {
    // ⚠️ 漏洞：若 count = 65537, item_size = 65536，乘法後在 32 位元整數下會迴繞成 65536
    // 導致 malloc 只配置了極小的空間，但在後續寫入時會踩壞堆積記憶體
    int total_bytes = count * item_size;
    
    void* buffer = malloc((size_t)total_bytes);
    if (buffer != NULL) {
        do_memory_buffer_write(buffer, total_bytes);
        free(buffer);
    }
}

// ❌ 應該命中 Pattern 2: 處理計數器或資料長度累加時，直接使用 +=
void test_accumulator_overflow(int incoming_chunk_size) {
    int current_total_size = INT_MAX - 10;

    // ⚠️ 漏洞：若 incoming_chunk_size 為 20，累加後 current_total_size 會溢位變成負數
    // 這將直接繞過隨後大於最大限制的檢查邏輯
    current_total_size += incoming_chunk_size;

    if (current_total_size > 100000) {
        printf("Error: Size exceeded limit!\n");
        return;
    }
    printf("Current size processed: %d\n", current_total_size);
}

// ❌ 應該命中 Pattern 3: 未經邊界限制的基礎加法偏移
void test_offset_overflow(int base_address, int user_offset) {
    // ⚠️ 漏洞：未檢查 user_offset 是否會導致 base_address 發生上限溢位
    int final_address = base_address + user_offset;
    
    printf("Calculated address: %d\n", final_address);
}

// =============================================================================
// 補置宣告區與主函式入口：確保單檔完整閉環，0 語法錯誤 (No Compiler Warnings)
// =============================================================================
void do_memory_buffer_write(void* buffer, int size) {
    if (buffer != NULL && size > 0) {
        printf("Writing data to allocated buffer of size %d\n", size);
    }
}

int main(int argc, char* argv[]) {
    // 呼叫測試方法以維持控制流完整性
    if (argc > 2) {
        int c = atoi(argv[1]);
        int s = atoi(argv[2]);
        test_malloc_overflow(c, s);
        test_accumulator_overflow(c);
        test_offset_overflow(1000, s);
    }
    return 0;
}

#include <stdio.h>
#include <stdlib.h>

// 顯式宣告輔助功能，確保編譯器與 IDE 100% 認得
void do_loop_payload(int index);

// =============================================================================
// CWE-400: Uncontrolled Resource Consumption (未控制的資源消耗全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 直接使用外部輸入的值來配置動態記憶體空間
void test_unbounded_memory_allocation(const char* user_input_size) {
    // ⚠️ 漏洞：將外部傳入的字串直接放入 malloc 中，符合 Pattern 1 特徵
    char* buffer = (char*)malloc((size_t)atoi(user_input_size));
    if (buffer != NULL) {
        buffer[0] = '\0';
        free(buffer);
    }
}

// ❌ 應該命中 Pattern 2: 迴圈上限直接內嵌外部輸入轉換，無最大上限卡控
void test_unbounded_cpu_loop(const char* user_input_count) {
    // ⚠️ 漏洞：直接將外部輸入作為迴圈的結束臨界值，符合 Pattern 2 特徵
    for (int i = 0; i < atoi(user_input_count); i++) {
        do_loop_payload(i);
    }
}

// ❌ 應該命中 Pattern 3: 在異常處理分支中，開啟檔案後直接 return 卻忘記關閉控制代碼（資源洩漏）
int test_file_descriptor_exhaustion(const char* file_path, int condition) {
    // 開啟檔案
    FILE* fp = fopen(file_path, "r");
    if (fp == NULL) {
        return -1;
    }

    // ⚠️ 漏洞：當 condition 成立時直接 return 0，完全沒有呼叫 fclose(fp)
    // 這會觸發 Pattern 3 的連續結構鎖定
    if (condition > 100) {
        return 0; 
    }

    fclose(fp);
    return 1;
}

// =============================================================================
// 補置宣告區與主函式入口：確保單檔完整閉環，0 語法錯誤 (No Compiler Warnings)
// =============================================================================
void do_loop_payload(int index) {
    (void)index; // 消除編譯器 unused parameter 警告
}

int main(int argc, char* argv[]) {
    if (argc > 2) {
        test_unbounded_memory_allocation(argv[1]);
        test_unbounded_cpu_loop(argv[2]);
        test_file_descriptor_exhaustion("test.txt", atoi(argv[1]));
    }
    return 0;
}

// =============================================================================
// CWE-912: Hidden Functionality (Hidden Functionality / Backdoor 100% Hit Test)
// =============================================================================
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

// 1. Hardcoded Magic Password Check (Should trigger)
int check_authentication(const char* password) {
    if (strcmp(password, "backdoor_secret_pass") == 0) {
        printf("Backdoor activated: Granting root privileges!\n");
        return 1;
    }
    
    if (strncmp(password, "admin_override_master", 21) == 0) {
        return 1;
    }

    return 0;
}

// 2. Secret Environment Variable Backdoor (Should trigger)
void check_environment_backdoor() {
    char* env_val = getenv("ENABLE_SECRET_BACKDOOR");
    if (env_val) {
        system("/bin/sh"); 
    }
}

// 3. Hardcoded Magic Constant Bypass (Should trigger)
void process_security_code(unsigned long code) {
    if (code == 0xBAADC0DE) {
        printf("Master override sequence accepted.\n");
    }
}

// Secure Control Group (Should NOT trigger)
int secure_authentication(const char* password, const char* db_password_hash) {
    if (strcmp(password, db_password_hash) == 0) {
        return 1;
    }
    return 0;
}

// =============================================================================
// CWE-829: Inclusion of Functionality from Untrusted Control Sphere (100% Hit Test)
// =============================================================================
#include <stdio.h>
#include <stdlib.h>

// --- Mocking OS Types and APIs for seamless Semgrep AST parsing ---
typedef void* HANDLE;
typedef void* HWND;
typedef const char* LPCSTR;
typedef const wchar_t* LPCWSTR;
typedef void* HMODULE;
struct STARTUPINFOA { int cb; };
struct PROCESS_INFORMATION { HANDLE hProcess; HANDLE hThread; };

HMODULE LoadLibraryA(LPCSTR lpLibFileName);
HMODULE LoadLibraryW(LPCWSTR lpLibFileName);
HMODULE LoadLibraryExA(LPCSTR lpLibFileName, HANDLE hFile, unsigned long dwFlags);
HMODULE LoadLibraryExW(LPCWSTR lpLibFileName, HANDLE hFile, unsigned long dwFlags);
void* dlopen(const char* filename, int flags);
FILE* popen(const char* command, const char* type);
int WinExec(LPCSTR lpCmdLine, unsigned int uCmdShow);
int CreateProcessA(LPCSTR lpApplicationName, char* lpCommandLine, void* lpProcessAttributes, void* lpThreadAttributes, int bInheritHandles, unsigned long dwCreationFlags, void* lpEnvironment, LPCSTR lpCurrentDirectory, struct STARTUPINFOA* lpStartupInfo, struct PROCESS_INFORMATION* lpProcessInformation);
int CreateProcessW(LPCWSTR lpApplicationName, wchar_t* lpCommandLine, void* lpProcessAttributes, void* lpThreadAttributes, int bInheritHandles, unsigned long dwCreationFlags, void* lpEnvironment, LPCWSTR lpCurrentDirectory, void* lpStartupInfo, void* lpProcessInformation);
int ShellExecuteA(HWND hwnd, LPCSTR lpOperation, LPCSTR lpFile, LPCSTR lpParameters, LPCSTR lpDirectory, int nShowCmd);
int ShellExecuteW(HWND hwnd, LPCWSTR lpOperation, LPCWSTR lpFile, LPCWSTR lpParameters, LPCWSTR lpDirectory, int nShowCmd);

// --- Test Cases ---

// 1. Dynamic Library Loading (Should trigger)
void test_library_loading() {
    LoadLibraryA("untrusted_plugin.dll");
    LoadLibraryW(L"third_party_mod.dll");
    LoadLibraryExA("modules\\addon.dll", NULL, 0);
    LoadLibraryExW(L"modules\\addon2.dll", NULL, 0);
    dlopen("libs/libpayload.so", 1);
}

// 2. Shell Command Execution (Should trigger)
void test_shell_execution() {
    system("updater.exe --silent");
    popen("cat /etc/passwd", "r");
    WinExec("calc.exe", 1);
}

// 3. Process Spawning (Should trigger)
void test_process_spawning() {
    struct STARTUPINFOA si = {0};
    struct PROCESS_INFORMATION pi = {0};
    
    CreateProcessA("bin\\worker.exe", NULL, NULL, NULL, 0, 0, NULL, NULL, &si, &pi);
    CreateProcessW(L"bin\\worker64.exe", NULL, NULL, NULL, 0, 0, NULL, NULL, NULL, NULL);
    ShellExecuteA(NULL, "open", "components\\installer.exe", NULL, NULL, 1);
    ShellExecuteW(NULL, L"open", L"components\\installer.exe", NULL, NULL, 1);
}

// Secure Control Group (Should NOT trigger)
void secure_code() {
    printf("Executing localized, safe functional routines.\n");
    const char* fake_path = "LoadLibraryA simulation text inside constant string only";
}

// =============================================================================
// CWE-1321: Attribute / Property Pollution (100% Hit Test)
// =============================================================================
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// --- Mocking C-style Dictionary / JSON Structures for Clean AST Parsing ---
typedef struct DictNode {
    char key[64];
    char value[128];
} DictNode;

typedef struct JSONObject {
    DictNode nodes[10];
    int count;
} JSONObject;

// Mocked API library functions
void json_object_set(JSONObject* obj, const char* key, const char* value) {
    // Mock implementation
}

void dict_set_property(JSONObject* obj, const char* key, const char* value) {
    // Mock implementation
}

DictNode* dict_get_node(JSONObject* obj, const char* key) {
    if (obj->count > 0) {
        return &(obj->nodes[0]);
    }
    return NULL;
}

// --- Test Cases ---

// 1. Explicit dangerous keywords (Should trigger)
void test_hardcoded_pollution(JSONObject* obj, const char* val) {
    json_object_set(obj, "__proto__", val);
    json_object_set(obj, "prototype", val);
    json_object_set(obj, "constructor", val);
    dict_set_property(obj, "__proto__", val);
}

// 2. Multi-level dynamic property access (Should trigger)
void test_nested_pollution(JSONObject* obj, const char* k1, const char* k2, const char* val) {
    DictNode* node = dict_get_node(obj, k1);
    if (node != NULL) {
        dict_set_property((JSONObject*)node, k2, val);
    }
}

// 3. Dynamic variable key injection (Should trigger)
void test_dynamic_key_pollution(JSONObject* obj, const char* userInputKey, const char* userInputValue) {
    dict_set_property(obj, userInputKey, userInputValue);
    json_object_set(obj, userInputKey, userInputValue);
}

// Secure Control Group: Only hardcoded safe strings (Should NOT trigger)
void secure_code(JSONObject* obj, const char* val) {
    json_object_set(obj, "username", val);
    dict_set_property(obj, "email", val);
}

// =============================================================================
// CWE-295: Improper Certificate Validation (100% Hit Test)
// =============================================================================
#include <stdio.h>
#include <stdlib.h>

#define FALSE 0
#define TRUE  1

// --- Mocking libcurl Structures ---
typedef void CURL;
typedef enum {
    CURLOPT_SSL_VERIFYPEER = 64,
    CURLOPT_SSL_VERIFYHOST = 81
} CURLoption;
int curl_easy_setopt(CURL *curl, CURLoption option, ...);

// --- Mocking OpenSSL Structures ---
typedef void X509_STORE_CTX;
typedef void SSL_CTX;
void SSL_CTX_set_verify(SSL_CTX *ctx, int mode, int (*callback)(int, X509_STORE_CTX *));

// --- Mocking GnuTLS Structures ---
typedef void* gnutls_session_t;
#define GNUTLS_VERIFY_DISABLE 1
void gnutls_ssl_set_verify_flags(gnutls_session_t session, unsigned int flags);


// --- Test Cases ---

// 1. Libcurl Insecure Options (Should trigger)
void test_curl_insecure(CURL *curl_handle) {
    curl_easy_setopt(curl_handle, CURLOPT_SSL_VERIFYPEER, 0);
    curl_easy_setopt(curl_handle, CURLOPT_SSL_VERIFYHOST, 0);
    
    curl_easy_setopt(curl_handle, CURLOPT_SSL_VERIFYPEER, FALSE);
    curl_easy_setopt(curl_handle, CURLOPT_SSL_VERIFYHOST, FALSE);
}

// 2. OpenSSL Callback Bypassing Verification (Should trigger)
int insecure_verify_callback(int preverify_ok, X509_STORE_CTX *x509_ctx) {
    // Hardcoded return 1 always approves invalid/expired certificates
    return 1; 
}

// 3. GnuTLS Disabling Verification Flag (Should trigger)
void test_gnutls_insecure(gnutls_session_t session) {
    gnutls_ssl_set_verify_flags(session, GNUTLS_VERIFY_DISABLE);
}


// Secure Control Group (Should NOT trigger)
int secure_verify_callback(int preverify_ok, X509_STORE_CTX *x509_ctx) {
    if (!preverify_ok) {
        printf("Certificate verification failed natively.\n");
        return 0; // Rejecting bad certs properly
    }
    return 1;
}

void test_secure_config(CURL *curl_handle, SSL_CTX *ssl_ctx, gnutls_session_t session) {
    curl_easy_setopt(curl_handle, CURLOPT_SSL_VERIFYPEER, 1);
    curl_easy_setopt(curl_handle, CURLOPT_SSL_VERIFYHOST, 2);
    
    curl_easy_setopt(curl_handle, CURLOPT_SSL_VERIFYPEER, TRUE);
    
    SSL_CTX_set_verify(ssl_ctx, 1, secure_verify_callback);
    gnutls_ssl_set_verify_flags(session, 0); // Default strict verification
}

// =============================================================================
// CWE-328: Use of Weak Cryptographic Hash (100% Hit Test)
// =============================================================================
#include <stdio.h>
#include <stdlib.h>

// --- Mocking OpenSSL Structures for Clean AST Parsing ---
typedef struct MD5_CTX_st { int dummy; } MD5_CTX;
typedef struct SHA_CTX_st { int dummy; } SHA_CTX;
typedef struct EVP_MD_st { int dummy; } EVP_MD;

unsigned char *MD5(const unsigned char *d, size_t n, unsigned char *md);
unsigned char *SHA1(const unsigned char *d, size_t n, unsigned char *md);

int MD5_Init(MD5_CTX *c);
int SHA1_Init(SHA_CTX *c);

const EVP_MD *EVP_md5(void);
const EVP_MD *EVP_sha1(void);
const EVP_MD *EVP_sha256(void);

// --- Mocking Custom C Generic Hasher ---
typedef struct GenericHasher {
    void (*init)(const char* name);
} GenericHasher;


// --- Test Cases ---

// 1. Legacy OpenSSL Direct Hash Call (Should trigger)
void test_direct_legacy_apis(const unsigned char *data, size_t len, unsigned char *output) {
    MD5(data, len, output);
    SHA1(data, len, output);
}

// 2. OpenSSL Context Initialization (Should trigger)
void test_context_init() {
    MD5_CTX md5_context;
    SHA_CTX sha1_context;
    
    MD5_Init(&md5_context);
    SHA1_Init(&sha1_context);
}

// 3. OpenSSL EVP High-Level Hash Identifiers (Should trigger)
void test_evp_identifiers() {
    const EVP_MD *md_md5 = EVP_md5();
    const EVP_MD *md_sha1 = EVP_sha1();
}

// 4. Custom C Library Call via Struct Function Pointer (Should trigger)
void test_custom_c_struct() {
    GenericHasher gh;
    gh.init("MD5");
    gh.init("SHA1");
}


// Secure Control Group (Should NOT trigger)
void test_secure_hash() {
    const EVP_MD *secure_md = EVP_sha256();
    
    GenericHasher gh;
    gh.init("SHA-256");
    gh.init("SHA-3");
}