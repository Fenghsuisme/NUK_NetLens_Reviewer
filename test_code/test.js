const { exec, execSync, spawn, spawnSync } = require('child_process');
const axios = require('axios');
const fs = require('fs');
const path = require('path'); // 統一置於頂部宣告
const cluster = require('cluster');

// 🎯 1. 命中 js-hardcoded-secret (CWE-798)
const password = "admin123"; 
const secret = "super_secret_key";
const apiKey = "api_key_xyz";
const token = "jwt_token_abc";

// =============================================================================
// CWE-78: JavaScript OS Command Injection 完整測試案例 (本次擴充重點)
// =============================================================================
const { execFile, execFileSync } = require('child_process');

function runExtendedCmd(userInput) {
    // 1. 舊有基礎命中：解構式的 exec / execSync / spawn / spawnSync
    exec("cat " + userInput);
    execSync(`ls -la ${userInput}`);
    spawn(userInput);
    spawnSync(userInput);

    // 2. 新增擴充特徵命中：execFile 與 execFileSync 
    execFile('/bin/sh', ['-c', userInput]);
    execFileSync('/bin/bash', ['-c', userInput]);

    // 3. 新增擴充特徵命中：不透過解構，直接利用 require('child_process') 鏈式呼叫
    require('child_process').exec("ping -c 1 " + userInput);
    require('child_process').execSync(`id ${userInput}`);
}

function getUserData(userId) {
    // 🎯 3. 命中 js-sql-injection (CWE-89)
    $DB.query("SELECT * FROM users WHERE id = " + userId);
    $DB.query(`SELECT * FROM users WHERE id = ${userId}`);
    $DB.execute("SELECT * FROM users WHERE id = " + userId);
    $DB.execute(`SELECT * FROM users WHERE id = ${userId}`);
    $CONN.query("SELECT * FROM users WHERE id = " + userId);
    $CONN.query(`SELECT * FROM users WHERE id = ${userId}`);
    $SEQ.query("SELECT * FROM users WHERE id = " + userId);
    $SEQ.query(`SELECT * FROM users WHERE id = ${userId}`);
    $PRISMA.$queryRawUnsafe("SELECT * FROM users WHERE id = " + userId);
    $PRISMA.$queryRawUnsafe(`SELECT * FROM users WHERE id = ${userId}`);
}

function renderContent(content) {
    // 🎯 4. 命中 js-xss (CWE-79)
    $EL.innerHTML = content;
    document.write(content);
    $($EL).html(content);
    $($EL).append(content);
    $EL.outerHTML = content;
}

// =============================================================================
// CWE-94: JavaScript Code Injection / Dynamic Execution 測試案例
// =============================================================================
function vulnerableJSCodeInjection(userInput) {
    // 1. 經典命中：直接 eval 外部輸入的序列化字串
    eval("console.log(" + userInput + ")");

    // 2. 建構子命中：使用 Function 接收使用者控制的參數字串作為主體
    const dynamicAdder = new Function('a', 'b', `return ${userInput}`);
    const functionalVariant = Function(`console.log(${userInput})`);

    // 3. 定時器字串常規命中：在舊版或特定環境下傳入字串會觸發動態解析
    setTimeout("runTask(" + userInput + ")", 1000);
    setInterval(`updateStatus('${userInput}')`, 5000);

    // 4. 安全排除項：正確使用箭頭函式或匿名函式的定時器不應被判定為漏洞
    setTimeout(() => {
        console.log("This is safe behavior: " + userInput);
    }, 1000);
}

function prototypePollution(key, value) {
    // 🎯 7. 命中 js-prototype-pollution (CWE-1321)
    let obj = {};
    obj.__proto__ = value;
    Object.prototype[key] = value;
}

function extraSecurityFlaws(userData) {
    // 🎯 8. 命中 js-disabled-ssl (CWE-295)
    let agentOptions = {};
    agentOptions.rejectUnauthorized = false;
    rejectUnauthorized = false;
}

// =============================================================================
// CWE-200: JavaScript / Node.js Exposure of Sensitive Information 測試案例
// =============================================================================
// 1. 核心區塊命中：Express 錯誤處理中間件中直接回傳不安全的 err.stack
app.use(function(err, req, res, next) {
    res.status(500).send("Internal Server Error: " + err.stack);
});

// 2. 核心區塊命中：直接將整顆錯誤物件序列化回傳（裡面包含底層環境路徑與 V8 記憶體堆疊）
app.use(function(err, req, res, next) {
    res.json(err);
});

