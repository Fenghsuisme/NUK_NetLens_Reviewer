#include <iostream>
#include <string>
#include <sstream>
#include <vector>
#include <filesystem>
#include <fstream>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <cstdarg>

// =============================================================================
// CWE-79: Cross-Site Scripting (C++ 嵌入式 Web XSS 100% 命中測試)
// =============================================================================
class CplusplusWebXssTest {
public:
    // 1. C++ 標準串流輸出測試 (對應 Pattern Group 1)
    void renderStandardCout(std::string queryParam) {
        // 核心區塊狀況隨即命中：直接把參數流向 std::cout 輸出端
        std::cout << "Content-Type: text/html\r\n\r\n" << "<h2>Result: " << queryParam << "</h2>";
    }

    // 2. 通用自訂串流拼接 HTML 測試 (對應 Pattern Group 2)
    void renderCustomStream(std::string userInput) {
        std::stringstream htmlStream;
        // 核心區塊狀況隨即命中：利用串流操作將使用者輸入直接打入網頁標籤
        htmlStream << "<div>Data: " << userInput;
    }

    // 3. Web 控制器直接拼接 HTML 字串並返回測試 (對應 Pattern Group 3)
    std::string renderInlineHtml(std::string userInput) {
        // 核心區塊狀況隨即命中：函數內部直接透過運算子 + 拼接輸入並 Return
        return "<html><body><h1>Welcome, " + userInput + "</h1></body></html>";
    }
};

// =============================================================================
// CWE-89: SQL Injection (C++ 資料庫查詢 100% 命中測試)
// =============================================================================
class CppSqlInjectionTest {
public:
    // 1. 函數內部直接以加號 (+) 拼接 SQL 語句 (對應 Pattern Group 1)
    void getProductById(std::string productId) {
        // 核心區塊狀況隨即命中：函數接收輸入後，直接用 + 號拼裝 SQL
        std::string query = "SELECT * FROM products WHERE id = '" + productId + "'";
    }

    // 2. 利用 C++ 串流物件拼接 SQL 語句 (對應 Pattern Group 2)
    void updateAccountStatus(std::string username, int status) {
        std::stringstream sqlStream;
        // 核心區塊狀況隨即命中：直接把 username 串流進包含 SQL 語法的流中
        sqlStream << "UPDATE users SET status = 1 WHERE name = '" << username << "'";
    }

    // 3. 使用現代 C++20 / fmt 格式化函數 (對應 Pattern Group 3)
    void deleteUserRecord(std::string userEmail) {
        // 核心區塊狀況隨即命中：使用 std::format 代替安全參數化
        std::string sql1 = std::format("DELETE FROM accounts WHERE email = '{}'", userEmail);

        // 核心區塊狀況隨即命中：使用第三方庫 fmt::format 代替安全參數化
        std::string sql2 = fmt::format("INSERT INTO audit_logs VALUES ('{}')", userEmail);
    }

    // 4. 資料庫物件直接在呼叫端進行拼接查詢 (對應 Pattern Group 4)
    void executeDirectQuery(std::string userToken, MyDatabaseConnection db) {
        // 核心區塊狀況隨即命中：在 db.execute 內部參數直接進行字串拼接
        db.execute("SELECT * FROM sessions WHERE token = '" + userToken + "'");
        
        // 核心區塊狀況隨即命中：在 db.query 內部參數直接進行字串拼接
        db.query("SELECT uid FROM tokens WHERE val = '" + userToken + "'");
    }
};

// =============================================================================
// CWE-352: Cross-Site Request Forgery (C++ Web 框架防護關閉 100% 命中測試)
// =============================================================================
class CppCsrfProtectionTest {
public:
    // 1. 顯式關閉框架防護 (對應 Pattern Group 1)
    void disableCsrfMiddleware(AppInstance app, SecurityFilter* filter, WebConfig* config) {
        // 核心區塊狀況隨即命中：將啟用狀態設為 false
        app.registerFilter(std::make_shared<drogon::filters::CsrfFilter>(true, false));

        // 核心區塊狀況隨即命中：顯式調用成員函式關閉
        filter->setEnable(false);

        // 核心區塊狀況隨即命中：配置全域關閉
        config->setEnableCsrfProtection(false);
        config->disable_csrf();
    }

    // 2. 不安全的 Cookie SameSite 屬性配置 (對應 Pattern Group 2)
    void configureInsecureCookie(CookieInstance cookie) {
        // 核心區塊狀況隨即命中：SameSite 設為 None 會導致跨站請求攜帶 Cookie
        cookie.setSameSite("None");
        cookie.set_same_site("None");
    }
};

// =============================================================================
// CWE-862: Missing Authorization (敏感操作遺漏授權 100% 命中測試)
// =============================================================================
class UserManagementController {
public:
    // [缺陷案例] 1. 刪除使用者卻沒有呼叫任何權限檢查 (100% 命中)
    void delete_user(int userId) {
        // 核心區塊狀況隨即命中：完全沒有任何權限校驗就執行了敏感操作
        doDatabaseDelete(userId);
    }

    // [缺陷案例] 2. 變更使用者角色卻缺乏權限限制 (100% 命中)
    void update_role(std::string username, std::string role) {
        // 核心區塊狀況隨即命中：直接更新角色，內部空空如也
        doDatabaseUpdate(username, role);
    }
};

// =============================================================================
// CWE-787: Out-of-bounds Write (記憶體越界寫入 100% 命中測試)
// =============================================================================
class CppOutOfBoundsWriteTest {
public:
    // 1. 傳統陣列常數寫入特徵 (對應 Pattern Group 1)
    void staticArrayWrite() {
        int buffer[5];
        // 核心區塊狀況隨即命中：符合 宣告陣列 + 後續直接索引賦值 的特徵
        buffer[5] = 42; 
    }

    // 2. 不安全的指標連續遞增寫入 (對應 Pattern Group 2)
    void pointerArithmeticWrite(int* dest, int value) {
        // 核心區塊狀況隨即命中：經典的未檢查邊界快進寫入特徵
        *dest++ = value;
    }

    // 3. std::vector 不安全寫入 (對應 Pattern Group 3)
    void vectorUnsafeWrite(std::vector<int>& dataVec, int index, int value) {
        // 核心區塊狀況隨即命中：使用 [] 運算子，沒有任何邊界保護
        dataVec[index] = value;
    }
};

// =============================================================================
// CWE-22: Path Traversal (路徑遍歷 100% 命中測試)
// =============================================================================
class CppPathTraversalTest {
public:
    // 1. 在開檔時直接進行加號 (+) 拼接 (對應 Pattern Group 1)
    void inlineConcatenationOpen(std::string userInput) {
        std::string baseDir = "/var/www/uploads/";
        
        // 核心區塊狀況隨即命中：在建構子與 open 內直接拼接外部輸入
        std::ifstream file1(baseDir + userInput);
        
        std::ofstream file2;
        file2.open(baseDir + userInput);
    }

    // 2. 使用現代 C++ std::format 拼接路徑並開檔 (對應 Pattern Group 2)
    void formatConcatenationOpen(std::string filename) {
        std::fstream fs;
        // 核心區塊狀況隨即命中：利用格式化樣板隱式拼接了未過濾的路徑
        std::string fullPath = std::format("/data/users/{}", filename);
        
        fs.open(fullPath);
    }

    // 3. 先進行字串變數拼接，隨後開檔 (對應 Pattern Group 3)
    void variableConcatenationOpen(std::string filename) {
        std::string base = "/opt/app/resources/";
        // 核心區塊狀況隨即命中：先在區域變數完成拼接，稍後直接拿去開檔
        std::string targetPath = base + filename;
        
        std::ifstream inFile;
        inFile.open(targetPath);
    }
};

// 用於測試生命週期的結構體
struct DataNode {
    int value;
    std::string name;
};

// =============================================================================
// CWE-416: Use After Free (釋放後記憶體使用 100% 命中測試)
// =============================================================================
class CppUseAfterFreeTest {
private:
    int stateValue;

public:
    // 1. 單一物件釋放後寫入 (對應 Pattern Group 1)
    void rawPointerUAF() {
        DataNode* node = new DataNode();
        node->value = 10;
        
        delete node; // 記憶體已歸還給作業系統
        
        // 核心區塊狀況隨即命中：變數已釋放，此處寫入會引發未定義行為 (UAF)
        node->value = 20; 
    }

