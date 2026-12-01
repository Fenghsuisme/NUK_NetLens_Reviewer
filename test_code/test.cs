using System;
using System.IO;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Authorization;
using System.Collections.Generic;
using System.Net;
using System.Reflection;
using System.Net.Http;
using System.Net.Security;
using System.Security.Cryptography.X509Certificates;
using System.Security.Cryptography;

// =============================================================================
// CWE-79: Cross-Site Scripting (XSS 多場景全 Pattern 覆蓋測試)
// =============================================================================
public class XssTestController
{
    private dynamic Html;

    public async Task TestPattern1And2(HttpResponse resp)
    {
        string userInput1 = "<script>alert(1)</script>";
        var renderedHtml = Html.Raw(userInput1);

        string userInput2 = "<script>alert(2)</script>";
        await resp.WriteAsync("<html>" + userInput2);
    }

    public object TestPattern3()
    {
        string userInput3 = "<script>alert(3)</script>";
        
        return new ContentResult
        {
            Content = "<div>" + userInput3,
            ContentType = "text/html"
        };
    }
}

// =============================================================================
// CWE-89: SQL Injection (SQL 注入多場景全 Pattern 覆蓋測試)
// =============================================================================
public class SqlTestController
{
    public void TestAdoNetSqlInjection(dynamic conn, string userInput)
    {
        // ❌ 應該命中 ADO.NET 拼接
        string query1 = "SELECT * FROM Users WHERE Username = '" + userInput + "'";
        var cmd1 = new FakeSqlCommand(query1, conn);

        // ❌ 應該命中 ADO.NET 插值
        var cmd2 = new FakeSqlCommand($"SELECT * FROM Users WHERE Id = {userInput}", conn);
    }

    public void TestDapperSqlInjection(dynamic conn, string userInput)
    {
        // ❌ 應該命中 Dapper 拼接
        string query = "SELECT * FROM Products WHERE Name LIKE '%" + userInput + "%'";
        var result1 = conn.Query(query);

        // ❌ 應該命中 Dapper 插值
        var result2 = conn.Execute($"UPDATE Products SET Stock = 0 WHERE Category = '{userInput}'");
    }

    public void TestEntityFrameworkSqlInjection(dynamic ctx, string userInput)
    {
        // ❌ 應該命中 EF FromSqlRaw 拼接
        string rawQuery = "SELECT * FROM Orders WHERE CustomerId = " + userInput;
        var orders1 = ctx.Database.FromSqlRaw(rawQuery);

        // ❌ 應該命中 EF FromSqlRaw 插值
        var orders2 = ctx.Database.FromSqlRaw($"SELECT * FROM Orders WHERE Status = '{userInput}'");
        
        // ❌ 應該命中 EF ExecuteSqlRaw 拼接
        ctx.Database.ExecuteSqlRaw("UPDATE Orders SET Status = 'Archived' WHERE Date < '" + userInput + "'");
    }
}

public class FakeSqlCommand 
{
    public FakeSqlCommand(string cmdText, object connection) {}
}

// =============================================================================
// CWE-352: Cross-Site Request Forgery (CSRF 多場景全 Pattern 覆蓋測試)
// =============================================================================
public class CsrfTestController : ControllerBase
{
    // ❌ 應該命中：POST 方法變更資料，卻漏掉防護
    [HttpPost]
    public IActionResult UpdatePassword(string newPassword)
    {
        return Ok();
    }

    // ❌ 應該命中：DELETE 方法變更資料，卻漏掉防護
    [HttpDelete]
    public IActionResult DeleteAccount()
    {
        return Ok();
    }

    // ❌ 應該命中：顯式使用 [IgnoreAntiforgeryToken] 關閉防護
    [IgnoreAntiforgeryToken]
    public IActionResult UnsafeTransferMoney(string to, decimal amount)
    {
        return Ok();
    }

    // 安全對照組（不應命中）：有正確掛上防護標籤
    [ValidateAntiForgeryToken]
    public IActionResult SafeTransfer(string to, decimal amount)
    {
        return Ok();
    }
}

// =============================================================================
// CWE-862: Missing Authorization (缺少授權驗證多場景全 Pattern 覆蓋測試)
// =============================================================================
public class AccountManageController : ControllerBase
{
    // ❌ 應該命中：敏感的 GET 請求，漏掉 [Authorize] 限制
    [HttpGet("api/admin/settings")]
    public IActionResult GetSystemSettings()
    {
        return Ok("Sensitive Data");
    }

    // ❌ 應該命中：變更資料的 POST 請求，漏掉 [Authorize] 限制
    [HttpPost("api/admin/users/delete")]
    public IActionResult DeleteUser(string userId)
    {
        return Ok("User Deleted");
    }

    // ❌ 應該命中：顯式宣告 [AllowAnonymous] 開放給所有人，屬於未授權危險訊號
    [AllowAnonymous]
    public IActionResult CriticalBypass()
    {
        return Ok("Bypassed");
    }

    //  安全對照組（不應命中）：使用標準的並列屬性宣告無參數防護
    [Authorize, HttpPost("api/user/update")]
    public IActionResult UpdateProfile()
    {
        return Ok("Updated");
    }

    //  安全對照組（不應命中）：使用標準的並列屬性宣告角色防護
    [Authorize(Roles = "Admin"), HttpDelete("api/system/reset")]
    public IActionResult TotalReset()
    {
        return Ok("Reset Done");
    }
}

// =============================================================================
// CWE-787: Out-of-bounds Write (記憶體越界寫入多場景全 Pattern 覆蓋測試)
// =============================================================================
public unsafe class OobWriteTestController
{
    // ❌ 應該命中 Pattern 1: 指標直接加法偏移或下標寫入，若 index 超出邊界即造成越界寫入
    public void TestPointerOob(int* ptr, int index, int value)
    {
        // 透過加法偏移寫入
        *(ptr + index) = value;

        // 透過指標陣列下標寫入
        ptr[index] = value;
    }

    // ❌ 應該命中 Pattern 2: Marshal.Copy 複製到 Unmanaged 指標時，長度完全由外部控制
    public void TestMarshalOob(int[] source, IntPtr dest, int length)
    {
        // 外部傳入的 length 若大於 dest 配置的空間，將導致越界寫入
        FakeMarshal.Copy(source, 0, dest, length);
    }