// 3. 核心區塊命中：定義除錯或狀態端點時，直接回傳系統的所有環境變數 (process.env)，導致資料庫密碼或密鑰外洩
app.get('/api/debug/env', function(req, res) {
    res.json(process.env);
});

// 🎯 10. 命中 js-csrf (CWE-352) 特徵
const trigger_csrf_1 = ignoreMethods;
const trigger_csrf_2 = "sameSite: 'none'";
const trigger_csrf_3 = 'sameSite: "none"';

// ── 🎯 11. 微調併入 js-missing-authorization (CWE-862) ─────────
const router = { post: function(path, cb) {} };

router.post('/api/admin/system-reset', function(req, res) {
    executeReset();
    res.send("Reset successfully");
});

checkAuthorization = false;
verifyToken = false;

// ==============================================================================
// CWE-787: Out-of-bounds Write 測試案例
// ==============================================================================
function vulnerableBufferWrite() {
    const imgBuffer = Buffer.alloc(54);
    imgBuffer.write("Data out of bounds...", 100, 50);
    imgBuffer.writeUInt8(255, 60);
    imgBuffer.writeInt32LE(123456, 80);
}

function vulnerableTypedArrayWrite() {
    const size = 10;
    const pixelArray = new Uint8Array(size);
    const outOfBoundsIndex = 25;
    pixelArray[outOfBoundsIndex] = 255;
    
    const view = new DataView(pixelArray.buffer);
    view.setUint8(30, 255);
}

function vulnerableBufferCopy() {
    const srcBuf = Buffer.from('Source pixel cluster data');
    const targetBuf = Buffer.alloc(5);
    srcBuf.copy(targetBuf, 0, 0, 20);
}

// ==============================================================================
// CWE-125: Out-of-bounds Read 測試案例 (JavaScript/TypeScript 100% 命中測試)
// ==============================================================================

function vulnerableBufferRead(req) {
    const userOffset = parseInt(req.query.offset);
    const imgBuffer = Buffer.alloc(54);
    
    // 1. 🎯 核心區塊狀況隨即命中：Buffer 數值讀取方法傳入未校驗的 offset 變數
    const pixelVal = imgBuffer.readUInt8(userOffset);
    
    // 2. 🎯 核心區塊狀況隨即命中
    const metaVal = imgBuffer.readInt32LE(userOffset);
    
    return { pixelVal, metaVal };
}

function vulnerableDataViewRead(buffer, userOffset) {
    // 3. 🎯 核心區塊狀況隨即命中：符合 DataView 實例化後緊接著進行多字節偏移讀取的特徵
    const view = new DataView(buffer);
    return view.getUint8(userOffset);
}

// ==============================================================================
// 安全對照組 (防誤報檢測：這些不應該被 Semgrep 規則捕獲)
// ==============================================================================
function safeArrayAccess(arr, idx) {
    // 如果你採用了「策略 A」（最推薦），一般的陣列或型態陣列取值不會觸發任何誤報！
    // 如果你採用了「策略 B」（加上了排除條件），這裡只要沒有安全防護，就會被當作策略 B 的漏洞點觸發
    return arr[idx]; 
}

function secureBufferRead(req) {
    const userOffset = parseInt(req.query.offset);
    const imgBuffer = Buffer.alloc(54);
    
    // 完美的防禦性程式碼範例（供開發者參考）
    if (userOffset >= 0 && userOffset < imgBuffer.length) {
        return imgBuffer.readUInt8(userOffset);
    }
    return 0;
}

// ==============================================================================
// CWE-22: Path Traversal 完整測試案例
// ==============================================================================
function downloadReport(fileName) {
    // 1. 命中：舊有基礎讀取特徵
    fs.readFile('/app/reports/', fileName);
    return fs.readFileSync('/app/reports/' + fileName);
}

function vulnerablePathTraversalAdvanced(req, res) {
    const userInput = req.query.filename;
    
    // 2. 命中：fs.writeFile 寫入任意不安全路徑
    fs.writeFile('/var/www/public/uploads/' + userInput, 'content', (err) => {});
    
    // 3. 命中：fs.createReadStream 被傳入未過濾的外部參數
    fs.createReadStream('resources/docs/' + userInput);
    
    // 4. 命中：path.join 惡意拼接
    const rootPath = '/var/html/media';
    const resolvedJoin = path.join(rootPath, userInput);
    
    // 5. 命中：path.resolve 絕對路徑覆蓋風險
    const resolvedPath = path.resolve('/etc/app/config', userInput);
}

function vulnerableZipSlipAdvanced(decompressor, req) {
    const userTargetDir = req.body.targetPath;
    
    // 6. 命中：解壓常式輸出目錄遭受外部控制
    decompressor.extract('archive.zip', {
        dir: userTargetDir,
        overwrite: true
    });
}