    // 2. 陣列釋放後索引寫入 (對應 Pattern Group 1)
    void arrayPointerUAF() {
        int* list = new int[5];
        list[0] = 100;
        
        delete[] list;
        
        // 核心區塊狀況隨即命中：釋放陣列後直接透過索引操作記憶體
        list[0] = 200;
    }

    // 3. 物件自殺（delete this）後的成員存取 (對應 Pattern Group 2)
    void objectSuicideUAF() {
        // 在某些非同步或參照計數框架中可能出現的錯誤實作
        delete this;
        
        // 核心區塊狀況隨即命中：物件本身已被解構，不能再變更其成員變數
        this->stateValue = 0; 
    }
};

// =============================================================================
// CWE-125: Out-of-bounds Read (記憶體越界讀取 缺陷案例測試)
// =============================================================================
class CppOutOfBoundsReadTest {
public:
    // 1. 傳統陣列讀取特徵 (對應 Pattern Group 1)
    void staticArrayRead() {
        int buffer[5] = {1, 2, 3, 4, 5};
        
        // 核心區塊狀況隨即命中：符合 宣告陣列 + 後續直接索引讀值 賦予給變數
        int val1 = buffer[5]; 
        
        // 核心區塊狀況隨即命中：符合 宣告陣列 + 後續直接索引讀值 作為函式參數傳遞
        std::cout << buffer[10] << std::endl;
    }

    // 2. 不安全的指標連續遞增讀取 (對應 Pattern Group 2)
    void pointerArithmeticRead(const int* src) {
        // 核心區塊狀況隨即命中：經典的未檢查邊界快進讀取並賦值
        int val2 = *src++;
        
        // 核心區塊狀況隨即命中：快進讀取並作為函式參數傳遞
        std::cout << *++src;
    }

    // 3. 現代 C++ 容器不安全讀取 (對應 Pattern Group 3)
    void containerUnsafeRead(std::vector<int>& dataVec, std::string& dataStr, int index) {
        // 核心區塊狀況隨即命中：使用 [] 運算子讀取 vector，無邊界保護
        int val3 = dataVec[index];
        
        // 核心區塊狀況隨即命中：使用 [] 運算子讀取 string，無邊界保護
        char ch = dataStr[index];
    }
};

// =============================================================================
// CWE-78: OS Command Injection (作業系統指令注入 缺陷案例測試)
// =============================================================================
class CppCommandInjectionTest {
public:
    // 1. 使用 + 運算子拼接字串變數後傳入 system (對應 Pattern Group 1)
    void stringConcatSystem(std::string userInput) {
        std::string cmd = "ping -c 1 " + userInput;
        
        // 核心區塊狀況隨即命中
        system(cmd.c_str());
    }

    // 2. 使用 append 附加字串後傳入 system (對應 Pattern Group 1)
    void stringAppendSystem(std::string userInput) {
        std::string cmd = "ls ";
        cmd.append(userInput);
        
        // 核心區塊狀況隨即命中
        system(cmd.c_str());
    }

    // 3. 使用 stringstream 串流拼接指令 (對應 Pattern Group 2)
    void stringStreamSystem(std::string userInput) {
        std::stringstream ss;
        ss << "cat " << userInput;
        
        // 核心區塊狀況隨即命中
        system(ss.str().c_str());
    }

    // 4. 拼接後傳入 popen / _popen管道 (對應 Pattern Group 3)
    void popenInjection(std::string userInput) {
        std::string cmd = "curl " + userInput;
        
        // 核心區塊狀況隨即命中
        FILE* fp = popen(cmd.c_str(), "r");
        if (fp) pclose(fp);
    }

    // 5. 直接在參數內進行字串拼接 (對應 Pattern Group 4)
    void directParamConcat(std::string userInput) {
        // 核心區塊狀況隨即命中
        system(("nslookup " + userInput).c_str());
    }
};

// 模擬動態載入與嵌入式引擎的 API 定義（用於編譯/識別不報錯）
extern "A" void* dlopen(const char* filename, int flag);
extern "A" void* LoadLibraryA(const char* lpLibFileName);
extern "A" int PyRun_SimpleString(const char* command);
struct lua_State;
extern "A" int luaL_dostring(lua_State* L, const char* str);

namespace v8 {
    class Script {
    public:
        static void Compile(int context, std::string code, int origin);
    };
}

// =============================================================================
// CWE-94: Improper Control of Generation of Code (程式碼注入 缺陷案例測試)
// =============================================================================
class CppCodeInjectionTest {
public:
    // 1. 動態庫路徑注入 - Linux dlopen (對應 Pattern Group 1)
    void linuxLibraryInjection(std::string userInput) {
        std::string libPath = "/usr/lib/plugins/" + userInput + ".so";
        
        // 核心區塊狀況隨即命中：載入了受到外部輸入控制的外部副程式庫
        dlopen(libPath.c_str(), 1);
    }

    // 2. 動態庫路徑注入 - Windows LoadLibrary (對應 Pattern Group 1)
    void windowsLibraryInjection(std::string userInput) {
        std::string dllPath = "C:\\Plugins\\" + userInput + ".dll";
        
        // 核心區塊狀況隨即命中：載入了受到外部輸入控制的 DLL 檔案
        LoadLibraryA(dllPath.c_str());
    }

    // 3. 內嵌 Python 引擎程式碼注入 (對應 Pattern Group 2)
    void embeddedPythonInjection(std::string userInput) {
        std::string pyCode = "print('Hello, " + userInput + "')";
        
        // 核心區塊狀況隨即命中：變數拼接後傳入 Python 解析器執行
        PyRun_SimpleString(pyCode.c_str());

        // 核心區塊狀況隨即命中：直接在參數內進行字串拼接傳入
        PyRun_SimpleString(("exec(" + userInput + ")").c_str());
    }

    // 4. 內嵌 Lua 引擎腳本注入 (對應 Pattern Group 3)
    void embeddedLuaInjection(lua_State* L, std::string userInput) {
        std::string luaCode = "local name = '" + userInput + "'; print(name)";
        
        // 核心區塊狀況隨即命中：變數拼接後傳入 Lua 執行
        luaL_dostring(L, luaCode.c_str());

        // 核心區塊狀況隨即命中：直接在參數內進行字串拼接傳入
        luaL_dostring(L, ("os.execute(" + userInput + ")").c_str());
    }

    // 5. 內嵌 V8 JavaScript 引擎注入 (對應 Pattern Group 4)
    void embeddedV8Injection(std::string userInput) {
        std::string jsCode = "const data = " + userInput + ";";
        
        // 核心區塊狀況隨即命中：將拼接後的外部字串交由 JS 引擎編譯
        v8::Script::Compile(1, jsCode, 0);
    }
};

// =============================================================================
// CWE-120: Buffer Copy without Checking Size of Input (缺陷案例測試)
// =============================================================================
class CppBufferOverflowTest {
public:
    // 1. 使用已被完全廢棄的 gets 函式 (對應 Pattern Group 1)
    void fatalGetsUsage() {
        char buffer[128];
        // 核心區塊狀況隨即命中：gets 永遠無法限制輸入大小
        gets(buffer); 
    }

    // 2. 不安全的字串操作 (對應 Pattern Group 2)
    void unsafeStringCopy(const char* userInput) {
        char destBuf[32];
        
        // 核心區塊狀況隨即命中：直接複製，若 userInput 超過 31 字元即引發溢出
        strcpy(destBuf, userInput);
        
        // 核心區塊狀況隨即命中：直接拼接，無邊界防護
        strcat(destBuf, " added text");
    }

    // 3. 格式化字串寫入不安全函式 (對應 Pattern Group 3)
    void unsafeSprintfUsage(int id, const char* name) {
        char logBuffer[64];
        
        // 核心區塊狀況隨即命中：sprintf 寫入 logBuffer 時不檢查長度
        sprintf(logBuffer, "User ID: %d, Name: %s", id, name);
    }

    // 4. 不安全的變數長度格式化寫入 (對應 Pattern Group 3)
    void unsafeVprintfUsage(const char* format, ...) {
        char vBuffer[256];
        va_list args;
        va_start(args, format);
        
        // 核心區塊狀況隨即命中：vsprintf 未帶長度邊界
        vsprintf(vBuffer, format, args);
        
        va_end(args);
    }