    // ❌ 應該命中 Pattern 3: stackalloc 緩衝區配置後，使用未經驗證的 index 進行寫入
    public void TestStackallocOob(int index, int value)
    {
        int* buffer = stackalloc int[10];
        
        // 若 index > 9，則觸發 Stack 越界寫入
        buffer[index] = value;
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeMarshal
{
    public static void Copy(int[] source, int startIndex, IntPtr destination, int length)
    {
        // 模擬寫入
    }
}

// =============================================================================
// CWE-22: Path Traversal (路徑遍歷多場景全 Pattern 覆蓋測試)
// =============================================================================
public class PathTraversalTestController
{
    // ❌ 應該命中 Pattern 1: 使用 FakeFile 直接讀寫拼接後的外部路徑
    public void TestFileReadWrite(string userInput)
    {
        // 讀取漏洞 (字串拼接)
        string rPath = "C:\\data\\templates\\" + userInput;
        string content = FakeFile.ReadAllText(rPath);

        // 寫入漏洞 (字串插值)
        FakeFile.WriteAllText($"C:\\data\\uploads\\{userInput}", "file content");
    }

    // ❌ 應該命中 Pattern 2: 建立 FakeFileStream 時直接傳入未過濾的拼接路徑
    public void TestFileStream(string userInput)
    {
        string sPath = "/var/www/uploads/" + userInput;
        var stream = new FakeFileStream(sPath, "Create");
    }

    // ❌ 應該命中 Pattern 3: 在 FakePath.Combine 中二度拼接，失去 Path.Combine 的安全防禦意義
    public void TestPathCombine(string userInput)
    {
        // Path.Combine 如果第二個參數包含拼接，且 userInput 內含 "../"，依舊會導致路徑遍歷
        string safeBase = "/var/storage";
        string targetPath = FakePath.Combine(safeBase, "user_" + userInput);
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeFile
{
    public static string ReadAllText(string path) => "";
    public static void WriteAllText(string path, string content) {}
}

public class FakeFileStream
{
    public FakeFileStream(string path, string mode) {}
}

public static class FakePath
{
    public static string Combine(string path1, string path2) => "";
}

// =============================================================================
// CWE-416: Use After Free (釋放後記憶體使用多場景全 Pattern 覆蓋測試)
// =============================================================================
public unsafe class UseAfterFreeTestController
{
    // ❌ 應該命中 Pattern 1: 記憶體被 Free 掉後，再次透過指標解引用寫入值
    public void TestPointerUseAfterFree(IntPtr rawPtr, int value)
    {
        int* ptr = (int*)rawPtr.ToPointer();
        
        // 釋放記憶體
        FakeMarshal.FreeHGlobal(rawPtr);

        // ⚠️ 漏洞：釋放後依然嘗試對記憶體位址寫入（會被 Pattern 1 抓到）
        *ptr = value;
    }

    // ❌ 應該命中 Pattern 2: 記憶體被 Free 掉後，又把該失效指標傳給其他方法
    public void TestMethodUseAfterFree(IntPtr rawPtr)
    {
        // 釋放記憶體
        FakeMarshal.FreeHGlobal(rawPtr);

        // ⚠️ 漏洞：釋放後將該指針傳遞給其他邏輯處理（會被 Pattern 2 抓到）
        LogPointerDetails(rawPtr);
    }

    // ❌ 應該命中 Pattern 3: 物件/控制代碼被 Dispose 後，又調用其內部方法
    public void TestHandleUseAfterFree(FakeSafeHandle handle)
    {
        // 關閉並釋放控制代碼資源
        handle.Dispose();

        // ⚠️ 漏洞：生命週期已結束，卻仍調用其方法（會被 Pattern 3 抓到）
        handle.DoSomethingWithResource();
    }

    // 輔助方法
    private void LogPointerDetails(IntPtr ptr) { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeMarshal
{
    public static void FreeHGlobal(IntPtr hglobal)
    {
        // 模擬釋放 Unmanaged 記憶體
    }
}

public class FakeSafeHandle : IDisposable
{
    public void Dispose()
    {
        // 模擬資源清理
    }

    public void DoSomethingWithResource()
    {
        // 模擬資源操作
    }
}

// =============================================================================
// CWE-125: Out-of-bounds Read (記憶體越界讀取多場景全 Pattern 覆蓋測試)
// =============================================================================
public unsafe class OobReadTestController
{
    // ❌ 應該命中 Pattern 1: 指標直接加法偏移或下標讀取，若 index 超出範圍則引發越界讀取
    public int TestPointerOobRead(int* ptr, int index)
    {
        // 透過加法偏移讀取
        int val1 = *(ptr + index);

        // 透過指標陣列下標讀取並直接回傳
        return ptr[index];
    }

    // ❌ 應該命中 Pattern 2: Marshal.Copy 讀取 Unmanaged 指標時，長度完全由外部控制
    public int[] TestMarshalOobRead(IntPtr source, int length)
    {
        int[] buffer = new int[10];
        
        // ⚠️ 漏洞：若外部傳入的 length 大於 source 配置的大小，將導致讀取越界
        FakeMarshal.Copy(source, buffer, 0, length);
        
        return buffer;
    }

    // ❌ 應該命中 Pattern 3: 在迴圈讀取指標時，終止條件使用外部控制的上限變數且無邊界核對
    public void TestLoopOobRead(int* ptr, int userInputLimit)
    {
        // ⚠️ 漏洞：如果 userInputLimit 大於指標實際長度，迴圈內將會發生越界讀取
        for (int i = 0; i < userInputLimit; i++)
        {
            int value = ptr[i];
            DoSomething(value);
        }
    }

    private void DoSomething(int val) { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeMarshal
{
    public static void Copy(IntPtr source, int[] destination, int destinationIndex, int length)
    {
        // 模擬從 Unmanaged 記憶體讀取資料到 Managed 陣列
    }
}

// =============================================================================
// CWE-78: OS Command Injection (作業系統指令注入多場景全 Pattern 覆蓋測試)
// =============================================================================
public class CommandInjectionTestController
{
    // ❌ 應該命中 Pattern 1: Process.Start 靜態方法直接拼接外部輸入
    public void TestDirectProcessStart(string userInput)
    {
        // 拼接成參數傳入
        FakeProcess.Start("ping", "-c 4 " + userInput);

        // 直接將外部輸入拼成完整指令執行
        FakeProcess.Start($"cmd.exe /c \"echo {userInput}\"");
    }

    // ❌ 應該命中 Pattern 2: 透過 ProcessStartInfo 欄位拼接參數或執行檔路徑
    public void TestProcessStartInfo(string userInput)
    {
        FakeProcessStartInfo info = new FakeProcessStartInfo();
        
        // 漏洞：FileName 被外部控制
        info.FileName = "/usr/bin/" + userInput;

        // 漏洞：Arguments 內含外部拼接字串
        info.Arguments = $"-type {userInput} -verbose";

        FakeProcess.Start(info);
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeProcessStartInfo
{
    public string FileName { get; set; } = string.Empty;
    public string Arguments { get; set; } = string.Empty;
}

public static class FakeProcess
{
    public static void Start(string fileName) { }
    public static void Start(string fileName, string arguments) { }
    public static void Start(FakeProcessStartInfo startInfo) { }
}

// =============================================================================
// CWE-94: Code Injection (程式碼注入多場景全 Pattern 覆蓋測試)
// =============================================================================
public class CodeInjectionTestController
{
    // ❌ 應該命中 Pattern 1: Roslyn CSharpScript 評估直接拼接的外部程式碼
    public async Task TestRoslynScripting(string userInput)
    {
        // 透過字串拼接注入
        string code1 = "Console.WriteLine(" + userInput + ");";
        await FakeCSharpScript.EvaluateAsync(code1);

        // 透過字串插值注入
        await FakeCSharpScript.EvaluateAsync($"int x = {userInput}; return x;");
    }

    // ❌ 應該命中 Pattern 2: 第三方腳本引擎（如 CSScript）動態編譯含有拼接的程式碼
    public void TestScriptEngine(dynamic engine, string userInput)
    {
        string dynamicCode = "public class Runner { public void Run() { " + userInput + " } }";
        engine.CompileCode(dynamicCode);
    }

    // ❌ 應該命中 Pattern 3: 動態運算式/動態 LINQ 查詢直接拼接外部字串
    public void TestDynamicLinq(dynamic queryableData, string userInput)
    {
        // ⚠️ 漏洞：動態 LINQ 中直接拼接 userInput 會導致內部語法解析器被注入惡意表達式
        queryableData.Where("Name == \"" + userInput + "\"");
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeCSharpScript
{
    public static Task<object> EvaluateAsync(string code)
    {
        return Task.FromResult<object>(null!);
    }
}

// =============================================================================
// CWE-120: Buffer Copy without Checking Size of Input (經典緩衝區溢位多場景全 Pattern 覆蓋測試)
// =============================================================================
public unsafe class BufferCopyTestController
{
    // ❌ 應該命中 Pattern 1: 直接呼叫不安全的底層 C 函式且無長度檢查
    public void TestUnsafeNativeCopy(char* dest, char* src, string format, string userInput)
    {
        // 經典的 strcpy 溢位：完全依賴 src 的 \0 結束符號，若 dest 空間不夠即發生溢位
        FakeNativeMethods.strcpy(dest, src);

        // 經典的 sprintf 溢位：直接將未限制長度的字串格式化進固定緩衝區
        FakeNativeMethods.sprintf(dest, format, userInput);
    }

    // ❌ 應該命中 Pattern 2: 指標逐字元複製迴圈，只檢查來源結束點，完全忽略目的端邊界限制
    public void TestUnsafeLoopCopy(byte* dest, byte* src)
    {
        // ⚠️ 漏洞：若 src 的長度大於 dest 所配置的記憶體，此 while 迴圈將無限寫入直到越界
        while (*src != 0)
        {
            *dest = *src;
            dest++;
            src++;
        }
    }

    // ❌ 應該命中 Pattern 3: 往 Unmanaged 空間複製時，長度直接塞 src.Length 而未校驗 dest 的實際容量
    public void TestMarshalBufferCopy(byte[] src, IntPtr dest)
    {
        // ⚠️ 漏洞：直接傳入 src.Length。如果 dest 實際配置的位元組數小於 src.Length，將引發記憶體損毀
        FakeMarshal.Copy(src, 0, dest, src.Length);
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeNativeMethods
{
    public static unsafe void strcpy(char* destination, char* source) { }
    public static unsafe void sprintf(char* buffer, string format, string arg) { }
}

public static class FakeMarshal
{
    public static void Copy(byte[] source, int startIndex, IntPtr destination, int length) { }
}

// =============================================================================
// CWE-434: Unrestricted Upload of File with Dangerous Type (未限制上傳危險類型檔案多場景全 Pattern 覆蓋測試)
// =============================================================================
public class FileUploadTestController
{
    // ❌ 應該命中 Pattern 1: 錯誤地只信任並檢查客戶端傳來的 ContentType
    public void TestInsecureContentTypeCheck(FakeIFormFile file)
    {
        // ⚠️ 漏洞：攻擊者可以輕鬆修改 HTTP Header 將有害的 .exe/.asp 檔改成 "image/png"
        if (file.ContentType == "image/png" || file.ContentType.Equals("image/jpeg"))
        {
            ProcessImage(file);
        }
    }

    // ❌ 應該命中 Pattern 2: 儲存檔案時直接拿原始 FileName 做路徑拼接，允許上傳惡意腳本（如 .cshtml / .php）
    public async Task TestInsecureFileNameSave(FakeIFormFile file, string uploadFolder)
    {
        // ⚠️ 漏洞：直接信任原始檔名，沒有取出副檔名做白名單過濾
        string targetFilePath = FakePath.Combine(uploadFolder, file.FileName);

        using (var stream = new FakeFileStream(targetFilePath, "Create"))
        {
            await file.CopyToAsync(stream);
        }
    }

    // ❌ 應該命中 Pattern 3: 直接在 FileStream 初始化中拼接原始檔名
    public void TestDirectStreamUpload(FakeIFormFile file)
    {
        // ⚠️ 漏洞：直接將不安全的 FileName 用於檔案建立
        using (var stream = new FakeFileStream("/var/www/uploads/", file.FileName, "Create"))
        {
            // 執行寫入
        }
    }

    private void ProcessImage(FakeIFormFile file) { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public interface FakeIFormFile
{
    string ContentType { get; }
    string FileName { get; }
    Task CopyToAsync(object target);
}

public static class FakePath
{
    public static string Combine(string path1, string path2) => path1 + "/" + path2;
}

public class FakeFileStream : IDisposable
{
    public FakeFileStream(string path, string mode) { }
    public FakeFileStream(string basePath, string fileName, string mode) { }
    public void Dispose() { }
}

// =============================================================================
// CWE-476: Null Pointer Dereference (空值取值多場景全 Pattern 覆蓋測試)
// =============================================================================
public class NullDerefTestController
{
    // ❌ 應該命中 Pattern 1: 使用 'as' 轉型後，完全沒檢查是否轉型成功 (是否為 null) 就直接點出成員
    public void TestAsCastNullDeref(object input)
    {
        var user = input as FakeUser;
        
        // ⚠️ 漏洞：若 input 不是 FakeUser，user 會是 null，此處直接讀取會崩潰
        string name = user.GetRoleName();
    }

    // ❌ 應該命中 Pattern 2: LINQ FirstOrDefault 找不到元件時會回傳 null，卻直接存取屬性
    public void TestLinqFirstOrDefaultNullDeref(FakeList list)
    {
        var item = list.FirstOrDefault(x => x.IsActive);

        // ⚠️ 漏洞：若集合中沒有符合條件的項目，item 為 null，直接讀取其 Id 屬性引發異常
        int id = item.Id;
    }

    // ❌ 應該命中 Pattern 3: 邏輯錯亂，在判定為 null 的條件分支內部，竟然還去呼叫它的方法
    public void TestExplicitNullCheckLogicError(FakeUser user)
    {
        if (user == null)
        {
            // ⚠️ 漏洞：這裡已經確定 user 是 null 了，卻在括號內調用它（最常見的複製貼上排版錯誤）
            user.ResetSession();
        }
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeUser
{
    public int Id { get; set; }
    public bool IsActive { get; set; }
    public string GetRoleName() => "Admin";
    public void ResetSession() { }
}

public class FakeList
{
    private List<FakeUser> _items = new List<FakeUser>();
    
    // 模擬 LINQ 擴充方法的形式，確保語意符合，同時在單檔中不報錯
    public FakeUser FirstOrDefault(Func<FakeUser, bool> predicate)
    {
        return null; // 模擬可能回傳 null 的情境
    }
}

// =============================================================================
// CWE-121: Stack-based Buffer Overflow (堆疊緩衝區溢位多場景全 Pattern 覆蓋測試)
// =============================================================================
public unsafe class StackBufferOverflowTestController
{
    // ❌ 應該命中 Pattern 1: stackalloc 緩衝區建立後，使用未校驗的 index 進行指標寫入
    public void TestStackIndexOobWrite(int index, int value)
    {
        // 在 Stack 上配置 10 個 int 大小的空間
        int* buffer = stackalloc int[10];

        // 透過加法偏移寫入（如果 index 外部可控且大於 9，將造成堆疊寫入溢位）
        *(buffer + index) = value;

        // 透過下標直接寫入
        buffer[index] = value;
    }

    // ❌ 應該命中 Pattern 2: 堆疊指標逐位複製，僅依賴來源端終止符，造成堆疊溢位
    public void TestStackLoopCopy(byte* src)
    {
        // 在 Stack 上配置固定 512 位元組
        byte* dest = stackalloc byte[512];

        // ⚠️ 漏洞：如果 src 的長度遠大於 512 位元組，此迴圈將持續向後移動 dest 指標並寫入，破壞 Stack 框架
        while (*src != 0)
        {
            *dest = *src;
            dest++;
            src++;
        }
    }

    // ❌ 應該命中 Pattern 3: 直接使用未經限制的外部輸入數值來宣告 stackalloc 的大小
    public void TestDynamicStackallocAllocation(int userInputSize)
    {
        // ⚠️ 漏洞：C# 的 Stack 大小非常有限（預設通常為 1MB 左右）。
        // 如果 userInputSize 是一個極大的整數，將在執行期直接引發 StackOverflowException 導致程序立即崩潰
        char* dynamicBuffer = stackalloc char[userInputSize];
        
        DoSomething(dynamicBuffer);
    }

    private void DoSomething(char* ptr) { }
}

// =============================================================================
// CWE-502: Deserialization of Untrusted Data (不安全的反序列化多場景全 Pattern 覆蓋測試)
// =============================================================================
public class DeserializationTestController
{
    // ❌ 應該命中 Pattern 1: Newtonsoft.Json 配置了危險的 TypeNameHandling 參數
    public void TestNewtonsoftInsecureDeserialization(string jsonInput)
    {
        FakeJsonSerializerSettings settings = new FakeJsonSerializerSettings();
        
        // ⚠️ 漏洞配置：TypeNameHandling.All 或 Objects 會導致 JSON 還原時任意引發自訂的蓋設解構子，造成 RCE
        settings.TypeNameHandling = FakeTypeNameHandling.All;

        // 呼叫物件反序列化
        object obj = FakeJsonConvert.DeserializeObject(jsonInput, settings);
    }

    // ❌ 應該命中 Pattern 2: 使用官方點名禁用的安全殺手 BinaryFormatter
    public void TestBinaryFormatterDeserialization(Stream streamInput)
    {
        FakeBinaryFormatter formatter = new FakeBinaryFormatter();

        // ⚠️ 漏洞：BinaryFormatter 即使完全不調整設定，預設反序列化也是 100% 具有程式碼注入漏洞
        object data = formatter.Deserialize(streamInput);
    }

    // ❌ 應該命中 Pattern 3: 使用 NetDataContractSerializer
    public void TestNetDataContractSerializer(Stream streamInput)
    {
        FakeNetDataContractSerializer serializer = new FakeNetDataContractSerializer();

        // ⚠️ 漏洞：類似於 BinaryFormatter，會內嵌並信任資料流中的強型別資訊
        object result = serializer.ReadObject(streamInput);
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public enum FakeTypeNameHandling
{
    None,
    Objects,
    All
}

public class FakeJsonSerializerSettings
{
    public FakeTypeNameHandling TypeNameHandling { get; set; } = FakeTypeNameHandling.None;
}

public static class FakeJsonConvert
{
    public static object DeserializeObject(string json, FakeJsonSerializerSettings settings) => null!;
    public static T DeserializeObject<T>(string json, FakeJsonSerializerSettings settings) => default!;
}

public class FakeBinaryFormatter
{
    public object Deserialize(Stream serializationStream) => null!;
}

public class FakeNetDataContractSerializer
{
    public object ReadObject(Stream stream) => null!;
}

// =============================================================================
// CWE-122: Heap-based Buffer Overflow (堆積緩衝區溢位多場景全 Pattern 覆蓋測試)
// =============================================================================
public unsafe class HeapBufferOverflowTestController
{
    // ❌ 應該命中 Pattern 1: 在 Unmanaged Heap 分配固定空間後，使用外部可控的 index 進行指標寫入
    public void TestHeapIndexOobWrite(int index, int value)
    {
        // 在 Heap 上分配 32 位元組 (相當於 8 個 int)
        IntPtr hGlobal = FakeMarshal.AllocHGlobal(32);
        int* ptr = (int*)hGlobal.ToPointer();

        // ⚠️ 漏洞：透過加法偏移寫入（若 index 外部可控且大於 7，將破壞 Heap 區塊結構）
        *(ptr + index) = value;

        // ⚠️ 漏洞：透過下標直接寫入
        ptr[index] = value;

        FakeMarshal.FreeHGlobal(hGlobal);
    }

    // ❌ 應該命中 Pattern 2: 堆積指標逐位複製，僅依賴來源端終止符，造成典型的 Heap 溢位
    public void TestHeapLoopCopy(byte* src)
    {
        // 在 Heap 上分配 64 位元組
        IntPtr hGlobal = FakeMarshal.AllocHGlobal(64);
        byte* dest = (byte*)hGlobal.ToPointer();

        // ⚠️ 漏洞：如果 src 的長度遠大於 64 位元組，此迴圈會持續向後寫入並踩壞後續的 Heap Chunk Header
        while (*src != 0)
        {
            *dest = *src;
            dest++;
            src++;
        }

        FakeMarshal.FreeHGlobal(hGlobal);
    }

    // ❌ 應該命中 Pattern 3: 往 Heap 空間複製資料時，直接使用 src.Length 作為參數，完全忽略 Heap 配置的邊界
    public void TestHeapMarshalCopy(byte[] src)
    {
        // 在 Heap 上僅僅配置了 16 個位元組
        IntPtr hGlobal = FakeMarshal.AllocHGlobal(16);

        // ⚠️ 漏洞：直接傳入 src.Length。如果傳入的 src 陣列大於 16 個位元組，將引發嚴重的 Heap 溢位損毀
        FakeMarshal.Copy(src, 0, hGlobal, src.Length);

        FakeMarshal.FreeHGlobal(hGlobal);
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeMarshal
{
    public static IntPtr AllocHGlobal(int cb) => IntPtr.Zero;
    public static void FreeHGlobal(IntPtr hglobal) { }
    public static void Copy(byte[] source, int startIndex, IntPtr destination, int length) { }
}

// =============================================================================
// CWE-863: Incorrect Authorization (錯誤的授權驗證多場景全 Pattern 覆蓋測試)
// =============================================================================
public class AdminManageController : FakeControllerBase
{
    // ❌ 應該命中 Pattern 1: 雖然寫了 [Authorize]，但並列了 [AllowAnonymous]，導致防護被框架判定無效
    [Authorize, AllowAnonymous]
    public FakeIActionResult DisableSecuritySystem()
    {
        return Ok("System Disabled");
    }

    // ❌ 應該命中 Pattern 1 (變體): 帶有角色限制的 [Authorize]，同樣會被同行的 [AllowAnonymous] 擊穿
    [Authorize(Roles = "SuperAdmin"), AllowAnonymous]
    public FakeIActionResult DirectBypassWithRoles()
    {
        return Ok("Bypassed SuperAdmin Roles");
    }

    // ❌ 應該命中 Pattern 2: 方法層級單獨覆蓋宣告 [AllowAnonymous]，使得敏感的 POST 路由完全對外公開
    [AllowAnonymous]
    [HttpPost("api/admin/purge-database")]
    public FakeIActionResult PurgeDatabase()
    {
        return Ok("Database Purged");
    }

    // ❌ 應該命中 Pattern 3: 自訂權限判斷時，錯誤地僅核對 Name 是否為硬編碼的 "Admin"，這無法防範多租戶橫向越權
    public FakeIActionResult CheckUserAccess(FakeClaimsPrincipal user)
    {
        // ⚠️ 授權邏輯缺陷：僅驗證使用者帳號字串，而非系統角色、憑證或 Policy 策略
        if (user.Identity.Name == "Admin")
        {
            return Ok("Access Granted to Softcoded Logic");
        }

        return Unauthorized();
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
[AttributeUsage(AttributeTargets.All, AllowMultiple = true)]
public class AuthorizeAttribute : Attribute 
{
    public string Roles { get; set; } = string.Empty;
}

[AttributeUsage(AttributeTargets.All)]
public class AllowAnonymousAttribute : Attribute { }

[AttributeUsage(AttributeTargets.Method)]
public class HttpPostAttribute : Attribute 
{
    public HttpPostAttribute(string template) { }
}

public class FakeControllerBase
{
    protected FakeIActionResult Ok(string content) => null!;
    protected FakeIActionResult Unauthorized() => null!;
}

public interface FakeIActionResult { }

public class FakeClaimsPrincipal
{
    public FakeIdentity Identity { get; set; } = new FakeIdentity();
}

public class FakeIdentity
{
    public string Name { get; set; } = string.Empty;
}

// =============================================================================
// CWE-20: Improper Input Validation (輸入驗證不當多場景全 Pattern 覆蓋測試)
// =============================================================================
public class InputValidationTestController
{
    // ❌ 應該命中 Pattern 1: 數值型別輸入完全沒確認是否小於等於零或是否過大，直接用來配置內部陣列
    public void TestUnvalidatedAllocation(int userInputLength)
    {
        // ⚠️ 漏洞：若 userInputLength 為負數會引發 OverflowException；若極大則會導致 OutOfMemoryException 阻斷服務
        var dataBuffer = new byte[userInputLength];
        
        DoProcess(dataBuffer);
    }

    // ❌ 應該命中 Pattern 2: 開放式重新導向 (Open Redirection)
    public FakeIActionResult TestOpenRedirection(string targetUrl)
    {
        // ⚠️ 漏洞：完全信任外部傳入的 targetUrl。攻擊者可以傳入 "http://malicious-site.com"，藉此釣魚欺騙使用者
        return FakeRedirect(targetUrl);
    }

    // ❌ 應該命中 Pattern 3: 不安全的動態型別載入 (反射攻擊入門)
    public void TestInsecureReflection(string userTypeName)
    {
        // ⚠️ 漏洞：直接將外部字串傳給 Type.GetType，攻擊者可藉此在記憶體中尋找非預期的系統物件或小工具（Gadgets）
        Type unsafeType = Type.GetType(userTypeName);
        
        if (unsafeType != null)
        {
            Activator.CreateInstance(unsafeType);
        }
    }

    // 輔助方法與物件結構
    private void DoProcess(byte[] buffer) { }
    private FakeIActionResult FakeRedirect(string url) => null!;
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public interface FakeIActionResult { }

// =============================================================================
// CWE-284: Improper Access Control (存取控制不當多場景全 Pattern 覆蓋測試)
// =============================================================================

// ❌ 應該命中 Pattern 1: 類別名稱明確是 Admin 且包含管理方法，卻完全沒有 [Authorize] 保護，導致任何匿名用戶皆可訪問
public class AdminUserManagementController : FakeControllerBase
{
    public FakeIActionResult DeleteUserAccount(int userId)
    {
        return Ok($"User {userId} has been deleted.");
    }
}

public class GlobalSecuritySettings
{
    // ❌ 應該命中 Pattern 2: 敏感的加解密密鑰或主密碼使用 public static 公開暴露，構成不安全物件與數據篡改風險
    public static string MasterPrivateKey = "SuperSecretKey123!";
    public static byte[] CryptoInitializationVector = new byte[] { 0x01, 0x02, 0x03 };
}

// ❌ 應該命中 Pattern 3: 動態服務合約方法對外公開，卻沒有任何層級的宣告限制
[FakeServiceContract]
public interface IInternalPaymentService
{
    [FakeOperationContract]
    void TransferFundsWithoutVerification(string fromAccount, string toAccount, decimal amount);
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeControllerBase
{
    protected FakeIActionResult Ok(string content) => null!;
}

public interface FakeIActionResult { }

[AttributeUsage(AttributeTargets.Interface)]
public class FakeServiceContractAttribute : Attribute { }

[AttributeUsage(AttributeTargets.Method)]
public class FakeOperationContractAttribute : Attribute { }

// =============================================================================
// CWE-200: Exposure of Sensitive Information (敏感資訊洩漏多場景全 Pattern 覆蓋測試)
// =============================================================================
public class InformationExposureTestController : FakeControllerBase
{
    // ❌ 應該命中 Pattern 1: 在異常中直接對外回傳 StackTrace 或 ToString() 內容
    public FakeIActionResult TestExceptionLeak()
    {
        try
        {
            DoDangerousDatabaseOperation();
            return Ok("Success");
        }
        catch (Exception ex)
        {
            // ⚠️ 漏洞：直接將系統堆疊資訊與程式碼結構暴露給終端用戶
            return FakeBadRequest(ex.ToString());
        }
    }

    // ❌ 應該命中 Pattern 2: 在常規日誌或輸出中直接拼接敏感的 ConnectionString
    public void TestLogSensitiveConfig(FakeConfiguration config)
    {
        // ⚠️ 漏洞：將包含帳號密碼的資料庫連線字串直接寫入一般 Log 中，極易導致內部人員或稽核外洩
        FakeLogger.Log("Initializing database connection with: " + config.ConnectionString);
    }

    // ❌ 應該命中 Pattern 3: 直接將整個敏感組態區段序列化為 JSON 丟給前端
    public FakeIActionResult TestDumpConfigSection(FakeConfiguration config)
    {
        // ⚠️ 漏洞：直接將整組連線字串組態包成 JSON 回傳給前端 API 請求
        return FakeJson(config.GetSection("ConnectionStrings"));
    }

    private void DoDangerousDatabaseOperation() => throw new NotImplementedException();
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeControllerBase
{
    protected FakeIActionResult Ok(string content) => null!;
    protected FakeIActionResult FakeBadRequest(string content) => null!;
    protected FakeIActionResult FakeJson(object obj) => null!;
}

public interface FakeIActionResult { }

public static class FakeLogger
{
    public static void Log(string message) { }
}

public class FakeConfiguration
{
    public string ConnectionString { get; set; } = "Server=myServerAddress;Database=myDataBase;Uid=myUsername;Pwd=myPassword;";
    public object GetSection(string sectionName) => null!;
}

// =============================================================================
// CWE-306: Missing Authentication for Critical Function (關鍵功能缺少身份驗證多場景全 Pattern 覆蓋測試)
// =============================================================================
public class BankTransactionController : FakeControllerBase
{
    private readonly IFakePaymentService _paymentService;

    public BankTransactionController(IFakePaymentService paymentService)
    {
        _paymentService = paymentService;
    }

    // ❌ 應該命中 Pattern 1: 此 API 執行敏感扣款，掛上了 HttpPost 卻完全沒有任何 [Authorize] 機制
    [FakeHttpPost("api/v1/wallet/deduct")]
    public FakeIActionResult DeductUserWallet(string accountId, decimal amount)
    {
        // ⚠️ 關鍵漏洞：任何人都可以任意偽造 HTTP POST 請求直接扣款
        _paymentService.ExecuteCriticalAction(accountId, amount);
        return Ok("Deducted successfully");
    }

    // ❌ 應該命中 Pattern 2: 處理資金轉移的核心方法，卻明確加了 [AllowAnonymous] 解除所有身份限制
    [AllowAnonymous]
    [FakeHttpPost("api/v1/wallet/transfer-wire")]
    public FakeIActionResult TransferWireFunds(string fromAcc, string toAcc, decimal amount)
    {
        // ⚠️ 關鍵漏洞：主動放開權限，使任何人均能存取此高價值、涉及核心資產變動的內部服務方法
        _paymentService.TransferFunds(fromAcc, toAcc, amount);
        return Ok("Transfer completed");
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
[AttributeUsage(AttributeTargets.All)]
public class AuthorizeAttribute : Attribute { }

[AttributeUsage(AttributeTargets.All)]
public class AllowAnonymousAttribute : Attribute { }

[AttributeUsage(AttributeTargets.Method)]
public class FakeHttpPostAttribute : Attribute 
{
    public FakeHttpPostAttribute(string template) { }
}

public class FakeControllerBase
{
    protected FakeIActionResult Ok(string content) => null!;
}

public interface FakeIActionResult { }

public interface IFakePaymentService
{
    void TransferFunds(string from, string to, decimal amt);
    void ExecuteCriticalAction(string account, decimal amt);
}

// =============================================================================
// CWE-918: Server-Side Request Forgery (伺服器端請求偽造多場景全 Pattern 覆蓋測試)
// =============================================================================
public class SsrfTestController
{
    // ❌ 應該命中 Pattern 1: HttpClient 直接傳入拼接或插值的外部字串
    public async Task TestHttpClientSsrf(FakeHttpClient client, string userInput)
    {
        // 漏洞：字串拼接 URL
        await client.GetAsync("https://api.partner.com/v1/data?user=" + userInput);

        // 漏洞：字串插值 URL
        string content = await client.GetStringAsync($"https://{userInput}/config.json");
    }

    // ❌ 應該命中 Pattern 2: 在建構 Uri 物件時引入外部字串
    public void TestUriConstructorSsrf(string userInput)
    {
        // ⚠️ 漏洞：攻擊者如果傳入 "localhost:8080/admin"，Uri 將會被導向內部敏感端點
        Uri targetUri = new Uri("http://internal-service.local/api/" + userInput);
        
        DoSomethingWithUri(targetUri);
    }

    // ❌ 應該命中 Pattern 3: 傳統 WebRequest 靜態建立方法中包含拼接
    public void TestWebRequestSsrf(string userInput)
    {
        // ⚠️ 漏洞：直接將輸入做為 WebRequest 的目標路徑
        var request = FakeWebRequest.Create($"http://example.com/fetch?url={userInput}");
    }

    private void DoSomethingWithUri(Uri uri) { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeHttpClient
{
    public Task<object> GetAsync(string requestUri) => Task.FromResult<object>(null!);
    public Task<string> GetStringAsync(string requestUri) => Task.FromResult(string.Empty);
}

public static class FakeWebRequest
{
    public static object Create(string requestUri) => null!;
}

// =============================================================================
// CWE-77: Command Injection (命令注入多場景全 Pattern 覆蓋測試)
// =============================================================================
public class CommandInjectionTestController
{
    // ❌ 應該命中 Pattern 1: 在 Process.Start 的引數中直接拼接或插值外部資料
    public void TestDirectProcessStart(string userInput)
    {
        // 漏洞：字串拼接參數
        FakeProcess.Start("ping", "-c 4 " + userInput);

        // 漏洞：字串插值參數
        FakeProcess.Start("curl", $"https://secure-api.internal/log?data={userInput}");
    }

    // ❌ 應該命中 Pattern 2 & 3: 使用 ProcessStartInfo 物件時，將外部輸入拼接至敏感屬性
    public void TestProcessStartInfoProperties(string userInput)
    {
        FakeProcessStartInfo info = new FakeProcessStartInfo();

        // ⚠️ 漏洞 (Pattern 2): 將未過濾的資料拼接後，直接指派給 Arguments
        info.Arguments = "/c echo " + userInput;

        // ⚠️ 漏洞 (Pattern 3): 直接將外部拼接資料指派給 FileName 執行檔路徑
        info.FileName = "/usr/bin/" + userInput;

        FakeProcess.Start(info);
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeProcess
{
    public static void Start(string fileName, string arguments) { }
    public static void Start(FakeProcessStartInfo startInfo) { }
}

public class FakeProcessStartInfo
{
    public string FileName { get; set; } = string.Empty;
    public string Arguments { get; set; } = string.Empty;
}

// =============================================================================
// CWE-639: Authorization Bypass Through User-Controlled Key (IDOR 全 Pattern 覆蓋測試)
// =============================================================================
public class OrderController : FakeControllerBase
{
    private readonly IFakeRepository _repository;

    public OrderController(IFakeRepository repository)
    {
        _repository = repository;
    }

    // ❌ 應該命中 Pattern 1: 依賴外部傳入的 orderId 撈取發票/訂單後直接回傳，任何登入者修改 ID 就能看別人的資料
    public FakeIActionResult GetInvoiceDetails(int orderId)
    {
        // ⚠️ 漏洞：直接用 orderId 撈取資源，沒有加上當前登入者的身分稽核
        var invoice = _repository.GetById(orderId);
        return FakeOk(invoice);
    }

    // ❌ 應該命中 Pattern 2: 更新操作中，直接把外部可控的整顆物件送進資料庫，可能導致橫向越權修改他人的訂單
    public FakeIActionResult UpdateOrderInfo(FakeOrder order)
    {
        // ⚠️ 漏洞：沒有核對目前操作者的 UserID 是否等於 order.OwnerId
        _repository.Update(order);
        return FakeOk("Updated");
    }

    // ❌ 應該命中 Pattern 3: 拼接不安全的物件參照查詢字串
    public void GetRawOrderLog(string targetId)
    {
        // ⚠️ 漏洞：僅使用了資源本身的 ID 作為單一查詢條件，嚴重缺乏多租戶資料隔離機制
        string sqlQuery = FakeString.Format("SELECT * FROM Orders WHERE Id = {0}", targetId);
        
        _repository.ExecuteRaw(sqlQuery);
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeControllerBase
{
    protected FakeIActionResult FakeOk(object obj) => null!;
}

public interface FakeIActionResult { }

public class FakeOrder
{
    public int Id { get; set; }
    public string OwnerId { get; set; } = string.Empty;
    public string Data { get; set; } = string.Empty;
}

public interface IFakeRepository
{
    object GetById(int id);
    void Update(FakeOrder entity);
    void ExecuteRaw(string query);
}

public static class FakeString
{
    public static string Format(string format, string arg0) => string.Empty;
}

// =============================================================================
// CWE-770: Allocation of Resources Without Limits (資源分配未限制全 Pattern 覆蓋測試)
// =============================================================================
public class ResourceExhaustionController
{
    // ❌ 應該命中 Pattern 1: 依賴外部傳入的 size 進行大塊記憶體（陣列）配置
    public void AllocateUserBuffer(int size)
    {
        // ⚠️ 漏洞：如果攻擊者傳入 int.MaxValue，會直接引發 OutOfMemoryException 導致行程崩潰
        byte[] buffer = new byte[size];
        DoSomething(buffer);
    }

    // ❌ 應該命中 Pattern 2: 將外部控制的數值直接當作非同步延遲或休眠時間
    public void SetRequestTimeout(int timeoutMs)
    {
        // ⚠️ 漏洞：傳入極大的數值會導致此執行緒/工作長期處於掛起狀態，迅速耗盡伺服器連線池
        FakeTask.Delay(timeoutMs);
    }

    // ❌ 應該命中 Pattern 3: 以外部輸入作為迴圈次數，且內部包含高耗能運算
    public void ProcessDataPackages(int count, IFakeCryptoService cryptoService)
    {
        // ⚠️ 漏洞：沒有對 count 進行最大上限限制（例如限制最多 100 次），會造成 CPU 100% 阻斷服務
        for (int i = 0; i < count; i++)
        {
            cryptoService.ExpensiveOperation("data_payload");
        }
    }

    private void DoSomething(byte[] data) { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeTask
{
    public static void Delay(int millisecondsDelay) { }
}

public interface IFakeCryptoService
{
    void ExpensiveOperation(string input);
}

// =============================================================================
// CWE-287: Improper Authentication (身分驗證不當多場景全 Pattern 覆蓋測試)
// =============================================================================
public class AuthenticationTestController
{
    // ❌ 應該命中 Pattern 1: 登入方法雖然接收了 password，但撈出 user 後卻直接核發 Token 且完全沒有密碼比對邏輯
    public FakeIActionResult LoginWorkflow(string username, string password, IFakeUserRepository repo, IFakeAuthService auth)
    {
        var user = repo.FindUser(username);
        // ⚠️ 嚴重漏洞：只要帳號存在，完全繞過密碼檢查，直接發放 Token 登入
        return FakeOk(auth.IssueToken(user));
    }

    // ❌ 應該命中 Pattern 2: 憑空信任外部傳入、極易被 Proxy 竄改的 Request Header 方法來進行登入
    public FakeIActionResult HeaderBasedAuth(FakeHttpRequest request)
    {
        // ⚠️ 漏洞：攻擊者只要在 HTTP 請求加入 X-User-ID: admin，就能直接模擬成管理者登入
        string userId = request.GetHeaderValue("X-User-ID");
        FakeSignIn(userId);
        return FakeOk("Logged In via Header");
    }

    // ❌ 應該命中 Pattern 3: 配置 JWT Token 的驗證選項時，直接關閉了簽章校驗
    public void ConfigureJwtParameters(FakeTokenValidationParameters parameters)
    {
        // ⚠️ 漏洞：將 ValidateIssuerSigningKey 設為 false 意味著伺服器將不再核對金鑰，會無條件接受任何偽造的 JWT
        parameters.ValidateIssuerSigningKey = false;
    }

    // 輔助方法
    private FakeIActionResult FakeOk(string data) => null!;
    private void FakeSignIn(string userId) { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public interface FakeIActionResult { }

public class FakeUser
{
    public string Username { get; set; } = string.Empty;
    public string PasswordHash { get; set; } = string.Empty;
}

public interface IFakeUserRepository
{
    FakeUser FindUser(string username);
}

public interface IFakeAuthService
{
    string IssueToken(FakeUser user);
}

public class FakeHttpRequest
{
    public string GetHeaderValue(string headerName) => string.Empty;
}

public class FakeTokenValidationParameters
{
    public bool ValidateIssuerSigningKey { get; set; } = true;
}

// =============================================================================
// CWE-269: Improper Privilege Management (權限管理不當多場景全 Pattern 覆蓋測試)
// =============================================================================
public class PrivilegeManagementTestController
{
    // ❌ 應該命中 Pattern 1: 呼叫了特權提升模擬，卻未使用 using 區塊包裹。
    // 如果中途程式碼發生 Exception，系統權限將永遠卡在管理員狀態，造成特權流失漏洞。
    public void DangerImpersonationWorkflow(FakeWindowsIdentity identity)
    {
        // ⚠️ 漏洞：獨立宣告變數，若後續未顯式且安全地呼叫 context.Undo() 將導致特權流失
        FakeWindowsImpersonationContext context = identity.Impersonate();
        
        DoSensitiveFileSystemOperations();
    }

    // ❌ 應該命中 Pattern 2: 允許前端輸入直接控制角色分配
    public void UpdateUserPrivileges(FakeAppUser user, string newRole)
    {
        // ⚠️ 漏洞：直接信任外部傳入的 newRole 字串。
        // 攻擊者只要將參數設為 "Admin" 就能實現垂直特權提升。
        user.AddRole(newRole);
    }

    // ❌ 應該命中 Pattern 3: 直接強行將全域執行緒主體提升為高權限角色
    public void ElevateThreadToAdmin()
    {
        // ⚠️ 漏洞：繞過正常的身分驗證與授權流向，直接強制覆寫當前執行緒權限
        FakeThread.CurrentPrincipal = new FakeGenericPrincipal(
            new FakeGenericIdentity("SystemSystem"), 
            new string[] { "Admin" }
        );
    }

    private void DoSensitiveFileSystemOperations() { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeWindowsImpersonationContext : IDisposable
{
    public void Undo() { }
    public void Dispose() { }
}

public class FakeWindowsIdentity
{
    public FakeWindowsImpersonationContext Impersonate() => new FakeWindowsImpersonationContext();
}

public class FakeAppUser
{
    public void AddRole(string role) { }
}

public static class FakeThread
{
    public static object CurrentPrincipal { get; set; } = null!;
}

public class FakeGenericIdentity
{
    public FakeGenericIdentity(string name) { }
}

public class FakeGenericPrincipal
{
    public FakeGenericPrincipal(FakeGenericIdentity identity, string[] roles) { }
}

// =============================================================================
// CWE-119: Improper Restriction of Operations within Bounds (廣義緩衝區邊界破壞全 Pattern 覆蓋)
// =============================================================================
public unsafe class MemoryBufferBoundsTestController
{
    // ❌ 應該命中 Pattern 1: Unsafe 指標未經任何 If 邊界限制，直接進行加法偏移寫入或索引寫入
    public void TestPointerBoundsWrite(int* rawBuffer, int offset, int val)
    {
        // ⚠️ 漏洞：若 offset 超出該指標實際配置的區塊大小，將直接踩壞相鄰記憶體
        *(rawBuffer + offset) = val;

        // ⚠️ 漏洞：未經校驗的指標下標寫入
        rawBuffer[offset] = val;
    }

    // ❌ 應該命中 Pattern 2: 使用不安全的 Unsafe/MemoryMarshal 繞過型別與長度安全檢查
    public void TestUnsafeTypeCasting(void* secretPointer, FakeSpan<byte> byteSpan)
    {
        // ⚠️ 漏洞：強行將任一 void 指標轉換為強型別參照，若結構大小不符會觸發越界讀寫
        ref int insecureRef = ref FakeUnsafe.AsRef<int>(secretPointer);
        insecureRef = 999;

        // ⚠️ 漏洞：將 byte 類型的 Span 強轉為 char 類型的 Span，若原始長度非偶數，將導致結尾截斷或讀取越界
        FakeSpan<char> charSpan = FakeMemoryMarshal.Cast<byte, char>(byteSpan);
    }

    // ❌ 應該命中 Pattern 3: 在 Unmanaged 記憶體複製時，傳入未與目標緩衝區大小掛鉤的長度參數
    public void TestMarshalCopyBounds(byte[] sourceArray, IntPtr destinationPointer, int lengthToCopy)
    {
        // ⚠️ 漏洞：直接信任外部傳入的 lengthToCopy。如果該長度大於 destinationPointer 配置的大小，將引發 Native 記憶體溢位
        FakeMarshal.Copy(sourceArray, 0, destinationPointer, lengthToCopy);
    }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeUnsafe
{
    // C# 允許透過 ref 關鍵字回傳參考
    public static ref T AsRef<T>(void* ptr)
    {
        static ref T GetNullRef() => ref *(default(T)*);
        return ref GetNullRef();
    }
}

public class FakeSpan<T> { }

public static class FakeMemoryMarshal
{
    public static FakeSpan<TTo> Cast<TFrom, TTo>(FakeSpan<TFrom> span) => new FakeSpan<TTo>();
}

public static class FakeMarshal
{
    public static void Copy(byte[] source, int startIndex, IntPtr destination, int length) { }
}

// =============================================================================
// CWE-798: Use of Hard-coded Credentials (使用寫死的身分憑證全 Pattern 覆蓋測試)
// =============================================================================
public class HardcodedCredentialsTestController
{
    // ❌ 應該命中 Pattern 2: 精準對位常數字串內容
    public void TestHardcodedVariables()
    {
        // ⚠️ 漏洞：完全吻合 Pattern 2 的硬編碼常數字串值
        string my_api_key = "AIzaSyA1234567890-B_ExampleKeyString";
        string dbPassword = "SuperSecurePassword123!";

        DoSomething(my_api_key, dbPassword);
    }

    // ❌ 應該命中 Pattern 1: 包含 Password= 的資料庫連線字串
    public void TestHardcodedConnectionString()
    {
        // ⚠️ 漏洞：字串內容包含 Password=，會觸發 Semgrep 的局部字串萬用字元（...）比對機制
        string connectionString = "Server=myServerAddress;Database=myDataBase;Uid=myUsername;Password=MySecretPassword999;";

        FakeDatabaseConnection.Connect(connectionString);
    }

    // ❌ 應該命中 Pattern 3: 對稱加密金鑰物件直接被具現化
    public void TestHardcodedCryptoKey()
    {
        // ⚠️ 漏洞：不論裡面怎麼轉 byte，只要調用了 new FakeSymmetricSecurityKey 結構就直接攔截
        var securityKey = new FakeSymmetricSecurityKey(FakeEncoding.UTF8.GetBytes("MySuperSecretSigningKey2026!"));

        DoCryptoOperation(securityKey);
    }

    private void DoSomething(string k, string p) { }
    private void DoCryptoOperation(object keyObj) { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeSymmetricSecurityKey
{
    public FakeSymmetricSecurityKey(byte[] key) { }
}

public static class FakeEncoding
{
    public static FakeUtf8 UTF8 { get; } = new FakeUtf8();
}

public class FakeUtf8
{
    public byte[] GetBytes(string s) => new byte[0];
}

public static class FakeDatabaseConnection
{
    public static void Connect(string connectionString) { }
}

// =============================================================================
// CWE-190: Integer Overflow or Wraparound (整數溢位與迴繞多場景全 Pattern 覆蓋測試)
// =============================================================================
public class IntegerOverflowTestController
{
    // ❌ 應該命中 Pattern 1: 計算總大小時直接進行乘法
    public void AllocateBuffer(int count, int itemSize)
    {
        // ⚠️ 漏洞：若 count 與 itemSize 極大，乘法後會產生負數，導致後續配置錯誤
        int totalBytes = count * itemSize;
        
        DoAllocation(totalBytes);
    }

    // ❌ 應該命中 Pattern 2: 處理帳戶積分或金額累加時，直接使用 +=
    public void TopUpUserBalance(ref int currentBalance, int topUpAmount)
    {
        // ⚠️ 漏洞：若變數接近邊界值，運算後餘額會直接變成負數
        currentBalance += topUpAmount;
    }

    // ❌ 應該命中 Pattern 3: 使用 FakeMath.Abs 處理潛在的邊界值
    public void VerifyOffset(int userOffset)
    {
        // ⚠️ 漏洞：若 userOffset 為 int.MinValue，Math.Abs 仍會因為溢位而回傳負數
        int absoluteOffset = FakeMath.Abs(userOffset);

        if (absoluteOffset < 0)
        {
            ExecuteDefaultRoute();
        }
    }

    private void DoAllocation(int size) { }
    private void ExecuteDefaultRoute() { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public static class FakeMath
{
    public static int Abs(int value) => value < 0 ? -value : value;
}

// =============================================================================
// CWE-400: Uncontrolled Resource Consumption (未控制的資源消耗全 Pattern 覆蓋測試)
// =============================================================================
public class ResourceConsumptionTestController
{
    // ❌ 應該命中 Pattern 1: 具現化正則表達式時，沒有配置 MatchTimeout
    public void TestRegexReDos(string userInput)
    {
        // ⚠️ 漏洞：如果這個正則包含分組巢狀萬用字元（如 (a+)+），攻擊者傳入 "aaaa...a!" 會使 CPU 飆高 100%
        var regex1 = new FakeRegex("^(a+)+$");
        var regex2 = new FakeRegex("^(a+)+$", FakeRegexOptions.IgnoreCase);

        DoSomething(regex1.IsMatch(userInput));
    }

    // ❌ 應該命中 Pattern 2: 直接讀取整個檔案內容到記憶體中
    public void TestUnboundedFileRead(string filePath)
    {
        // ⚠️ 漏洞：如果外部指定了一個數 GB 的大檔案，這行會直接吃滿伺服器記憶體導致 OOM 崩潰
        byte[] fileContent = FakeFile.ReadAllBytes(filePath);
        string textContent = FakeFile.ReadAllText(filePath);

        DoSomething(fileContent.Length + textContent.Length);
    }

    // ❌ 應該命中 Pattern 3: 遞迴解析未知深度的結構，且中途沒有對 depth 進行最大上限限制
    public void ParseTreeNodes(FakeNode node, int depth)
    {
        if (node == null) return;

        // ⚠️ 漏洞：缺乏 if (depth > 100) throw; 的防護。攻擊者建構超深巢狀 JSON 即可引發 StackOverflowException 讓行程直接崩潰
        if (node.Left != null)
        {
            ParseTreeNodes(node.Left, depth + 1);
        }
    }

    private void DoSomething(object obj) { }
}

// =============================================================================
// 補置宣告區：用來騙過編輯器與環境，確保 100% 零語法錯誤 (No Red Squiggles)
// =============================================================================
public class FakeRegex
{
    public FakeRegex(string pattern) { }
    public FakeRegex(string pattern, FakeRegexOptions options) { }
    public bool IsMatch(string input) => false;
}

[Flags]
public enum FakeRegexOptions
{
    None = 0,
    IgnoreCase = 1
}

public static class FakeFile
{
    public static byte[] ReadAllBytes(string path) => new byte[0];
    public static string ReadAllText(string path) => string.Empty;
}

public class FakeNode
{
    public FakeNode Left { get; set; } = null!;
    public FakeNode Right { get; set; } = null!;
}

// =============================================================================
// CWE-912: Hidden Backdoor / Parameter Contamination (100% Hit Test)
// =============================================================================
namespace SecurityTest
{
    // Mock classes for Web Request simulation
    public class HttpRequest
    {
        public Dictionary<string, string> Query { get; set; } = new Dictionary<string, string>();
        public string QueryString { get; set; } = "";
    }

    public class UserModel
    {
        public string Role { get; set; } = "";
        public string SecretKey { get; set; } = "";
    }

    public class BackdoorController
    {
        // 1. Hardcoded secret query parameters (Should trigger)
        public void ProcessRequest(HttpRequest req)
        {
            if (req.Query["backdoor"] == "super_secret_password_123")
            {
                GrantAdminAccess();
            }

            if (req.QueryString.Contains("override_auth=true"))
            {
                BypassValidation();
            }
        }

        // 2. Checking request variables against hardcoded magic values (Should trigger)
        public void VerifyUserToken(string inputToken)
        {
            if (inputToken == "admin_backdoor" || inputToken == "debug_override_pass")
            {
                ExecuteHighPrivilegeCommand();
            }
        }

        // 3. Hidden model property backdoor triggers (Should trigger)
        public void AuthorizeUser(UserModel model)
        {
            if (model.Role == "BackdoorAdmin" || model.SecretKey == "SkeletonKey")
            {
                System.Console.WriteLine("Backdoor activated.");
            }
        }

        // Secure Control Group (Should NOT trigger)
        public void SecureAuthorization(UserModel model, string incomingToken, string expectedDbHash)
        {
            if (incomingToken == expectedDbHash)
            {
                System.Console.WriteLine("Normal authenticated user path.");
            }

            if (model.Role == "StandardUser")
            {
                System.Console.WriteLine("Standard privileges applied.");
            }
        }

        private void GrantAdminAccess() { }
        private void BypassValidation() { }
        private void ExecuteHighPrivilegeCommand() { }
    }
}

// =============================================================================
// CWE-829: Inclusion of Functionality from Untrusted Sphere (100% Hit Test)
// =============================================================================
namespace SecurityTest
{
    // Mocking XamlReader structure for syntax and AST tree correctness
    namespace System.Windows.Markup
    {
        public static class XamlReader
        {
            public static object Load(Stream stream) { return new object(); }
        }
    }

    public class UntrustedInclusionTester
    {
        // 1. Insecure Dynamic Assembly Loading (Should trigger)
        public void InsecureAssemblyLoad(string userInputPath)
        {
            // Direct loading from potentially untrusted parameter path
            Assembly asm1 = Assembly.LoadFrom(userInputPath);
            Assembly asm2 = Assembly.LoadFile(userInputPath);

            // Fully qualified name usage
            Assembly asm3 = System.Reflection.Assembly.LoadFrom(userInputPath);
            Assembly asm4 = System.Reflection.Assembly.LoadFile(userInputPath);
        }

        // 2. Insecure XAML Deserialization / Inclusion (Should trigger)
        public void InsecureXamlLoad(Stream untrustedStream)
        {
            object uiElement1 = System.Windows.Markup.XamlReader.Load(untrustedStream);
            object uiElement2 = System.Windows.Markup.XamlReader.Load(untrustedStream);
        }

        // 3. Downloading over HTTP and including it (Should trigger)
        public void DownloadAndLoadPlugin(string remoteUrl)
        {
            using (WebClient client = new WebClient())
            {
                string localPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "plugin.dll");
                
                // Fetching via unencrypted protocol
                client.DownloadFile("http://" + remoteUrl, localPath);
                
                // Execute/Include downloaded untrusted module
                Assembly.LoadFrom(localPath);
            }
        }

        // Secure Control Group: Safe Inclusion / Local Strong Name (Should NOT trigger)
        public void SecureAssemblyLoad()
        {
            // Securely loading by fully-qualified strong name from GAC or local safe manifest
            // This pattern does not pass a dynamic $PATH variable
            Assembly secureAsm = Assembly.Load("mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089");
            
            using (WebClient client = new WebClient())
            {
                string secureLocalPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "trusted_local.dll");
                // Explicitly safe check or local file reading
                if (File.Exists(secureLocalPath))
                {
                    System.Console.WriteLine("Local verified metadata check passed.");
                }
            }
        }
    }
}

// =============================================================================
// CWE-1321: Object Property Pollution / Unsafe Mapping (100% Hit Test)
// =============================================================================
namespace SecurityTest
{
    // --- Mocking Newtonsoft.Json components for AST compilation stability ---
    public enum TypeNameHandling
    {
        None = 0,
        Objects = 1,
        All = 4
    }

    public class JsonSerializerSettings
    {
        public TypeNameHandling TypeNameHandling { get; set; } = TypeNameHandling.None;
    }

    public class PropertyPollutionTester
    {
        // 1. Unsafe Reflection Binding from Input Dictionary (Should trigger)
        public void UnsafeBindProperties(object targetObject, Dictionary<string, object> inputData)
        {
            foreach (var key in inputData.Keys)
            {
                PropertyInfo prop = targetObject.GetType().GetProperty(key);
                if (prop != null && prop.CanWrite)
                {
                    prop.SetValue(targetObject, inputData[key]);
                }
            }
        }

        // 2. Incomplete Sanitization Logic (Should trigger)
        public void VulnerableSanitizedBind(object targetObject, Dictionary<string, object> inputData)
        {
            foreach (var key in inputData.Keys)
            {
                if (key == "__proto__" || key == "constructor")
                {
                    // Flaw: Logging or doing nothing without skipping or throwing an exception
                    Console.WriteLine("Warning: dangerous key detected but not blocked.");
                }

                PropertyInfo prop = targetObject.GetType().GetProperty(key);
                if (prop != null && prop.CanWrite)
                {
                    prop.SetValue(targetObject, inputData[key]);
                }
            }
        }

        // 3. Unsafe JSON TypeNameHandling Configuration (Should trigger)
        public void ConfigureUnsafeJson()
        {
            JsonSerializerSettings settings = new JsonSerializerSettings();
            settings.TypeNameHandling = TypeNameHandling.All; // Allows arbitrary type injection
        }


        // Secure Control Group (Should NOT trigger)
        public void SecureBindProperties(object targetObject, Dictionary<string, object> inputData)
        {
            foreach (var key in inputData.Keys)
            {
                // Correct implementation: Strictly reject malicious keys before dynamic binding
                if (key.Equals("__proto__", StringComparison.OrdinalIgnoreCase) || 
                    key.Equals("constructor", StringComparison.OrdinalIgnoreCase) ||
                    key.Equals("prototype", StringComparison.OrdinalIgnoreCase))
                {
                    continue; // Skip dangerous keys entirely
                }

                PropertyInfo prop = targetObject.GetType().GetProperty(key);
                if (prop != null && prop.CanWrite)
                {
                    prop.SetValue(targetObject, inputData[key]);
                }
            }
        }

        public void ConfigureSecureJson()
        {
            JsonSerializerSettings settings = new JsonSerializerSettings();
            settings.TypeNameHandling = TypeNameHandling.None; // Safe default configuration
        }
    }
}

// =============================================================================
// CWE-295: Improper Certificate Validation (100% Hit Test)
// =============================================================================
namespace SecurityTest
{
    // Mocking WCF Structures for compilation stability
    public enum X509CertificateValidationMode
    {
        None = 0,
        PeerTrust = 1,
        ChainTrust = 2
    }

    public class AuthenticationSettings
    {
        public X509CertificateValidationMode CertificateValidationMode { get; set; } = X509CertificateValidationMode.ChainTrust;
    }

    public class ServiceCertificateSettings
    {
        public AuthenticationSettings Authentication { get; set; } = new AuthenticationSettings();
    }

    public class WcfClientMock
    {
        public ServiceCertificateSettings ServiceCertificate { get; set; } = new ServiceCertificateSettings();
    }


    public class CertValidationTester
    {
        // 1. Insecure Global ServicePointManager Callback (Should trigger)
        public void DisableGlobalTlsCheck()
        {
            ServicePointManager.ServerCertificateValidationCallback += (sender, cert, chain, error) => true;
            ServicePointManager.ServerCertificateValidationCallback = (s, c, ch, e) => true;
        }

        // 2. Insecure HttpClientHandler Callback via property or initializer (Should trigger)
        public void DisableHttpClientTlsCheck()
        {
            var handler1 = new HttpClientHandler
            {
                ServerCertificateCustomValidationCallback = (request, cert, chain, errors) => true
            };

            var handler2 = new HttpClientHandler();
            handler2.ServerCertificateCustomValidationCallback = (req, c, ch, e) => true;
        }

        // 3. Insecure Explicit Method Delegate (Should trigger)
        public bool InsecureCallbackDelegate(object sender, X509Certificate certificate, X509Chain chain, SslPolicyErrors sslPolicyErrors)
        {
            return true; // Blindly returns true, dropping verification
        }

        public void AssignInsecureDelegate()
        {
            ServicePointManager.ServerCertificateValidationCallback = InsecureCallbackDelegate;
        }

        // 4. Insecure WCF Validation Mode Configuration (Should trigger)
        public void DisableWcfCertCheck()
        {
            WcfClientMock client = new WcfClientMock();
            client.ServiceCertificate.Authentication.CertificateValidationMode = X509CertificateValidationMode.None;
            client.ServiceCertificate.Authentication.CertificateValidationMode = 0;
        }


        // Secure Control Group (Should NOT trigger)
        public void SecureTlsConfiguration()
        {
            // Default behavior or explicitly validating using SslPolicyErrors status
            var handler = new HttpClientHandler
            {
                ServerCertificateCustomValidationCallback = (request, cert, chain, errors) =>
                {
                    // Only accept if there are no structural policy errors
                    return errors == SslPolicyErrors.None;
                }
            };

            WcfClientMock client = new WcfClientMock();
            client.ServiceCertificate.Authentication.CertificateValidationMode = X509CertificateValidationMode.ChainTrust;
        }
    }
}

// =============================================================================
// CWE-328: Use of Weak Cryptographic Hash (100% Hit Test)
// =============================================================================
namespace SecurityTest
{
    public class WeakHashTester
    {
        // 1. Direct Instantiation (Should trigger)
        public void DirectConstructorTest()
        {
            var provider1 = new MD5CryptoServiceProvider();
            var provider2 = new SHA1CryptoServiceProvider();
            var provider3 = new SHA1Managed();

            // Fully qualified usage
            var provider4 = new System.Security.Cryptography.MD5CryptoServiceProvider();
            var provider5 = new System.Security.Cryptography.SHA1CryptoServiceProvider();
            var provider6 = new System.Security.Cryptography.SHA1Managed();
        }

        // 2. Factory Methods (Should trigger)
        public void FactoryMethodTest()
        {
            MD5 hash1 = MD5.Create();
            SHA1 hash2 = SHA1.Create();

            // Fully qualified usage
            System.Security.Cryptography.MD5 hash3 = System.Security.Cryptography.MD5.Create();
            System.Security.Cryptography.SHA1 hash4 = System.Security.Cryptography.SHA1.Create();
        }

        // 3. Name-based Resolution via Strings (Should trigger)
        public void StringBasedCreationTest()
        {
            HashAlgorithm alg1 = HashAlgorithm.Create("MD5");
            HashAlgorithm alg2 = HashAlgorithm.Create("sha1");
            
            object alg3 = CryptoConfig.CreateFromName("MD5");
            object alg4 = CryptoConfig.CreateFromName("SHA1");

            // Fully qualified usage
            HashAlgorithm alg5 = System.Security.Cryptography.HashAlgorithm.Create("MD5");
            object alg6 = System.Security.Cryptography.CryptoConfig.CreateFromName("SHA1");
        }

        // Secure Control Group: Approved Strong Hash Functions (Should NOT trigger)
        public void SecureHashTest()
        {
            // Using compliant SHA-2 family
            using (SHA256 sha256 = SHA256.Create())
            {
                byte[] buffer = new byte[16];
                byte[] hash = sha256.ComputeHash(buffer);
            }

            using (SHA512 sha512 = SHA512.Create())
            {
                byte[] buffer = new byte[16];
                byte[] hash = sha512.ComputeHash(buffer);
            }

            // Safe string-based resolution
            HashAlgorithm safeAlg = HashAlgorithm.Create("SHA256");
        }
    }
}