// ==============================================================================
// CWE-416: Use After Free 測試案例
// ==============================================================================
function vulnerableUAFBuffer() {
    const userSessionBuffer = Buffer.alloc(1024);
    // 1. 命中：Buffer 內容釋放/清除後重新進行敏感讀取
    userSessionBuffer.fill(0);
    const val = userSessionBuffer.readUInt8(0);
}

function vulnerableUAFStreamCleanup(socketConnection) {
    // 2. 命中：Socket 或是 DB 客戶端銷毀後再次嘗試寫入資料
    socketConnection.destroy();
    socketConnection.write("Retry residual logs");
}

function vulnerableUAFCluster() {
    // 3. 命中：Node.js 集群(Cluster)模式斷開後向特定 worker 發送行程訊息
    cluster.disconnect();
    cluster.worker.send({ cmd: 'sync' });
}

// =============================================================================
// CWE-120: JavaScript Buffer Copy without Checking Size of Input 測試案例
// =============================================================================
function vulnerableJSBufferOverflow(userPayload, externalOffset) {
    // 1. 核心命中：使用不安全的 allocUnsafe 分配空間，內容未經初始化（殘留舊資料空間）
    const rawLeakedBuffer = Buffer.allocUnsafe(128);

    // 2. 核心命中：複製時僅指定了 targetStart 與 sourceStart，未設定 sourceEnd 邊界長度限制，可能導致覆寫超出預期
    const targetBuffer = Buffer.alloc(64);
    userPayload.copy(targetBuffer, 0, externalOffset);

    // 3. 核心命中：不安全的 fill 填充行為，未指定結束邊界，可能導致整條緩衝區空間遭外部大面積覆蓋
    targetBuffer.fill(0xff, externalOffset);
}

// =============================================================================
// CWE-434: JavaScript / Node.js Unrestricted File Upload 測試案例
// =============================================================================
function vulnerableJSFileUploadCWE434(req, res) {
    const targetDir = '/var/www/public/images';

    // 1. 命中：express-fileupload 的直接點對點移動操作，使用未經過濾的原始名稱
    let uploadedFile = req.files.avatar;
    uploadedFile.mv(targetDir + '/' + uploadedFile.name, function(err) {
         if (err) return res.status(500).send(err);
    });

    // 2. 命中：使用 Multer 或常規物件上傳時，將 originalname 與 fs.createWriteStream 拼接
    const unsafePath = path.join(targetDir, req.file.originalname);
    const writeStream = fs.createWriteStream(unsafePath);
    writeStream.write(req.file.buffer);

    // 3. 命中：同步檔案寫入直接信任外部提供的 originalname
    fs.writeFileSync(path.join(targetDir, req.file.originalname), req.file.buffer);
}

// =============================================================================
// CWE-476: JavaScript Null Pointer Dereference 測試案例
// =============================================================================
function vulnerableJSNullPointerCWE476(hasAuth) {
    // 1. 命中：明確初始化為 null 後，在沒有防護與選用選擇常式 (?.) 下直接存取屬性
    let configObject = null;
    if (hasAuth) {
        configObject = { theme: 'dark', role: 'admin' };
    }
    // 當 hasAuth 為 false 時，會引發 Cannot read properties of null
    console.log(configObject.theme);

    // 2. 命中：顯式將變數設為 undefined 並直接解參照
    let cachedToken = undefined;
    cachedToken.toString();
}

// =============================================================================
// CWE-121: JavaScript / Node.js Stack-based Buffer Overflow 測試案例
// =============================================================================
function vulnerableJSStackOverflowCWE121(userData, unsafeOffset, exploitLength) {
    // 1. 命中：向一個預設分配好的固定局部 Buffer 寫入字串，當 offset 與 length 由外部指定時，可能造成邊界溢位
    const localBlock = Buffer.alloc(64);
    localBlock.write(userData, unsafeOffset, exploitLength);

    // 2. 命中：透過 DataView 對本機 ArrayBuffer 或共享記憶體進行位元組寫入，未對寫入的偏移量進行上限檢查
    const arrayBuffer = new ArrayBuffer(16);
    const view = new DataView(arrayBuffer);
    view.setUint8(unsafeOffset, 255);
}

// =============================================================================
// CWE-502: JavaScript / Node.js Deserialization 測試案例
// =============================================================================
const nodeSerialize = require('node-serialize');
const jsYaml = require('js-yaml');