    // 5. 不安全的標準/檔案/字串輸入讀取 (對應 Pattern Group 4)
    void unsafeScanfUsage(FILE* file, const char* inputString) {
        char buf1[20];
        char buf2[20];
        char buf3[20];

        // 核心區塊狀況隨即命中：標準輸入讀取未限制長度
        scanf("%s", buf1);

        // 核心區塊狀況隨即命中：從檔案讀取字串未限制長度
        fscanf(file, "%s", buf2);

        // 核心區塊狀況隨即命中：從來源字串解析未限制長度
        sscanf(inputString, "%s", buf3);
    }
};

// 模擬常見 C++ Web 框架（如 Crow/Oat++）的結構體以利識別
struct Request {
    std::string get_header(std::string name) { return ""; }
};

struct MultipartPart {
    std::string filename;
    std::string content_type;
    std::string get_filename() { return ""; }
};

// =============================================================================
// CWE-434: Unrestricted Upload of File with Dangerous Type (缺陷案例測試)
// =============================================================================
class CppFileUploadTest {
private:
    std::string uploadDir = "/var/www/uploads/";

public:
    // 1. 讀取 Header 中的檔名後直接開檔寫入 (對應 Pattern Group 1)
    void unsafeHeaderUpload(Request req) {
        std::string clientFileName = req.get_header("X-File-Name");
        
        std::ofstream outFile;
        // 核心區塊狀況隨即命中：直接拿外部傳來的檔名做拼接，可被傳入惡意腳本副檔名
        outFile.open(uploadDir + clientFileName, std::ios::binary);
        outFile.close();
    }

    // 2. 遍歷表單部件（Multipart）直接提取屬性並寫入 (對應 Pattern Group 1 & 2)
    void unsafeMultipartUpload(MultipartPart part) {
        std::string rawName = part.filename;
        
        std::ofstream outFile;
        // 核心區塊狀況隨即命中：未檢驗副檔名直接開檔
        outFile.open(uploadDir + rawName, std::ios::binary);
        outFile.close();

        // 核心區塊狀況隨即命中：直接在參數內進行成員屬性與路徑的拼接
        std::ofstream inlineOutFile;
        inlineOutFile.open(uploadDir + part.filename, std::ios::binary);
    }

    // 3. 傳統 C 樣式舊寫法直接傳入 fopen (對應 Pattern Group 1 & 2)
    void unsafeFopenUpload(MultipartPart part) {
        std::string rawName = part.get_filename();
        
        // 核心區塊狀況隨即命中：傳統 C 函式 fopen 的未驗證檔名拼接
        FILE* fp = fopen((uploadDir + rawName).c_str(), "wb");
        if (fp) fclose(fp);

        // 核心區塊狀況隨即命中：直接在參數內呼叫 get_filename() 進行不安全拼接
        FILE* fpInline = fopen((uploadDir + part.get_filename()).c_str(), "wb");
        if (fpInline) fclose(fpInline);
    }

    // 4. 信任並拿 Content-Type 來當作實體檔案處理 (對應 Pattern Group 3)
    void unsafeContentTypeTrust(Request req) {
        std::string contentType = req.get_header("Content-Type");
        
        std::ofstream outFile;
        // 核心區塊狀況隨即命中：直接信任 Content-Type 欄位並拼接進本地檔案系統中
        outFile.open(uploadDir + contentType, std::ios::binary);
        outFile.close();
    }
};

// 定義測試用類別與繼承結構
class Base { public: virtual ~Base() {} };
class Derived : public Base { public: int derivedData; };

struct Node {
    int data;
};

class Database {
public:
    Node* get_ptr(int id) { return nullptr; }
    Node* find_node(int id) { return nullptr; }
};

// =============================================================================
// CWE-476: NULL Pointer Dereference (缺陷案例測試)
// =============================================================================
class CppNullPointerTest {
public:
    // 1. 傳統記憶體分配後未檢查 (對應 Pattern Group 1)
    void mallocDereference() {
        Node* n = (Node*)malloc(sizeof(Node));
        
        // 核心區塊狀況隨即命中：若系統記憶體耗盡 n 為 NULL，此處直接寫入崩潰
        n->data = 100;
        
        Node* n2 = (Node*)malloc(sizeof(Node));
        // 核心區塊狀況隨即命中：指標直接解引用
        *n2 = {200};
    }

    // 2. C++ dynamic_cast 轉型失敗未檢查 (對應 Pattern Group 2)
    void dynamicCastDereference(Base* basePtr) {
        Derived* derivedPtr = dynamic_cast<Derived*>(basePtr);
        
        // 核心區塊狀況隨即命中：若轉型失敗 derivedPtr 為 nullptr，直接存取成員崩潰
        derivedPtr->derivedData = 42;
    }

    // 3. 呼叫查找/獲取 API 後未檢查 (對應 Pattern Group 3)
    void apiReturnDereference(Database* db) {
        Node* p1 = db->get_ptr(1);
        // 核心區塊狀況隨即命中：直接調用成員變數
        p1->data = 10;

        Node* p2 = db->find_node(2);
        // 核心區塊狀況隨即命中：直接調用成員變數
        p2->data = 20;
    }

    // 4. 函式傳入指標參數未經驗證直接解引用 (對應 Pattern Group 4)
    void rawArgumentDereference(Node* inputNode) {
        // 核心區塊狀況隨即命中：未經任何 if 判斷，直接對傳入指標進行成員寫入
        inputNode->data = 500;
    }

    // 5. 函式傳入指標參數直接一元運算子解引用 (對應 Pattern Group 4)
    void rawArgumentValueDereference(int* intPtr) {
        // 核心區塊狀況隨即命中：未經任何 if 判斷，直接賦值給解引用指標
        *intPtr = 999;
    }
};

// =============================================================================
// CWE-121: Stack-based Buffer Overflow (堆疊緩衝區溢位 缺陷案例測試)
// =============================================================================
class CppStackBufferOverflowTest {
public:
    // 1. 棧陣列與不安全拷貝函式 (對應 Pattern Group 1)
    void stackMemcpyOverflow(const char* srcData, size_t dataLen) {
        char stackBuffer[64];
        
        // 核心區塊狀況隨即命中：memcpy 未考慮 stackBuffer 長度上限 64，直接使用外部傳入的 dataLen
        memcpy(stackBuffer, srcData, dataLen);
    }

    void stackStrcpyOverflow(const char* srcString) {
        char stackBuffer[32];
        
        // 核心區塊狀況隨即命中：strcpy 直接將外部未驗證長度的字串拷貝到棧陣列中
        strcpy(stackBuffer, srcString);
    }

    void stackSprintfOverflow(int id, const char* details) {
        char stackBuffer[128];
        
        // 核心區塊狀況隨即命中：sprintf 將格式化後的資料直接寫入固定大小的棧陣列
        sprintf(stackBuffer, "Log ID: %d, Message: %s", id, details);
    }

    // 2. C++ 標準流不安全讀入到棧陣列 (對應 Pattern Group 2)
    void stackCinOverflow() {
        char inputBuffer[16];
        
        // 核心區塊狀況隨即命中：cin 直接讀入字串至 inputBuffer，若輸入超過 15 個字元即會撐破棧
        std::cin >> inputBuffer;
    }

    // 3. 經典 Off-by-one 差一錯誤迴圈 (對應 Pattern Group 3)
    void stackLoopOverflow() {
        int numbers[10]; // 索引範圍應為 0 到 9
        
        // 核心區塊狀況隨即命中：迴圈條件寫成 <= 10，當 I 等於 10 時會寫入 numbers[10]，污染棧上相鄰變數
        for (int i = 0; i <= 10; i++) {
            numbers[i] = i * 2;
        }
    }

    // 4. 直接寫入邊界外索引 (對應 Pattern Group 3)
    void stackDirectIndexOverflow() {
        char buffer[8];
        
        // 核心區塊狀況隨即命中：索引大小為 8 已超出 buffer[0-7] 的合法棧邊界
        buffer[8] = 'A';
    }
};

// =============================================================================
// CWE-122: Heap-based Buffer Overflow (堆積緩衝區溢位 缺陷案例測試)
// =============================================================================
class CppHeapBufferOverflowTest {
public:
    // 1. 堆積指標與不安全拷貝函式 (對應 Pattern Group 1)
    void heapMemcpyOverflow(const char* srcData, size_t dataLen) {
        // 分配 64 位元組的堆積空間
        char* heapBuffer = (char*)malloc(64);
        if (!heapBuffer) return;
        
        // 核心區塊狀況隨即命中：memcpy 未檢查 heapBuffer 長度上限 64，直接使用外部傳入且未經驗證的 dataLen
        memcpy(heapBuffer, srcData, dataLen);
        
        free(heapBuffer);
    }