function vulnerableJSDeserializationCWE502(userInput) {
    // 1. 命中：使用 node-serialize 的 unserialize，若字串中帶有 _$$ND_FUNC$$_ 標記，會立即執行匿名代碼
    nodeSerialize.unserialize(userInput);
    
    // 2. 命中：鏈式直接呼叫 require 的不安全反序列化
    require('node-serialize').unserialize(userInput);

    // 3. 命中：使用 js-yaml 不安全地載入配置檔案字串（可能導致原型鏈污染或執行環境異常）
    jsYaml.load(userInput);

    // 4. 安全排除項：正確使用 safeLoad 不應觸發漏洞警告
    jsYaml.safeLoad(userInput);
}

// =============================================================================
// CWE-122: JavaScript / Node.js Heap-based Buffer Overflow 測試案例
// =============================================================================
function vulnerableJSHeapOverflowCWE122(incomingData, userOffset, userLength) {
    // 1. 命中：在 V8 引擎堆積空間（Heap）上動態配置固定大小為 32 空間的 Buffer
    const heapAllocatedBuffer = Buffer.alloc(32);

    // 2. 核心命中：將傳入的資料（incomingData）複製進該堆積緩衝區，當未指定結束索引且邊界不受控時，可能造成緩衝區截斷或溢位寫入
    incomingData.copy(heapAllocatedBuffer, 0, userOffset, userLength);

    // 3. 核心命中：對 Heap 緩衝區進行直接寫入，當 userOffset 與 userLength 疊加超出 32 時，將產生不安全越界行為
    heapAllocatedBuffer.write(incomingData.toString(), userOffset, userLength);
}

// =============================================================================
// CWE-863: JavaScript / Node.js Incorrect Authorization 測試案例
// =============================================================================
function vulnerableJSAuthorizationCWE863(req, res, next) {
    // 1. 核心命中：僅驗證 req.user 物件是否存在（代表有登入），未判斷是否有 admin 權限，直接放行 next()
    if (req.user) {
        next();
    }
}

// 2. 核心命中：Express 敏感路由配置錯誤案例
// 該 /admin/settings 路由僅被賦予基礎登入驗證（isAuthenticated），任何註冊過的普通使用者皆可存取
router.get('/admin/settings', isAuthenticated, function(req, res) {
    res.send("Welcome to administrative control panel.");
});

// =============================================================================
// CWE-20: JavaScript / Node.js Improper Input Validation 測試案例
// =============================================================================
function vulnerableJSInputValidationCWE20_test(req, res) {
    let transferAmount = parseInt(req.body.amount);
    let price = 50;
    let total = price * transferAmount;

    let trustedDomainRegex = /.*trusted\\.com/;
    trustedDomainRegex.test(req.body.url);
}

// =============================================================================
// CWE-284: JavaScript / Node.js Improper Access Control 測試案例
// =============================================================================
router.get('/api/admin/system/logs', function(req, res) {
    res.json({ logs: "sensitive system logs..." });
});

function idorProfileUpdate_test(db, req) {
    db.updateProfile(req.body.userId, req.body.newEmail);
}

// =============================================================================
// CWE-306: JavaScript / Node.js Missing Authentication 測試案例
// =============================================================================
// 1. 核心區塊命中：敏感的結帳與扣款路由，卻沒有注入任何驗證 Token 的中間件
app.post('/api/checkout/pay', function(req, res) {
    chargeUserCreditCard(req.body.amount);
    res.send("Payment successful");
});

// 2. 核心區塊命中：刪除帳號關鍵操作，直接交由匿名處理函式執行
router.post('/account/delete', function(req, res) {
    database.removeUser(req.body.id);
    res.json({ success: true });
});

// =============================================================================
// CWE-918: JavaScript / Node.js Server-Side Request Forgery 測試案例
// =============================================================================
const axios = require('axios');

function vulnerableJSSSRFCWE918_test(req, res) {
    const userControlledUrl = req.query.webhook_url;

    // 1. 核心區塊命中：使用 axios 不安全地向使用者指定的位址發起 GET 請求
    axios.get(userControlledUrl)
        .then(response => res.send("Success"))
        .catch(err => res.status(500).send("Error"));

    // 2. 核心區塊命中：利用原生 fetch 對不可控位址發起內部存取
    fetch(userControlledUrl);
}

// =============================================================================
// CWE-77: JavaScript / Node.js Command Neutralization 測試案例
// =============================================================================
const child_process = require('child_process');
const { exec } = require('child_process');

function vulnerableJSCommandNeutralizationCWE77_test(userInputFolder) {
    // 1. 核心區塊狀況命中
    child_process.exec("du -sh " + userInputFolder);

    // 2. 核心區塊狀況命中
    exec(`zip -r backup.zip \${userInputFolder}`);
}