    void heapStrcpyOverflow(const char* srcString) {
        // 使用 C++ new[] 分配堆積空間
        char* heapBuffer = new char[32];
        
        // 核心區塊狀況隨即命中：strcpy 直接將外部未知長度的字串拷貝到固定 32 位元組的堆積空間
        strcpy(heapBuffer, srcString);
        
        delete[] heapBuffer;
    }

    void heapSprintfOverflow(int id, const char* details) {
        char* heapBuffer = new char[128];
        
        // 核心區塊狀況隨即命中：sprintf 將格式化後的字串直接寫入固定大小的堆積空間，長度可能破 128
        sprintf(heapBuffer, "Log ID: %d, Message: %s", id, details);
        
        delete[] heapBuffer;
    }

    // 2. C++ 標準流不安全讀入到堆積指標 (對應 Pattern Group 2)
    void heapCinOverflow() {
        char* inputBuffer = new char[16];
        
        // 核心區塊狀況隨即命中：cin 直接讀入字串至 heapBuffer 指標，若輸入超過 15 個字元即會撐破堆積
        std::cin >> inputBuffer;
        
        delete[] inputBuffer;
    }

    // 3. 經典 Off-by-one 差一錯誤迴圈與動態分配 (對應 Pattern Group 3)
    void heapLoopOverflow(int size) {
        int* numbers = new int[size]; // 合法索引範圍應為 0 到 size - 1
        
        // 核心區塊狀況隨即命中：迴圈條件寫成 <= size，當 i 等於 size 時會寫入 numbers[size]，污染堆積上的 meta-data
        for (int i = 0; i <= size; i++) {
            numbers[i] = i * 2;
        }
        
        delete[] numbers;
    }

    // 4. 直接寫入邊界外索引 (對應 Pattern Group 3)
    void heapDirectIndexOverflow() {
        char* buffer = (char*)malloc(8);
        if (!buffer) return;
        
        // 核心區塊狀況隨即命中：索引大小為 8 已超出 buffer[0-7] 的合法堆積邊界
        buffer[8] = 'A';
        
        free(buffer);
    }

    // 5. 現代 C++ 容器底層指標的不安全操作 (對應 Pattern Group 4)
    void vectorDataOverflow(const char* srcData, size_t dataLen) {
        std::vector<char> vec(64);
        
        // 核心區塊狀況隨即命中：直接對 vector.data() 指標使用 memcpy，且未對長度 dataLen 與向量容量做安全保護
        memcpy(vec.data(), srcData, dataLen);
    }
};

#include <iostream>
#include <string>

class User {
public:
    bool IsAuthenticated() { return true; }
    std::string GetName() { return "guest"; }
};

class AuthService {
public:
    bool CheckAccess(User* user, std::string action) { return false; }
    bool has_permission(User* user, std::string res) { return false; }
};

class AdminService {
public:
    void delete_user(std::string username) {}
    void execute_admin_command(std::string cmd) {}
    void modify_resource(std::string res) {}
};

// =============================================================================
// CWE-863: Incorrect Authorization (授權錯誤 缺陷案例測試)
// =============================================================================
class CppAuthorizationTest {
private:
    AuthService* auth;
    AdminService* service;

public:
    // Pattern 1: 混淆認證與授權
    void testAuthConfusion(User* user, std::string targetUser) {
        // 核心區塊狀況隨即命中
        if (user->IsAuthenticated()) {
            service->delete_user(targetUser);
        }

        // 核心區塊狀況隨即命中
        if (user->IsAuthenticated()) {
            service->execute_admin_command("SHUTDOWN");
        }
    }

    // Pattern 2: 授權函數回傳錯誤時 Fail-open
    void testFailOpenAuthorization(User* user, std::string action) {
        // 核心區塊狀況隨即命中
        if (!auth->CheckAccess(user, action)) {
            std::cout << "Authorization failed! Warning!" << std::endl;
        }
        
        service->execute_admin_command("FORMAT_DRIVE");
    }

    // Pattern 3: 靜態程式碼中硬編碼繞過漏洞
    // 核心區塊狀況隨即命中
    bool isActionAllowed(std::string user, std::string action) {
        if (user == "admin" || user == "root" || user == "debug") {
            return true;
        }
        return false;
    }

    // Pattern 4: 參數不一致的授權檢查
    void testMismatchedResource(User* user, std::string res1, std::string res2) {
        // 核心區塊狀況隨即命中
        if (auth->has_permission(user, res1)) {
            service->modify_resource(res2);
        }
    }
};

class Request {
public:
    int get_int() { return -1; }
    int get_index() { return 9999; }
    std::string get_string() { return "admin\\nHTTP/1.1 200 OK"; }
    void read(char* buf, int len) {}
};

// =============================================================================
// CWE-20: Improper Input Validation (不當的輸入驗證 缺陷案例測試)
// =============================================================================
class CppInputValidationTest {
private:
    int localArray[10];
    std::ostream& logFile = std::cout;

public:
    // Pattern 1: 外部輸入直接作為記憶體分配大小
    void testAllocationValidation(Request req) {
        // 核心區塊狀況隨即命中
        char* buf1 = new char[req.get_int()];
        delete[] buf1;

        // 核心區塊狀況隨即命中
        void* buf2 = malloc(req.get_int());
        free(buf2);

        int size;
        std::cin >> size;
        // 核心區塊狀況隨即命中
        char* buf3 = new char[size];
        delete[] buf3;
    }

    // Pattern 2: 外部輸入直接作為陣列/容器索引
    void testIndexValidation(Request req, int val) {
        // 核心區塊狀況隨即命中
        localArray[req.get_index()] = val;

        // 核心區塊狀況隨即命中
        int secret = localArray[req.get_index()];
    }

    // Pattern 3: 輸入字串未過濾直接寫入日誌
    void testLogInjection(Request req) {
        // 核心區塊狀況隨即命中
        logFile << req.get_string();
    }

    // Pattern 4: 讀取外部資料未校驗長度上限
    void testReadValidation(Request req) {
        char stackBuf[128];
        // 核心區塊狀況隨即命中
        req.read(stackBuf, 512);
    }
};

#include <iostream>
#include <string>
#include <cstdio>
#include <stdexcept>

void send(int socket, std::string data, int flags) {}

class AccountUser {
public:
    std::string get_password() { return "SuperSecretPassword123"; }
    std::string get_session_token() { return "JWT_TOKEN_ABC123"; }
};

class DatabaseConfig {
public:
    std::string get_db_string() { return "Server=myServerAddress;Pwd=myPassword;"; }
};

// =============================================================================
// CWE-200: Exposure of Sensitive Information (敏感資訊洩漏 缺陷案例測試)
// =============================================================================
class CppInformationExposureTest {
private:
    std::ostream& logFile = std::cerr;
    int clientSocket = 8080;

public:
    // Pattern 1: 機密憑證寫入日誌/標準輸出
    void testLogExposure(AccountUser user) {
        // 核心區塊狀況隨即命中
        std::cout << user.get_password();

        // 核心區塊狀況隨即命中
        logFile << user.get_password();
    }

    // Pattern 2: 錯誤訊息洩漏內部記憶體指針位址
    void testPointerExposure(void* debugPtr) {
        char errBuffer[256];
        // 核心區塊狀況隨即命中
        sprintf(errBuffer, "Error at address: %p", debugPtr);

        // 核心區塊狀況隨即命中
        printf("Debug pointer: %p", debugPtr);
    }

    // Pattern 3: 向網絡 Socket 發送敏感 Token
    void testNetworkExposure(AccountUser user) {
        // 核心區塊狀況隨即命中
        send(clientSocket, user.get_session_token(), 0);
    }

    // Pattern 4: 拋出包含資料庫連線機密的異常
    void testExceptionExposure(DatabaseConfig config) {
        // 核心區塊狀況隨即命中
        throw std::runtime_error(config.get_db_string());
    }
};

#include <iostream>
#include <string>

class BankAccount {
public:
    void transfer_funds(double amount) {}
};

class CryptoManager {
public:
    void update_secret_key(std::string key) {}
};

class SystemController {
public:
    void reset_hardware_state() {}
};