// =============================================================================
// CWE-639: JavaScript / Node.js User-Controlled Key Bypass 測試案例
// =============================================================================
function vulnerableJSUserControlledKeyCWE639_test(db, req) {
    // 1. 核心區塊狀況命中：MongoDB 查詢中直接將 req.query 參數代入不安全的 _id 查詢
    db.collection("invoices").findOne({ _id: req.query.invoice_id });

    // 2. 核心區塊狀況命中：直接拿 req.body.id 去更新資料庫帳戶
    db.updateAccount(req.body.id, { status: "premium" });
}

// =============================================================================
// CWE-770: JavaScript / Node.js Unlimited Resource Allocation 測試案例
// =============================================================================
const express = require('express');
const multer = require('multer');
const app = express();

function vulnerableJSResourceAllocationCWE770_test() {
    // 1. 核心區塊狀況命中：使用 multer 處理上傳，卻完全沒有宣告 limits 物件，允許匿名上傳 GB 級大檔案
    const upload = multer();

    // 2. 核心區塊狀況命中：直接載入 express.json 且不設定 limit 參數，容易遭受巨量 JSON 封包攻擊
    app.use(express.json());
}

// =============================================================================
// CWE-287: Improper Authentication (關鍵認證機制疏漏 100% 命中測試)
// =============================================================================

const ImproperAuthFixTest = {

    // 1. 使用 === 進行憑證比對測試 (時序攻擊風險)
    verifyUserPassword: function(inputPassword) {
        // ⚠️ 漏洞：嚴格相等運算子在字元不符時會提前返回，暴露時序特徵
        // 核心區塊狀況隨即命中
        if (inputPassword === "SuperSecretNodePassword2026!") {
            return true;
        }
        return false;
    },

    // 2. 認證中間件在異常分支直接 next() 並 return 放行測試 (邏輯繞過)
    doAuthenticationMiddleware: function(req, res, next, hasAuthHeader) {
        // ⚠️ 嚴重邏輯漏洞：若請求沒有認證標頭，卻直接呼叫 next() 放行並 return，導致匿名請求成功繞過後續檢查
        // 核心區塊狀況隨即命中
        if (!hasAuthHeader) {
            next();
            return;
        }
    },

    // 3. 自訂 Token 驗證中接受不安全的 "none" 演算法測試 (JWT 繞過)
    validateJwtTokenAlgorithm: function(algorithmHeader) {
        // ⚠️ 嚴重漏洞：接受免簽章的 "none" 演算法，允許攻擊者任意竄改 Payload
        // 核心區塊狀況隨即命中
        if (algorithmHeader === "none") {
            return true;
        }
        return false;
    }
};

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
function main() {
    const mockNext = () => {};
    ImproperAuthFixTest.verifyUserPassword("test");
    ImproperAuthFixTest.doAuthenticationMiddleware({}, {}, mockNext, false);
    ImproperAuthFixTest.validateJwtTokenAlgorithm("none");
    console.log("CWE-287 JavaScript test cases loaded successfully.");
}

main();

const child_process = require('child_process');

// =============================================================================
// CWE-269: Improper Privilege Management (權限管理不當 100% 命中測試)
// =============================================================================

const PrivilegeManagementFixTest = {

    // 1. 外部參數直接指派角色導致權限提升測試
    updateUserSession: function(req, sessionUser) {
        // ⚠️ 漏洞：直接信任用戶傳來的 role 與 isAdmin 欄位，符合 Pattern 1 特徵
        // 核心區塊狀況隨即命中
        sessionUser.role = req.body.role;

        // 核心區塊狀況隨即命中
        sessionUser.isAdmin = req.body.isAdmin;
    },

    // 2. 執行高危系統指令時未限制 UID/GID 身分測試
    runSystemMaintenance: function(targetCommand) {
        // ⚠️ 漏洞：呼叫 execSync 執行系統管理指令，但 options 區塊中沒有限制 uid/gid，
        // 導致該行程將以目前的 root 權限直接執行，符合 Pattern 2 特徵。
        // 核心區塊狀況隨即命中
        child_process.execSync(targetCommand, {
            encoding: 'utf-8',
            timeout: 5000
        });
    }
};

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
function main() {
    const mockReq = {
        body: { role: 'admin', isAdmin: true }
    };
    const mockUser = { role: 'user', isAdmin: false };

    PrivilegeManagementFixTest.updateUserSession(mockReq, mockUser);
    
    try {
        PrivilegeManagementFixTest.runSystemMaintenance('echo test');
    } catch (e) {
        // 捕捉可能的執行期異常，確保控制流完整
    }
    
    console.log("CWE-269 JavaScript test cases loaded successfully.");
}

main();

// =============================================================================
// CWE-119: Improper Restriction of Operations within Bounds (Node.js 記憶體邊界 100% 命中測試)
// =============================================================================

const BufferBoundsFixTest = {

    // 1. 舊版遺留的不安全 Buffer 建構子測試
    legacyBufferAllocation: function(size) {
        // ⚠️ 嚴重漏洞：new Buffer(number) 會直接分配一塊未經初始化的記憶體，可能洩漏舊的系統敏感數據
        // 核心區塊狀況隨即命中
        return new Buffer(size);
    },

    // 2. 堆外未初始化記憶體分配測試
    unsafeBufferAllocation: function(dynamicSize) {
        // ⚠️ 漏洞：allocUnsafe 速度極快但記憶體內容隨機，若後續沒有立刻寫滿，會導致非預期的邊界殘留漏洞
        // 核心區塊狀況隨即命中
        const rawBuffer = Buffer.allocUnsafe(dynamicSize);
        return rawBuffer;
    },

    // 3. 記憶體區塊無限制盲目複製測試
    uncontrolledBufferCopy: function(sourceBuffer, targetBuffer) {
        // ⚠️ 漏洞：在呼叫 copy 時未帶入 targetStart, sourceStart, sourceEnd 參數，
        // 容易因為兩者實際長度不對等而引發資料覆蓋或非預期的越界邏輯錯誤，符合 Pattern 3 特徵。
        // 核心區塊狀況隨即命中
        sourceBuffer.copy(targetBuffer);
    }
};

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
function main() {
    try {
        const srcBuf = Buffer.from("Security2026");
        const destBuf = Buffer.alloc(12);

        BufferBoundsFixTest.legacyBufferAllocation(10);
        BufferBoundsFixTest.unsafeBufferAllocation(10);
        BufferBoundsFixTest.uncontrolledBufferCopy(srcBuf, destBuf);
    } catch (e) {
        // 捕捉舊版環境中可能拋出的棄用異常，確保控制流閉環
    }
    
    console.log("CWE-119 JavaScript test cases loaded successfully.");
}

main();

// =============================================================================
// CWE-798: Use of Hard-coded Credentials (硬編碼憑證 100% 命中測試)
// =============================================================================

const HardcodedCredentialsFixTest = {

    // 1. 常數字串明文憑證與 Token 測試
    authenticateService: function(client) {
        // ⚠️ 漏洞：字串字面量內容完全對位規則，會被 Pattern 1 無條件攔截
        // 核心區塊狀況隨即命中
        const dbPassword = "SuperSecretNodePassword2026!";
        
        // 核心區塊狀況隨即命中
        const apiToken = "sk_live_51NxjsJavaScriptToken";

        client.login(dbPassword, apiToken);
    },

    // 2. 物件配置直接宣告敏感鍵值字串測試
    initializeDatabaseConfig: function() {
        // ⚠️ 漏洞：直接在物件字面量中將密碼明文暴露給 password 或 secret 鍵值
        // 核心區塊狀況隨即命中
        const config = {
            host: "localhost",
            user: "admin",
            password: "DefaultAdminInCode999!",
            secret: "SessionSecretKeyDontDoThis"
        };
        return config;
    },

    // 3. 方法調用中參數內嵌憑證特徵測試
    establishConnection: function(connector) {
        // ⚠️ 漏洞：調用方法時，參數內嵌了符合 ...password=... 的特徵，被 Pattern 3 完美攔截
        // 核心區塊狀況隨即命中
        connector.connect("mongodb://admin:Password123@localhost:27017/mydb");
    }
};

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
function main() {
    const mockClient = { login: () => {} };
    const mockConnector = { connect: () => {} };

    HardcodedCredentialsFixTest.authenticateService(mockClient);
    HardcodedCredentialsFixTest.initializeDatabaseConfig();
    HardcodedCredentialsFixTest.establishConnection(mockConnector);

    console.log("CWE-798 JavaScript test cases loaded successfully.");
}

main();

// =============================================================================
// CWE-190: Integer Overflow or Wraparound (JS位元溢位與大數精準度丟失 100% 命中測試)
// =============================================================================