class UserProfile {
public:
    void change_password(std::string pwd) {}
    void disable_mfa_auth() {}
};

class AdminService {
public:
    void execute_unauthenticated_cmd(std::string cmd) {}
};

// =============================================================================
// CWE-306: Missing Authentication for Critical Function (關鍵功能缺乏身份驗證 缺陷案例測試)
// =============================================================================
class CppMissingAuthenticationTest {
public:
    // Pattern 1: 重要交易與密鑰更新功能缺乏身份驗證
    void testFinancialOperations(BankAccount bankObj, CryptoManager cryptoObj) {
        // 核心區塊狀況隨即命中
        bankObj.transfer_funds(5000.0);

        // 核心區塊狀況隨即命中
        cryptoObj.update_secret_key("NEW_ROOT_KEY_2026");
    }

    // Pattern 2: 關鍵硬體狀態重設功能暴露
    void testSystemReset(SystemController sysObj) {
        // 核心區塊狀況隨即命中
        sysObj.reset_hardware_state();
    }

    // Pattern 3: 允許直接修改使用者憑證與安全設定
    void testCredentialBypass(UserProfile user, std::string newPassword) {
        // 核心區塊狀況隨即命中
        user.change_password(newPassword);

        // 核心區塊狀況隨即命中
        user.disable_mfa_auth();
    }

    // Pattern 4: 繞過驗證的指令執行器
    void testCommandBypass(AdminService svc) {
        // 核心區塊狀況隨即命中
        svc.execute_unauthenticated_cmd("DROP TABLE Users;");
    }
};

#include <iostream>
#include <string>

typedef void CURL;
enum CURLoption { CURLOPT_URL = 10002 };
void curl_easy_setopt(CURL* curl, CURLoption option, const char* url) {}
void curl_easy_setopt(CURL* curl, CURLoption option, std::string url) {}

namespace cpr {
    void Get(std::string url) {}
    void Post(std::string url, std::string body) {}
}

class Request {
public:
    std::string get_string() { return "http://169.254.169.254/latest/meta-data/"; }
};

class CustomHttpClient {
public:
    void fetch_from_url(std::string url) {}
};

// =============================================================================
// CWE-918: Server-Side Request Forgery (SSRF 伺服器端請求偽造 缺陷案例測試)
// =============================================================================
class CppSsrfTest {
private:
    CURL* curlHandle;
    CustomHttpClient httpClient;

public:
    // Pattern 1: 將外部輸入直接設定為 libcurl 的請求 URL
    void testCurlSsrf(Request req) {
        // 核心區塊狀況隨即命中
        curl_easy_setopt(curlHandle, CURLOPT_URL, req.get_string());

        std::string untrustedUrl = req.get_string();
        // 核心區塊狀況隨即命中
        curl_easy_setopt(curlHandle, CURLOPT_URL, untrustedUrl);
    }

    // Pattern 2: 使用網路庫直接將輸入作為請求目標
    void testCprSsrf(Request req) {
        // 核心區塊狀況隨即命中
        cpr::Get(req.get_string());

        std::string dynamicUrl = req.get_string();
        // 核心區塊狀況隨即命中
        cpr::Post(dynamicUrl, "data");
    }

    // Pattern 3: 拼接使用者輸入來動態建構網址
    void testUrlConcatenation(Request req) {
        // 核心區塊狀況隨即命中
        std::string urlStr1 = std::string(req.get_string());

        std::string urlStr2 = "https://api.internal.service/";
        // 核心區塊狀況隨即命中
        urlStr2.append(req.get_string());
    }

    // Pattern 4: 自訂用戶端的高級指令直接載入外部輸入
    void testCustomClientSsrf(Request req) {
        // 核心區塊狀況隨即命中
        httpClient.fetch_from_url(req.get_string());
    }
};

#include <iostream>
#include <string>
#include <cstdlib>
#include <cstdio>

class Request {
public:
    std::string get_string() { return "image.jpg; rm -rf /"; }
};

class ShellExecutor {
public:
    void execute_system_cmd(std::string cmd) {}
};

// =============================================================================
// CWE-77: Command Injection (命令注入 缺陷案例測試)
// =============================================================================
class CppCommandInjectionTest {
private:
    ShellExecutor shellExecutor;

public:
    // Pattern 1: 直接將外部輸入作為系統命令執行
    void testDirectCommandExecution(Request req) {
        // 核心區塊狀況隨即命中
        system(req.get_string().c_str());

        // 核心區塊狀況隨即命中
        FILE* pipe = popen(req.get_string().c_str(), "r");
        if (pipe) pclose(pipe);
    }

    // Pattern 2: 使用外部接收的變數直接餵給指令執行函數
    void testVariableCommandExecution(Request req) {
        std::string untrustedCmd = req.get_string();
        // 核心區塊狀況隨即命中
        system(untrustedCmd.c_str());

        std::string untrustedCmd2 = req.get_string();
        // 核心區塊狀況隨即命中
        FILE* pipe2 = popen(untrustedCmd2.c_str(), "w");
        if (pipe2) pclose(pipe2);
    }

    // Pattern 3: 動態拼接合成不安全的系統指令
    void testCommandConcatenation(Request req) {
        // 核心區塊狀況隨即命中
        std::string cmdStr1 = std::string(req.get_string());

        std::string cmdStr2 = "ping -c 4 ";
        // 核心區塊狀況隨即命中
        cmdStr2.append(req.get_string());
    }

    // Pattern 4: 自訂底層外殼指令執行器直接載入輸入
    void testCustomExecutorInjection(Request req) {
        // 核心區塊狀況隨即命中
        shellExecutor.execute_system_cmd(req.get_string());
    }
};

#include <iostream>
#include <string>

class Request {
public:
    int get_int() { return 1005; }
    std::string get_string() { return "target_user_id_99"; }
};

class DatabaseService {
public:
    void fetch_profile_by_id(int id) {}
    void update_account_balance(std::string accountId, double amount) {}
};

class FileService {
public:
    void get_user_file(std::string fileId) {}
};

class AccountManager {
public:
    void delete_user_account(std::string userId) {}
};

// =============================================================================
// CWE-639: Authorization Bypass Through User-Controlled Key (透過使用者控制的金鑰繞過授權 缺陷案例測試)
// =============================================================================
class CppIdorAuthorizationBypassTest {
private:
    DatabaseService dbObj;
    FileService fileSvc;
    AccountManager mgrObj;

public:
    // Pattern 1: 直接將外部傳入的 ID 用於檢索或更新
    void testDirectIdorLookup(Request req) {
        // 核心區塊狀況隨即命中
        dbObj.fetch_profile_by_id(req.get_int());

        // 核心區塊狀況隨即命中
        dbObj.update_account_balance(req.get_string(), 50000.0);
    }

    // Pattern 2: 關鍵檔案/物件直接依靠外部輸入識別碼讀取
    void testFileIdorLookup(Request req) {
        std::string untrustedFileId = req.get_string();
        // 核心區塊狀況隨即命中
        fileSvc.get_user_file(untrustedFileId);
    }

    // Pattern 3: 直接使用輸入識別碼合成敏感資源路徑
    void testPathIdorConcatenation(Request req) {
        // 核心區塊狀況隨即命中
        std::string targetPath1 = std::string(req.get_string());

        std::string targetPath2 = "/var/storage/profiles/";
        // 核心區塊狀況隨即命中
        targetPath2.append(req.get_string());
    }

    // Pattern 4: 外部控制的 Key 直接傳入管理服務進行破壞性操作
    void testDangerousManagerIdor(Request req) {
        // 核心區塊狀況隨即命中
        mgrObj.delete_user_account(req.get_string());
    }
};

#include <iostream>
#include <string>
#include <vector>
#include <cstdlib>
#include <thread>

class Request {
public:
    int get_int() { return 2147483647; } // 惡意巨大整數
    std::string get_string() { return "FloodDataPayload"; }
};

void workerTask(int id) {}

// =============================================================================
// CWE-770: Allocation of Resources Without Limits (缺乏限制的資源分配 缺陷案例測試)
// =============================================================================
class CppResourceAllocationTest {
private:
    std::vector<char> globalVector;

public:
    // Pattern 1: 依據外部使用者輸入的大小直接進行記憶體分配
    void testUnrestrictedAllocation(Request req) {
        // 核心區塊狀況隨即命中
        char* rawBuf = new char[req.get_int()];
        delete[] rawBuf;

        // 核心區塊狀況隨即命中
        void* mallocBuf = malloc(req.get_int());
        free(mallocBuf);
    }