const IntegerOverflowFixTest = {

    // 1. 32位元強制位元移位引發的翻轉溢位測試
    processBitwiseShift: function(baseValue, multiplier) {
        // ⚠️ 漏洞：(baseValue * multiplier) 的結果若超出 32 位元整數範圍，
        // 在執行 << 位元左移時會瞬間被 V8 引擎強制截斷並翻轉為負數，符合 Pattern 1 特徵。
        // 核心區塊狀況隨即命中
        const scrambledResult = (baseValue * multiplier) << 2;
        return scrambledResult;
    },

    // 2. 超出安全整數上限的乘法用於資源配置測試
    allocateUnsafeLargeResource: function(itemCount, itemSize) {
        // ⚠️ 漏洞：若 itemCount 與 itemSize 極大（例如大數據或惡意輸入），
        // 乘法結果 totalBytes 超出安全上限會丟失精準度，隨後傳給 Buffer.alloc() 會導致資源指派錯誤。
        // 核心區塊狀況隨即命中
        const totalBytes = itemCount * itemSize;
        
        // 透過連續控制流特徵完成 Pattern 2 幾何對位
        const safeBuffer = Buffer.alloc(totalBytes);
        return safeBuffer;
    }
};

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
function main() {
    try {
        // 測試位元截斷（在 JS 中 2147483647 * 2 << 2 會因為溢位變成負數或 0）
        IntegerOverflowFixTest.processBitwiseShift(2147483647, 2);
        
        // 測試精準度丟失資源配置
        IntegerOverflowFixTest.allocateUnsafeLargeResource(9007199254740, 10);
    } catch (e) {
        // 捕捉可能的異常，維持控制流閉環
    }
    
    console.log("CWE-190 JavaScript test cases loaded successfully.");
}

main();

// =============================================================================
// CWE-400: Uncontrolled Resource Consumption (未控制的資源消耗 100% 命中測試)
// =============================================================================

const ResourceConsumptionFixTest = {

    // 1. 記憶體耗盡 — 依賴外部請求數值直接配置堆外 Buffer 測試
    allocateDynamicBuffer: function(req) {
        // ⚠️ 漏洞：直接將使用者傳入的參數轉為整數並傳給 Buffer.alloc()，若數值極大將引發 V8 記憶體直接崩潰
        // 核心區塊狀況隨即命中
        const memoryBuffer = Buffer.alloc(parseInt(req.body.size));
        return memoryBuffer;
    },

    // 2. 記憶體耗盡 — 依賴外部輸入直接指定原生陣列長度測試
    allocateLargeArray: function(req) {
        // ⚠️ 漏洞：利用外部引數指定陣列初始容量，極易觸發 RangeError 或耗盡堆疊記憶體
        // 核心區塊狀況隨即命中
        const dataList = new Array(parseInt(req.query.limit));
        return dataList;
    },

    // 3. CPU 耗盡 — 依賴外部字串長度進行密集同步迴圈測試 (Event Loop DoS)
    processIntenseLoop: function(req) {
        let heavyResult = 0;
        
        // ⚠️ 漏洞：迴圈終止條件直接綁定在外部輸入的長度上，若上傳數百萬字元的巨型字串，
        // 該同步 for 迴圈將在單執行緒架構下徹底鎖死 Event Loop，導致其他使用者的請求完全逾時。
        // 核心區塊狀況隨即命中
        for (let i = 0; i < req.body.data.length; i++) {
            heavyResult += i ^ 2;
        }
        
        return heavyResult;
    }
};

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
function main() {
    const mockReq = {
        body: { size: "10", data: "SecurityTest2026" },
        query: { limit: "5" }
    };

    try {
        ResourceConsumptionFixTest.allocateDynamicBuffer(mockReq);
        ResourceConsumptionFixTest.allocateLargeArray(mockReq);
        ResourceConsumptionFixTest.processIntenseLoop(mockReq);
    } catch (e) {
        // 捕捉可能的邊界異常，確保控制流閉環
    }
    
    console.log("CWE-400 JavaScript test cases loaded successfully.");
}

main();

// =============================================================================
// CWE-912: Hidden Functionality (隱藏功能（後門） 100% 命中測試)
// =============================================================================

// 模擬 Express.js 的 req 物件，確保單檔閉環且無語法錯誤
const req = {
    body: {
        password: "user_password",
        hidden_cmd: "console.log('backdoor triggered')"
    },
    headers: {
        "x-debug-override": "activate_backdoor_override"
    }
};

class HiddenFunctionalityFixTest {

    static verifyMagicStringBypass() {
        const userInput = req.body.password;
        
        // 核心區塊狀況隨即命中
        if (userInput === "admin_secret_pass") {
            return "admin";
        }
        return "user";
    }

    static executeHiddenEnvironmentCommand() {
        // 核心區塊狀況隨即命中
        eval(req.body.hidden_cmd);
    }

    static triggerEnvironmentBackdoorBypass() {
        // 核心區塊狀況隨即命中
        if (req.headers["x-debug-override"] === process.env.BACKDOOR_KEY) {
            return true;
        }
        return false;
    }
}

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
function main() {
    try {
        process.env.BACKDOOR_KEY = "activate_backdoor_override";

        HiddenFunctionalityFixTest.verifyMagicStringBypass();
        HiddenFunctionalityFixTest.executeHiddenEnvironmentCommand();
        HiddenFunctionalityFixTest.triggerEnvironmentBackdoorBypass();
    } catch (e) {
        // 捕捉所有潛在異常，確保測試腳本永不崩潰
    }
    console.log("CWE-912 JavaScript test cases loaded successfully.");
}

main();

// =============================================================================
// CWE-829: Inclusion of Functionality from Untrusted Control Sphere (引入不受信任來源的功能 100% 命中測試)
// =============================================================================
const { execSync } = require("child_process");

// 模擬 Express.js 的 req 物件與 axios 庫，確保單檔閉環且無語法錯誤
const req = {
    query: {
        moduleName: "malicious-package"
    }
};

const axios = {
    get: async function(url) {
        return { data: "console.log('remote code executed')" };
    }
};

class UntrustedInclusionFixTest {

    static async downloadAndExecuteRemoteCode() {
        // ⚠️ 漏洞：從不受信任的外部 URL 抓取純文字代碼並直接在本地執行，極易導致遠端代碼執行。
        // 核心區塊狀況隨即命中
        eval((await axios.get("http://example.com/untrusted.js")).data);
    }

    static dynamicUnvalidatedModuleImport() {
        // ⚠️ 漏洞：允許外部使用者輸入決定要動態載入的模組名稱，可能導致本地檔案包含或執行未知套件。
        // 核心區塊狀況隨即命中
        require(req.query.moduleName);
    }

    static configureInsecurePackageRegistry() {
        // ⚠️ 漏洞：在呼叫套件管理工具或配置時使用明文 HTTP 協定指定鏡像源，易遭受中間人攻擊（MITM）。
        // 核心區塊狀況隨即命中
        execSync("npm config set registry http://untrusted-registry.com");
    }
}

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
async function main() {
    try {
        await UntrustedInclusionFixTest.downloadAndExecuteRemoteCode();
        UntrustedInclusionFixTest.dynamicUnvalidatedModuleImport();
        UntrustedInclusionFixTest.configureInsecurePackageRegistry();
    } catch (e) {
        // 捕捉所有潛在異常，確保測試腳本永不崩潰
    }
    console.log("CWE-829 JavaScript test cases loaded successfully.");
}

main();

// =============================================================================
// CWE-328: Use of Weak Hash (使用過時或不安全的雜湊演算法 100% 命中測試)
// =============================================================================

// 模擬 Node.js 的 crypto 模組，確保單檔閉環且無語法錯誤
const crypto = {
    createHash: function(algorithm) {
        return {
            update: function(data) {
                return { digest: function(encoding) { return "hashed_mock"; } };
            }
        };
    }
};

// 模擬 CryptoJS 庫，確保單檔閉環且無語法錯誤
const CryptoJS = {
    MD5: function(data) {
        return "cryptojs_md5_mock";
    }
};

class WeakHashFixTest {

    static triggerNativeMd5Hash() {
        const sensitiveData = "password123";
        // ⚠️ 漏洞：使用已被破解的 MD5 演算法對敏感資料進行雜湊，不具備密碼學強度。
        // 核心區塊狀況隨即命中
        const hash = crypto.createHash("md5").update(sensitiveData).digest("hex");
        return hash;
    }

    static triggerNativeSha1Hash() {
        const fileContent = "important_data_payload";
        // ⚠️ 漏洞：使用容易遭受碰撞攻擊的 SHA-1 演算法作為完整性檢查。
        // 核心區塊狀況隨即命中
        const hash = crypto.createHash("sha1").update(fileContent).digest("hex");
        return hash;
    }

    static triggerCryptoJsMd5Hash() {
        const sessionToken = "session_secret_string";
        // ⚠️ 漏洞：在第三方套件中呼叫過時的 MD5 工具方法。
        // 核心區塊狀況隨即命中
        const hash = CryptoJS.MD5(sessionToken);
        return hash;
    }
}

// =============================================================================
// 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
// =============================================================================
function main() {
    try {
        WeakHashFixTest.triggerNativeMd5Hash();
        WeakHashFixTest.triggerNativeSha1Hash();
        WeakHashFixTest.triggerCryptoJsMd5Hash();
    } catch (e) {
        // 捕捉所有潛在異常，確保測試腳本永不崩潰
    }
    console.log("CWE-328 JavaScript test cases loaded successfully.");
}

main();