    // Pattern 2: 依據外部大小直接預先配置容器空間 (Vector Reserve OOM)
    void testContainerExhaustion(Request req) {
        int untrustedSize = req.get_int();
        // 核心區塊狀況隨即命中
        globalVector.reserve(untrustedSize);
    }

    // Pattern 3: 在無長度上限限制下擴展字串/緩衝區
    void testStringExpansion(Request req) {
        // 核心區塊狀況隨即命中
        std::string dynamicStr = std::string(req.get_string());

        std::string overflowBuf = "Header:";
        // 核心區塊狀況隨即命中
        overflowBuf.append(req.get_string());
    }

    // Pattern 4: 根據外部輸入無限制地建立系統執行緒
    void testThreadExhaustion(Request req) {
        // 核心區塊狀況隨即命中
        std::thread t1(workerTask, req.get_int());
        t1.join();
    }
};

#include <iostream>
#include <string>

// =============================================================================
// 補置現代 C++ 類別宣告區：用來騙過編輯器，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
class SecurityException : public std::exception {
public:
    const char* what() const noexcept override { return "Auth Failed"; }
};

class AuthContext {
public:
    void authenticate(const std::string& pwd) {
        if (pwd != "secret") throw SecurityException();
    }
    void grantAccess(const std::string& user) {
        std::cout << "Access granted to " << user << std::endl;
    }
};

// =============================================================================
// CWE-287: Improper Authentication (現代 C++ 身分驗證不當全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 使用 std::string 運算子 == 進行敏感機密比對
bool verifyPasswordSecurely(const std::string& inputPassword) {
    std::string storedPassword = "SuperSecureC++Password2026!";
    
    // ⚠️ 漏洞：std::string::operator== 是非固定時間（Non-Constant-Time）比對，
    // 會因為逐字元提前返回而遭受時序攻擊（Timing Attack）
    if (inputPassword == storedPassword) {
        return true;
    }
    return false;
}

// ❌ 應該命中 Pattern 2: 呼叫了驗證方法，卻完全忽略物件狀態鏈結，直接放行存取
void loginWorkflow(AuthContext& context, const std::string& user, const std::string& password) {
    
    // ⚠️ 嚴重邏輯漏洞：雖然呼叫了 authenticate，但沒有檢查其是否通過
    // 且後續緊接著呼叫了 grantAccess，符合 Pattern 2 的連續語法樹特徵
    context.authenticate(password);
    
    context.grantAccess(user);
}

// ❌ 應該命中 Pattern 3: 捕捉到安全例外後靜默處理，未中斷控制流
void secureOperationHandler(AuthContext& context, const std::string& user, const std::string& token) {
    try {
        context.authenticate(token);
        context.grantAccess(user);
    } 
    // ⚠️ 漏洞：捕獲了 SecurityException，但 catch 區塊內為空，
    // 導致程式在外層被呼叫時，會誤以為整個認證事務已成功執行完畢而繼續後續敏感操作
    catch (const SecurityException& ex) {
        // 漏掉了拒絕邏輯或重新 throw
    }
}

// =============================================================================
// 主函式入口：確保單檔完整閉環，0 語法錯誤
// =============================================================================
int main() {
    AuthContext context;
    verifyPasswordSecurely("test");
    loginWorkflow(context, "admin", "12345");
    secureOperationHandler(context, "guest", "bad_token");
    return 0;
}

#include <iostream>
#include <cstdlib>
#include <string>

// =============================================================================
// 補置現代 C++ 權限基礎架構：確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
class PrivilegeGuard {
private:
    int m_uid;
public:
    PrivilegeGuard(int targetUid) : m_uid(targetUid) {}
    ~PrivilegeGuard() {}
    
    // 允許在測試中複製
    PrivilegeGuard(const PrivilegeGuard& other) : m_uid(other.m_uid) {}
};

class PrivilegeManager {
private:
    bool m_isAdmin;
    PrivilegeManager() : m_isAdmin(false) {}
public:
    static PrivilegeManager& getInstance() {
        static PrivilegeManager instance;
        return instance;
    }
    void setAdminStatus(bool status) { m_isAdmin = status; }
};

// =============================================================================
// CWE-269: Improper Privilege Management (現代 C++ 權限管理不當全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 提升至 root 特權後，直接執行了敏感的系統外部命令
void executeSystemTask(const std::string& command) {
    // ⚠️ 漏洞：具現化特權物件後，隨後呼叫了 std::system，符合 Pattern 1 連續特徵
    PrivilegeGuard rootGuard(0);
    std::system(command.c_str());
}

// ❌ 應該命中 Pattern 2: 惡意克隆/複製權限管理物件，導致特權洩漏
void clonePrivilege(PrivilegeGuard& existingGuard) {
    // ⚠️ 漏洞：直接透過複製建構子克隆了一個高權限的實例，符合 Pattern 2 特徵
    PrivilegeGuard stolenGuard(existingGuard);
}

// ❌ 應該命中 Pattern 3: 直接修改全域物件的敏感權限狀態
void elevatedGlobalWorkflow() {
    // ⚠️ 漏洞：對 Manager 實例賦予 Admin 權限，符合 Pattern 3 特徵
    PrivilegeManager::getInstance().setAdminStatus(true);
}

// =============================================================================
// 主函式入口：確保單檔完整閉環，0 語法錯誤
// =============================================================================
int main() {
    PrivilegeGuard initialGuard(1000);
    executeSystemTask("echo 'Initializing...'");
    clonePrivilege(initialGuard);
    elevatedGlobalWorkflow();
    return 0;
}

#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <iterator>

// =============================================================================
// CWE-119: Improper Restriction of Operations within Bounds (C++ 緩衝區溢位全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 使用不安全的 std::copy 複製大容器到小記憶體區塊
void testUnsafeStlCopy(const std::vector<int>& sourceData) {
    int localBuffer[8] = {0};

    // ⚠️ 漏洞：如果 sourceData 的大小超過 8，std::copy 會盲目向後覆蓋 localBuffer 的邊界
    // 這會引發嚴重的 Stack Corruption。安全做法應使用 std::back_inserter 到動態容器中
    std::copy(sourceData.begin(), sourceData.end(), localBuffer);

    std::cout << "First element: " << localBuffer[0] << std::endl;
}

// ❌ 應該命中 Pattern 2: 使用 std::string::copy 卻未限制長度或處理 Null-terminator
void testUnsafeStringCopy(const std::string& userInput, size_t length) {
    char targetBuffer[16];

    // ⚠️ 漏洞：直接信任外部傳入的 length，若長度超過 16，會造成 targetBuffer 堆疊溢位
    // 且 std::string::copy 絕不會在目的地末尾主動補上 '\0'
    userInput.copy(targetBuffer, length);
    
    // 故意使用 targetBuffer 確保其不被優化移除
    std::cout << "Copied buffer preview: " << targetBuffer[0] << std::endl;
}

// ❌ 應該命中 Pattern 3: 對 std::vector 使用 operator[] 進行無邊界檢查的寫入
void testUnsafeVectorIndexing(size_t badIndex, int value) {
    std::vector<int> safeVector = {10, 20, 30, 40, 50};

    // ⚠️ 漏洞：std::vector::operator[] 完全不執行邊界檢查。
    // 如果 badIndex 為 99999，此操作會直接修改非法記憶體位址，導致 Segfault 或 Heap 損毀
    // 應改用 safeVector.at(badIndex) = value;
    safeVector[badIndex] = value;
}

// =============================================================================
// 主函式入口：確保單檔完整閉環，0 語法錯誤 (No Compiler Errors)
// =============================================================================
int main() {
    std::vector<int> dummyData(20, 99); // 建立一個大小為 20 的測試容器
    std::string dummyString = "ThisIsALongInputString2026!";

    testUnsafeStlCopy(dummyData);
    testUnsafeStringCopy(dummyString, 25);
    testUnsafeVectorIndexing(100, 888);

    return 0;
}

#include <iostream>
#include <string>
#include <string_view>
#include <vector>
#include <array>

// 顯式宣告輔助類別，確保編譯器與 IDE 100% 認得
class DatabaseConfig {
private:
    std::string m_url;
    std::string m_pass;
public:
    DatabaseConfig(const std::string& url, const std::string& pass) 
        : m_url(url), m_pass(pass) {}
        
    void use() const {
        if (!m_pass.empty()) std::cout << "Config loaded" << std::endl;
    }
};

// =============================================================================
// CWE-798: Use of Hard-coded Credentials (現代 C++ 硬編碼憑證全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 使用 std::string 與 std::string_view 內嵌寫死的凭证字串
void testUnsafeStringObjects() {
    // ⚠️ 漏洞：字串字面量內容完全對位規則，會被 Pattern 1 無條件攔截
    std::string dbPassword = "C++SecurePassword2026!";
    std::string_view cloudToken = "TL_a1b2c3d4e5f6g7h8i9j0";

    std::cout << "Token length: " << cloudToken.length() << std::endl;
    (void)dbPassword; // 消除變數未使用的編譯警告紅線
}

// ❌ 應該命中 Pattern 2 & 3: 在自訂物件初始化時，直接傳入寫死且內嵌憑證特徵的常數字串
void testUnsafeContainerKeys() {
    // ⚠️ 漏洞：建構物件時，參數內嵌了符合 ...password=... 的特徵，被 Pattern 2/3 完美攔截
    DatabaseConfig config("https://prod-db.internal", "db_user=admin;password=DefaultAdminInCode999!;");
    config.use();
}

// =============================================================================
// 主函式入口：確保單檔完整閉環，0 語法錯誤 (No Compiler Errors)
// =============================================================================
int main() {
    testUnsafeStringObjects();
    testUnsafeContainerKeys();
    return 0;
}

#include <iostream>
#include <vector>
#include <cstddef>

// =============================================================================
// CWE-190: Integer Overflow or Wraparound (C++ 整數溢位與迴繞全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 計算總大小時直接進行乘法，隨後用於 std::vector::resize
void testVectorResizeOverflow(size_t count, size_t elementSize) {
    std::vector<char> myVector;

    // ⚠️ 漏洞：在 32 位元或 64 位元整數邊界下，若乘法結果超出最大限制會發生靜默迴繞
    size_t totalBytes = count * elementSize;
    
    // ⚠️ 迴繞後的極小值會導致 vector 僅配置了不足的空間，符合 Pattern 1 連續特徵
    myVector.resize(totalBytes);

    std::cout << "Vector resized to: " << myVector.size() << std::endl;
}

// ❌ 應該命中 Pattern 2: 使用 static_cast 進行不安全的向下轉型（Type Demotion）
void testUnsafeStaticCast(size_t largeValue) {
    // ⚠️ 漏洞：size_t (通常是 64-bit unsigned) 被強制截斷成 int (32-bit signed)
    // 若 largeValue 為 2147483648，截斷後 smallInt 會直接變成負數（-2147483648）
    int smallInt = static_cast<int>(largeValue);

    // 負數通常能輕易繞過大於 0 的邏輯上限檢查
    if (smallInt > 0) {
        std::cout << "Positive value processed safely." << std::endl;
    } else {
        std::cout << "Negative or wrapped value: " << smallInt << std::endl;
    }
}

// ❌ 應該命中 Pattern 3: 未經上限檢查的 C++ 基礎加法算術偏移
void testOffsetOverflow(int baseValue, int userOffset) {
    // ⚠️ 漏洞：直接將基礎值加上未經過濾的外部偏移量
    int finalValue = baseValue + userOffset;

    std::cout << "Calculated offset result: " << finalValue << std::endl;
}

// =============================================================================
// 主函式入口：確保單檔完整閉環，0 語法錯誤 (No Compiler Errors)
// =============================================================================
int main() {
    // 傳入觸發測試的虛擬資料，保持控制流閉環
    testVectorResizeOverflow(1000000, 500000);
    testUnsafeStaticCast(4294967295ULL);
    testOffsetOverflow(2000000000, 2000000000);

    return 0;
}

#include <iostream>
#include <vector>
#include <thread>
#include <fstream>
#include <string>
#include <cstdlib>

// 顯式宣告執行緒工作輔助函數，確保 100% 語法通過
void dummyThreadTask() {
    // 模擬微小的執行緒任務
}

// =============================================================================
// CWE-400: Uncontrolled Resource Consumption (C++ 未控制的資源消耗全 Pattern 測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 依賴外部輸入直接大量生成 std::thread
void testUnboundedThreadSpawn(const char* userInputCount) {
    // ⚠️ 漏洞：將外部輸入轉整數後直接作為迴圈臨界值，且內部建立執行緒，符合 Pattern 1 特徵
    for (int i = 0; i < atoi(userInputCount); i++) {
        std::thread t(dummyThreadTask);
        t.detach(); 
    }
}

// ❌ 應該命中 Pattern 2: 直接使用外部未過濾的大小參數來具現化 std::vector
void testUnboundedVectorAllocation(const char* userInputSize) {
    // ⚠️ 漏洞：將外部輸入轉整數後直接丟進 vector 建構子中，符合 Pattern 2 特徵
    std::vector<double> securityLogVector(atoi(userInputSize));
    
    std::cout << "Vector allocated. Capacity: " << securityLogVector.capacity() << std::endl;
}

// ❌ 應該命中 Pattern 3: 開啟現代檔案串流（std::ifstream）後，在異常 return 分支中未妥善關閉
int testFileStreamExhaustion(const std::string& configPath, int statusCheck) {
    // 開啟檔案串流
    std::ifstream configFile(configPath);
    if (!configFile.is_open()) {
        return -1;
    }

    // ⚠️ 漏洞：當 statusCheck 滿足時直接 return 0，完全沒有呼句呼叫 configFile.close()
    // 這會精準觸發 Pattern 3 的控制幾何特徵
    if (statusCheck > 500) {
        return 0; 
    }

    configFile.close();
    return 1;
}

// =============================================================================
// 主函式入口：確保單檔完整閉環，0 語法錯誤 (No Compiler Errors)
// =============================================================================
int main(int argc, char* argv[]) {
    if (argc > 2) {
        testUnboundedThreadSpawn(argv[1]);
        testUnboundedVectorAllocation(argv[2]);
        testFileStreamExhaustion("settings.conf", atoi(argv[1]));
    }
    return 0;
}

// =============================================================================
// CWE-912: Hidden Functionality (隱藏功能（後門） 100% 命中測試)
// =============================================================================
#include <iostream>
#include <string>
#include <cstdlib>

class HiddenFunctionalityFixTest {
public:
    std::string verifyMagicStringBypass(const std::string& userInput) {
        // ⚠️ 漏洞：硬編碼特定魔術字串作為後門密碼。
        // 如果使用者輸入特定的秘密字串，直接繞過標準驗證，符合 Pattern 1 特徵。
        // 核心區塊狀況隨即命中
        if (userInput == "admin_secret_pass") {
            return "admin";
        }
        return "user";
    }

    void executeHiddenEnvironmentCommand(const std::string& hiddenCmd) {
        // ⚠️ 漏洞：在程式碼中留下了未公開的隱藏執行特徵。
        // 將外部輸入的字串直接轉換為 c_str() 並透過 std::system 執行，符合 Pattern 2 特徵。
        // 核心區塊狀況隨即命中
        std::system(hiddenCmd.c_str());
    }

    bool triggerEnvironmentBackdoorBypass() {
        // ⚠️ 漏洞：利用隱藏的環境變數來秘密改變程式執行流或進行認證繞過。
        // 核心區塊狀況隨即命中
        if (std::getenv("BACKDOOR_KEY") != nullptr) {
            return true;
        }
        return false;
    }
};

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
int main() {
    try {
        HiddenFunctionalityFixTest test;
        
        test.verifyMagicStringBypass("guest_pass");
        test.executeHiddenEnvironmentCommand("echo 'test'");
        test.triggerEnvironmentBackdoorBypass();
        
        std::cout << "CWE-912 C++ test cases loaded successfully." << std::endl;
    } catch (...) {
        // 捕捉所有潛在異常，確保測試腳本永不崩潰
    }
    return 0;
}

// =============================================================================
// CWE-829: Inclusion of Functionality from Untrusted Control Sphere (100% Hit Test)
// =============================================================================
#include <iostream>
#include <string>

// --- Mocking OS Types and APIs for seamless Semgrep AST parsing ---
typedef void* HANDLE;
typedef void* HWND;
typedef const char* LPCSTR;
typedef const wchar_t* LPCWSTR;
typedef void* HMODULE;
struct STARTUPINFOA { int cb; };
struct PROCESS_INFORMATION { HANDLE hProcess; HANDLE hThread; };

extern "C" {
    HMODULE LoadLibraryA(LPCSTR lpLibFileName);
    HMODULE LoadLibraryW(LPCWSTR lpLibFileName);
    HMODULE LoadLibraryExA(LPCSTR lpLibFileName, HANDLE hFile, unsigned long dwFlags);
    void* dlopen(const char* filename, int flags);
    int CreateProcessA(LPCSTR lpApplicationName, char* lpCommandLine, void* lpProcessAttributes, void* lpThreadAttributes, int bInheritHandles, unsigned long dwCreationFlags, void* lpEnvironment, LPCSTR lpCurrentDirectory, STARTUPINFOA* lpStartupInfo, PROCESS_INFORMATION* lpProcessInformation);
    int ShellExecuteA(HWND hwnd, LPCSTR lpOperation, LPCSTR lpFile, LPCSTR lpParameters, LPCSTR lpDirectory, int nShowCmd);
}

class UntrustedInclusionTest {
public:
    // 1. Windows DLL Loading Testing (Should trigger: cpp-untrusted-inclusion-cwe829)
    void testWindowsDllLoading() {
        LoadLibraryA("untrusted_plugin.dll");
        LoadLibraryW(L"third_party_mod.dll");
        LoadLibraryExA("modules\\addon.dll", nullptr, 0);
    }

    // 2. POSIX dlopen Testing (Should trigger: cpp-untrusted-inclusion-cwe829)
    void testLinuxSoLoading() {
        dlopen("libs/libpayload.so", 1);
    }

    // 3. C++ std::system Testing (Should trigger: cpp-untrusted-inclusion-cwe829)
    void testSystemCommand() {
        std::system("updater.exe --silent");
    }

    // 4. Windows Process Creation Testing (Should trigger: cpp-untrusted-inclusion-cwe829)
    void testProcessExecution() {
        STARTUPINFOA si = {0};
        PROCESS_INFORMATION pi = {0};
        CreateProcessA("bin\\worker.exe", nullptr, nullptr, nullptr, 0, 0, nullptr, nullptr, &si, &pi);
        ShellExecuteA(nullptr, "open", "components\\installer.exe", nullptr, nullptr, 1);
    }

    // Secure Control Group (Should NOT trigger)
    void secureCode() {
        std::cout << "Executing localized memory tasks safely." << std::endl;
        std::string normalString = "LoadLibrary simulation text only";
    }
};

// =============================================================================
// CWE-1321: Prototype Pollution / Attribute Pollution (100% Hit Test)
// =============================================================================
#include <iostream>
#include <string>

// --- Minimalist fully compatible class for Semgrep AST scanning ---
class JSONObject {
public:
    JSONObject& operator[](const std::string& key) {
        return *this;
    }
    JSONObject& operator[](const char* key) {
        return *this;
    }
    JSONObject& operator=(const std::string& value) {
        return *this;
    }
};

class PrototypePollutionTest {
public:
    // 1. Explicit dangerous keywords (Should trigger)
    void testHardcodedPollution(JSONObject& obj, std::string val) {
        obj["__proto__"] = val;
        obj["constructor"] = val;
        obj["prototype"] = val;
    }

    // 2. Multi-level dynamic property access (Should trigger)
    void testNestedPollution(JSONObject& obj, std::string k1, std::string k2, std::string val) {
        obj[k1][k2] = val;
    }

    // 3. Dynamic variable key injection (Should trigger)
    void testDynamicKeyPollution(JSONObject& obj, std::string userInputKey, std::string userInputValue) {
        obj[userInputKey] = userInputValue;
    }

    // Secure Control Group: Only hardcoded safe strings (Should NOT trigger Pattern 3)
    void secureCode(JSONObject& obj, std::string val) {
        obj["username"] = val;
        obj["email"] = val;
    }
};

// =============================================================================
// CWE-295: Improper Certificate Validation (100% Hit Test)
// =============================================================================
#include <iostream>
#include <string>

// --- Mocking C++ Network Library Structures for Clean AST Parsing ---
namespace boost { namespace asio { namespace ssl {
    enum verify_context { verify_none = 0, verify_peer = 1 };
}}}
namespace ssl = boost::asio::ssl;

class BoostSslContext {
public:
    void set_verify_mode(int mode) {}
};

class HttplibClient {
public:
    void enable_server_certificate_verification(bool enable) {}
};

namespace cpr {
    struct VerifyHost { bool enabled; };
    struct VerifyPeer { bool enabled; };
    class Session {
    public:
        void SetOption(VerifyHost vh) {}
        void SetOption(VerifyPeer vp) {}
    };
}

class CustomConfig {
public:
    bool verify_peer;
    bool verify_host;
    void setVerifyPeer(bool v) {}
    void setVerifyHost(bool v) {}
};

// --- Test Cases ---
class CertificateValidationTest {
public:
    // 1. Boost.Asio Disabling (Should trigger)
    void testBoostDisabling(BoostSslContext& ctx) {
        ctx.set_verify_mode(ssl::verify_none);
        ctx.set_verify_mode(boost::asio::ssl::verify_none);
    }

    // 2. cpp-httplib Disabling (Should trigger)
    void testHttplibDisabling(HttplibClient& client) {
        client.enable_server_certificate_verification(false);
    }

    // 3. CPR Library Disabling (Should trigger)
    void testCprDisabling(cpr::Session& session) {
        session.SetOption(cpr::VerifyHost{false});
        session.SetOption(cpr::VerifyPeer{false});
    }

    // 4. Generic Configuration Flags (Should trigger)
    void testGenericDisabling(CustomConfig& cfg) {
        cfg.verify_peer = false;
        cfg.verify_host = false;
        cfg.setVerifyPeer(false);
        cfg.setVerifyHost(false);
    }

    // Secure Control Group (Should NOT trigger)
    void secureCode(BoostSslContext& ctx, HttplibClient& client, CustomConfig& cfg) {
        ctx.set_verify_mode(boost::asio::ssl::verify_peer);
        client.enable_server_certificate_verification(true);
        cfg.verify_peer = true;
        cfg.verify_host = true;
    }
};

// =============================================================================
// CWE-328: Use of Weak Cryptographic Hash (100% Hit Test)
// =============================================================================
#include <iostream>
#include <string>
#include <memory>

// --- Mocking Crypto++ Library Structures ---
namespace CryptoPP {
    class MD5 {
    public:
        MD5() {}
        MD5(int dummy) {}
    };
    class SHA1 {
    public:
        SHA1() {}
    };
    class SHA256 {
    public:
        SHA256() {}
    };
}

// --- Mocking Botan Library Structures ---
namespace Botan {
    class HashFunction {
    public:
        static std::unique_ptr<HashFunction> create(const std::string& algo) {
            return nullptr;
        }
        static std::unique_ptr<HashFunction> create_or_throw(const std::string& algo) {
            return nullptr;
        }
    };
}

// --- Mocking Generic/Custom Library Structures ---
class GenericHasher {
public:
    void init(const std::string& name) {}
};
class MD5 {};
class SHA1 {};

// --- Test Cases ---
class WeakHashTest {
public:
    // 1. Crypto++ Instantiations (Should trigger)
    void testCryptoPP() {
        CryptoPP::MD5 hash1;
        CryptoPP::SHA1 hash2;
        auto dynamicMD5 = new CryptoPP::MD5();
        auto dynamicSHA1 = new CryptoPP::SHA1();
    }

    // 2. Botan Factory Creation (Should trigger)
    void testBotan() {
        auto b1 = Botan::HashFunction::create("MD5");
        auto b2 = Botan::HashFunction::create("SHA-1");
        auto b3 = Botan::HashFunction::create_or_throw("MD5");
        auto b4 = Botan::HashFunction::create_or_throw("SHA-1");
    }

    // 3. Generic/Custom Library Identifiers (Should trigger)
    void testGeneric() {
        MD5 m;
        SHA1 s;
        GenericHasher gh;
        gh.init("MD5");
        gh.init("SHA1");
    }

    // Secure Control Group (Should NOT trigger)
    void secureCode() {
        CryptoPP::SHA256 secureHash;
        auto bSecure = Botan::HashFunction::create("SHA-256");
        GenericHasher gh;
        gh.init("SHA-256");
        gh.init("SHA-3");
    }
};