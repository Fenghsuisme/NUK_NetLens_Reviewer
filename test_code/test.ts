// =============================================================================
// TypeScript CWE-79 (XSS) Pattern-Either 測試檔案
// =============================================================================

interface MockResponse {
    send(body: string): void;
    write(chunk: string): void;
}

class TypeScriptXssTestSuite {
    // 測試 Pattern 1 & 2: 原生 DOM 操作
    public verifyNativeDom(element: HTMLElement, userInput: string): void {
        // P1: innerHTML & outerHTML 指派
        element.innerHTML = userInput; 
        element.outerHTML = userInput; 

        // P2: document.write 家族
        document.write(userInput); 
        document.writeln(userInput); 
    }

    // 測試 Pattern 3 & 4: 動態執行與重新導向
    public verifyExecutionAndRedirects(userInput: string): void {
        // P3: eval 呼叫
        eval(userInput); 

        // P4: location 重新導向
        location.href = userInput; 
        window.location = userInput as any; 
    }

    // 測試 Pattern 5: React TSX 特性
    public verifyReactTsx(userInput: string): any {
        // P5: dangerouslySetInnerHTML 屬性結構
        const myComponentProps = {
            dangerouslySetInnerHTML: { __html: userInput } 
        };
        return myComponentProps;
    }

    // 測試 Pattern 6: 後端 Express 串接響應
    public verifyExpressResponses(res: MockResponse, userInput: string): void {
        const prefix = "<h1>Result: </h1>";
        
        // P6: send 與 write 搭配字串拼接
        res.send(prefix + userInput); 
        res.write(prefix + userInput); 
    }
}

// =============================================================================
// TypeScript CWE-89 (SQLi) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬常見資料庫與 ORM 介面，確保編譯無語法錯誤 ---
interface PgClient {
    query(sql: string, params?: any[]): Promise<any>;
}

interface MysqlConnection {
    query(sql: string): Promise<any>;
    execute(sql: string): Promise<any>;
}

interface TypeOrmRepository {
    query(sql: string): Promise<any>;
}

interface TypeOrmQueryBuilder {
    where(sql: string): this;
}

interface PrismaClient {
    $queryRawUnsafe(sql: string): Promise<any>;
}

interface SequelizeClient {
    query(sql: string, options: { type: string }): Promise<any>;
}

// --- 測試套件主體 ---
class TypeScriptSqliTestSuite {

    // P1: 測試 pg (PostgreSQL) 模組
    public verifyPg(client: PgClient, userInput: string): void {
        const prefix = "SELECT * FROM users WHERE id = ";
        
        client.query(prefix + userInput); // 命中
        client.query(`SELECT * FROM users WHERE name = '${userInput}'`); // 命中
    }

    // P2: 測試 mysql2 模組
    public verifyMysql(conn: MysqlConnection, userInput: string): void {
        const prefix = "UPDATE accounts SET status = 'active' WHERE id = ";
        
        conn.query(prefix + userInput); // 命中
        conn.query(`SELECT * FROM accounts WHERE email = '${userInput}'`); // 命中
        
        conn.execute(prefix + userInput); // 命中
        conn.execute(`DELETE FROM accounts WHERE token = '${userInput}'`); // 命中
    }

    // P3: 測試 TypeORM 框架
    public verifyTypeOrm(repo: TypeOrmRepository, qb: TypeOrmQueryBuilder, userInput: string): void {
        const prefix = "SELECT * FROM products WHERE category = ";
        
        repo.query(prefix + userInput); // 命中
        repo.query(`SELECT * FROM products WHERE code = '${userInput}'`); // 命中

        qb.where(prefix + userInput); // 命中
        qb.where(`product_id = ${userInput}`); // 命中
    }

    // P4: 測試 Prisma 框架
    public verifyPrisma(prisma: PrismaClient, userInput: string): void {
        const prefix = "SELECT * FROM logs WHERE level = ";
        
        prisma.$queryRawUnsafe(prefix + userInput); // 命中
        prisma.$queryRawUnsafe(`SELECT * FROM logs WHERE message LIKE '%${userInput}%'`); // 命中
    }

    // P5: 測試 Sequelize 框架 (包含多行結構的物件指派)
    public verifySequelize(seq: SequelizeClient, userInput: string): void {
        const prefix = "SELECT * FROM admin WHERE role = ";
        
        seq.query(prefix + userInput, {
            type: "SELECT"
        }); // 命中

        seq.query(`SELECT * FROM admin WHERE secret = '${userInput}'`, {
            type: "SELECT"
        }); // 命中
    }
}

// =============================================================================
// TypeScript CWE-352 (CSRF) Pattern-Either 測試檔案
// =============================================================================

interface CookieOptions {
    sameSite?: boolean | "lax" | "strict" | "none";
    secure?: boolean;
}

interface ExpressResponse {
    cookie(name: string, value: string, options?: CookieOptions): this;
}

interface SessionOptions {
    secret: string;
    cookie?: CookieOptions;
}

declare function express(): any;
declare function cookieParser(secret?: string): any;
declare function session(options: SessionOptions): any;
declare function csrf(options: { ignoreMethods: string[] }): any;

interface SecurityProtection {
    disableCsrf(): void;
}

class TypeScriptCsrfTestSuite {

    // P1: 測試 Express 基礎配置
    public verifyExpressSetup(): void {
        const app = express();
        app.use(cookieParser("my-secret")); // 命中
    }

    // P2: 測試不安全的不限制同源 Cookie 屬性
    public verifyInsecureCookie(res: ExpressResponse): void {
        res.cookie("session_id", "xyz123", { sameSite: "none" }); // 命中
        res.cookie("auth_token", "abc456", { sameSite: "none", secure: false }); // 命中
    }

    // P3: 測試不安全的 Session Cookie 配置
    public verifySessionConfig(): void {
        session({ secret: "keyboard cat", cookie: { sameSite: false } }); // 命中
        session({ secret: "super secret", cookie: { sameSite: "none" } }); // 命中
    }

    // P4: 測試明確停用或削弱 CSRF 保護行為
    public verifyDisabledProtection(protect: SecurityProtection): void {
        protect.disableCsrf(); // 命中
        csrf({ ignoreMethods: ["GET", "POST", "PUT", "DELETE"] }); // 命中
    }
}

// =============================================================================
// TypeScript CWE-862 (Missing Authorization) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬 NestJS / GraphQL 常見裝飾器與 Express 結構，確保編譯無語法錯誤 ---
declare function Controller(path?: string): ClassDecorator;
declare function Resolver(type?: any): ClassDecorator;
declare function Delete(path?: string): MethodDecorator;
declare function Put(path?: string): MethodDecorator;
declare function Mutation(type?: any): MethodDecorator;

interface MockDb {
    deleteRecord(id: string): void;
}

interface MockApp {
    delete(path: string, callback: (req: any, res: any) => void): void;
}

declare const app: MockApp;
declare const db: MockDb;

// --- 測試套件主體 ---

// P1: 測試 NestJS 控制器方法中缺失授權守衛
@Controller('users')
class UsersController {
    
    // 這個方法缺乏 @UseGuards(...) 或 @Roles(...) 權限驗證
    @Delete(':id')
    public removeUser(id: string): void {
        // 執行敏感的刪除用戶操作
    } // 命中

    // 這個方法同樣缺乏權限控制
    @Put(':id')
    public updateUser(id: string, data: any): void {
        // 執行敏感的修改用戶操作
    } // 命中
}

// P2: 測試 Express 路由直接調用敏感操作，中間卻無授權攔截中間件
app.delete('/api/v1/system/reset', (req, res) => {
    // 這裡直接調用了破壞性的刪除動作，完全沒有經過任何角色檢查
    db.deleteRecord("all_logs"); 
    res.send("Reset complete");
}); // 命中

// P3: 測試 GraphQL Mutation 缺乏權限機制
@Resolver('Product')
class ProductResolver {

    // Mutation 屬於寫入型操作，沒放任何授權裝飾器是極大漏洞
    @Mutation()
    public deleteProduct(productId: string): boolean {
        return true;
    } // 命中
}

// P4: 測試自訂敏感業務邏輯函數中缺失授權常規
function executeAdminAction(payload: any): void {
    // 敏感動作函數內部直接執行敏感邏輯
    // 本應在此處呼叫 checkPermission(payload.user)
    const logMessage = "Admin privilege executed";
    console.log(logMessage);
} // 命中

// =============================================================================
// TypeScript CWE-787 (Out-of-bounds Write) Pattern-Either 測試檔案
// =============================================================================

class TypeScriptOutOfBoundsWriteTestSuite {

    // P1: 測試 Buffer 寫入方法中的不安全偏移量
    public verifyBufferWrite(buf: Buffer, userInput: number, dataStr: string): void {
        // 外部傳入的 userInput 作為 offset，未經邊界檢查直接寫入
        buf.writeUInt8(255, userInput); // 命中

        // 使用字串寫入方法，且偏移量同樣受控
        buf.write(dataStr, userInput, "utf8"); // 命中
    }

    // P2: 測試 Buffer 複製時的越界隱患
    public verifyBufferCopy(src: Buffer, target: Buffer, userInput: number): void {
        // 將 userInput 作為目標 Buffer 的寫入起始位置
        src.copy(target, userInput); // 命中

        // 將 userInput 作為來源 Buffer 的讀取起始位置（可能導致邏輯越界或引發錯誤）
        src.copy(target, 0, userInput); // 命中
    }

    // P3: 測試強型別快取陣列（TypedArray）的不安全索引賦值
    public verifyTypedArray(typedArray: Int32Array, userInput: number, value: number): void {
        // 在 TypeScript 中，TypedArray 索引越界寫入不會拋出異常，而是會靜默失敗（Silent Failure），造成嚴重邏輯漏洞
        typedArray[userInput] = value; // 命中
    }

    // P4: 測試 WebAssembly 線性記憶體 DataView 的不安全寫入
    public verifyWasmMemoryWrite(view: DataView, userInput: number, payload: number): void {
        // 向記憶體特定位址寫入 32 位元整數，其位址（userInput）由外部控制且缺乏長度校驗
        view.setUint32(userInput, payload, true); // 命中

        // 向記憶體特定位址寫入 64 位元浮點數
        view.setFloat64(userInput, payload, true); // 命中
    }
}

// =============================================================================
// TypeScript CWE-22 (Path Traversal) Pattern-Either 測試檔案
// =============================================================================

import * as fs from 'fs';
import * as path from 'path';
import { promises as fsp } from 'fs';

class TypeScriptPathTraversalTestSuite {

    // P1: 測試 fs 原生讀取方法的路徑拼接
    public verifyFsRead(userInput: string): void {
        const baseDir = "/var/www/uploads/";

        // 傳統字串拼接讀取
        fs.readFile(baseDir + userInput, 'utf8', (err, data) => {}); // 命中

        // 樣板字串（Template Literals）拼接讀取
        fs.readFile(`${baseDir}${userInput}`, (err, data) => {}); // 命中

        // 同步讀取方法拼接
        fs.readFileSync(baseDir + userInput); // 命中
        fs.readFileSync(`${baseDir}${userInput}`); // 命中
    }

    // P2: 測試 fs 原生寫入與串流方法的路徑拼接
    public verifyFsWriteAndStreams(userInput: string, content: string): void {
        const baseDir = "/opt/storage/";

        // 檔案寫入方法拼接
        fs.writeFile(baseDir + userInput, content, (err) => {}); // 命中
        fs.writeFileSync(baseDir + userInput, content); // 命中

        // 建立檔案串流方法拼接
        fs.createReadStream(baseDir + userInput); // 命中
        fs.createWriteStream(baseDir + userInput); // 命中
    }

    // P3: 測試 fs/promises 非同步模組的路徑拼接
    public async verifyFsPromises(userInput: string, content: string): Promise<void> {
        const baseDir = "/home/user/files/";

        // promises 讀取與寫入
        await fsp.readFile(baseDir + userInput); // 命中
        await fsp.writeFile(baseDir + userInput, content); // 命中
    }

    // P4: 測試 path 模組的不安全路徑結合
    public verifyPathHelpers(userInput: string): void {
        const baseDir = "/var/data";

        // 單純呼叫 join 或 resolve 結合外部輸入
        path.join(baseDir, userInput); // 命中
        path.resolve(baseDir, userInput); // 命中
    }
}

// =============================================================================
// TypeScript CWE-416 (Use After Free) Pattern-Either 測試檔案
// =============================================================================

import { Writable, Readable } from 'stream';
import { Socket } from 'net';

// 模擬原生 C++ / WebAssembly 資源對象
interface WasmResource {
    free(): void;
    getValue(): number;
    setValue(val: number): void;
}

interface NativeObject {
    destroy(): void;
    update(data: string): void;
}

class TypeScriptUseAfterFreeTestSuite {

    // P1: 測試 Stream / 檔案描述符關閉後的使用
    public verifyStreamUseAfterFree(writeStream: Writable, readStream: Readable): void {
        // 寫入串流被關閉
        writeStream.close();
        // 關閉後仍嘗試寫入（將引發執行期錯誤）
        writeStream.write("some data"); // 命中

        // 讀取串流被銷毀
        readStream.destroy();
        // 銷毀後仍嘗試讀取
        readStream.read(); // 命中
    }

    // P2: 測試 Socket 結束連線後的使用
    public verifySocketUseAfterFree(socket: Socket): void {
        // Socket 連線結束
        socket.end();
        // 結束後仍嘗試透過該通道傳送封包
        socket.write("heartbeat"); // 命中
    }

    // P3: 測試 WebAssembly / N-API 原生資源釋放後的使用
    public verifyWasmAndNativeUseAfterFree(wasmRes: WasmResource, nativeObj: NativeObject): void {
        // 釋放了 WebAssembly 線性記憶體中的對象
        wasmRes.free();
        // 釋放後仍嘗試調用其方法修改數據（映射 Use-After-Free）
        wasmRes.setValue(42); // 命中

        // 銷毀底層 C++ 擴充套件綁定的對象
        nativeObj.destroy();
        // 銷毀後繼續操作該實例
        nativeObj.update("new payload"); // 命中
    }
}

// =============================================================================
// TypeScript CWE-125 (Out-of-bounds Read) Pattern-Either 測試檔案
// =============================================================================

class TypeScriptOutOfBoundsReadTestSuite {

    // P1: 測試 Buffer 讀取方法中的不安全偏移量
    public verifyBufferRead(buf: Buffer, userInput: number): void {
        // 外部傳入的 userInput 作為 offset，未經邊界檢查直接讀取單個位元組
        const val1 = buf.readUInt8(userInput); // 命中

        // 讀取 32 位元小端序整數，若 offset 接近邊界可能引發崩潰
        const val2 = buf.readInt32LE(userInput); // 命中

        // 讀取大端序浮點數
        const val3 = buf.readFloatBE(userInput); // 命中
    }

    // P2: 測試 DataView（常見於 WebAssembly 或二進位協定解析）的不安全讀取
    public verifyDataViewRead(view: DataView, userInput: number): number {
        // 讀取 8 位元無號整數，偏移量完全由外部控制
        const data1 = view.getUint8(userInput); // 命中

        // 讀取 32 位元帶號整數（包含大端序/小端序布林參數）
        const data2 = view.getInt32(userInput, true); // 命中

        // 讀取 64 位元浮點數
        return view.getFloat64(userInput, false); // 命中
    }

    // P3: 測試強型別快取陣列（TypedArray）的不安全索引讀取
    public verifyTypedArrayRead(typedArray: Uint8Array, userInput: number): number {
        // 在 TypeScript 中，TypedArray 越界讀取雖然不會引發 OS 崩潰，但會返回 undefined，
        // 若將其直接賦值給預期為 number 的變數，會引發非預期的邏輯漏洞。
        const element = typedArray[userInput]; // 命中

        // 直接在 return 語句中使用受控索引
        return typedArray[userInput]; // 命中
    }
}

// =============================================================================
// TypeScript CWE-78 (OS Command Injection) Pattern-Either 測試檔案
// =============================================================================

import * as child_process from 'child_process';
import { exec, execSync, spawn } from 'child_process';

type PromisifiedExec = (cmd: string, options?: any) => Promise<{ stdout: string; stderr: string }>;

class TypeScriptCommandInjectionTestSuite {

    // P1: 測試 child_process.exec 與直調 exec 的不安全字串拼接
    public verifyExecInjection(userInput: string): void {
        const baseCmd = "ping -c 3 ";

        child_process.exec(baseCmd + userInput, (err, stdout, stderr) => {}); // 命中
        child_process.exec(`${baseCmd}${userInput}`, (err, stdout) => {}); // 命中
        exec(baseCmd + userInput); // 命中
        exec(`nslookup ${userInput}`, {}); // 命中
    }

    // P2: 測試 同步執行的不安全指令拼接
    public verifyExecSyncInjection(userInput: string): void {
        const cmd = "ls -la ";

        child_process.execSync(cmd + userInput); // 命中
        child_process.execSync(`cat /var/log/${userInput}`); // 命中
        execSync(cmd + userInput); // 命中
        execSync(`tar -xzf ${userInput}`); // 命中
    }

    // P3: 測試 promisify 封裝後的非同步指令拼接
    public async verifyPromisifiedExec(userInput: string, execPromisified: PromisifiedExec): Promise<void> {
        await execPromisified("curl " + userInput); // 命中
        await execPromisified(`git clone ${userInput}`); // 命中
    }

    // P4: 測試 spawn 開啟 shell 屬性時的不安全字串拼接
    public verifySpawnWithShell(userInput: string): void {
        // 將選項拉至單行，確保符合 Semgrep 字串匹配樣式
        child_process.spawn("sh " + userInput, [], { shell: true }); // 命中
        child_process.spawn(`echo ${userInput}`, [], { env: {}, shell: true }); // 命中
        spawn("sh " + userInput, [], { shell: true }); // 命中
        spawn(`mkdir ${userInput}`, [], { shell: true }); // 命中
    }
}

// =============================================================================
// TypeScript CWE-94 (Code Injection) Pattern-Either 測試檔案
// =============================================================================

import * as vm from 'vm';

class TypeScriptCodeInjectionTestSuite {

    // P1: 測試全域 eval 函數的代碼注入
    public verifyEval(userInput: string): void {
        const prefix = "console.log(";
        
        // 使用傳統字串拼接
        eval(prefix + userInput); // 命中

        // 使用樣板字串
        eval(`const data = ${userInput}; process.exit(1);`); // 命中
    }

    // P2: 測試 Function 構造函數的代碼注入
    public verifyFunctionConstructor(userInput: string): void {
        // 使用 new Function 的動態函式本體拼接
        const dynamicFn1 = new Function("arg1", "return " + userInput); // 命中
        const dynamicFn2 = new Function(`console.log(${userInput})`); // 命中

        // 不帶 new 的 Function 直接調用
        const dynamicFn3 = Function("arg1", "return " + userInput); // 命中
        const dynamicFn4 = Function(`console.log(${userInput})`); // 命中
    }

    // P3: 測試 Node.js vm 模組各種不安全的執行方法
    public verifyVmContexts(userInput: string, context: vm.Context): void {
        // runInContext 注入
        vm.runInContext("const x = " + userInput, context); // 命中
        vm.runInContext(`console.log(${userInput})`, context); // 命中

        // runInNewContext 注入
        vm.runInNewContext("const y = " + userInput, {}); // 命中
        vm.runInNewContext(`console.log(${userInput})`, {}); // 命中

        // runInThisContext 注入
        vm.runInThisContext("const z = " + userInput); // 命中
        vm.runInThisContext(`console.log(${userInput})`); // 命中
    }

    // P4: 測試 vm.Script 對象實例化的代碼注入
    public verifyVmScript(userInput: string): void {
        // 建立可重複執行的 Script 物件時拼接外部輸入
        const script1 = new vm.Script("init(" + userInput + ")"); // 命中
        const script2 = new vm.Script(`const payload = ${userInput};`); // 命中
    }
}

// =============================================================================
// TypeScript CWE-120 (Buffer Copy without Checking Size) 測試檔案
// =============================================================================

class TypeScriptBufferOverflowTestSuite {

    // P1: 測試 Buffer 複製方法中未校驗長度的直接複製
    public verifyBufferCopy(src: Buffer, target: Buffer): void {
        // 直接將來源 src 內容複製到固定大小的 target 緩衝區中
        // 若 src.length > target.length，在特定偏移量下會引發溢位或 RangeError 崩潰
        src.copy(target); // 命中

        // 帶有偏移量參數但依舊沒有預先實施大小校驗的複製
        src.copy(target, 0, 0); // 命中
    }

    // P2: 測試強型別快取陣列（TypedArray）的不安全批量寫入
    public verifyTypedArraySet(fixedArray: Uint8Array, externalInput: Uint8Array): void {
        // .set() 會將外部陣列的所有元素直接寫入 fixedArray
        // 如果 externalInput 的長度大於 fixedArray 的剩餘空間，V8 會立即拋出 RangeError 導致服務中斷
        fixedArray.set(externalInput); // 命中

        // 指定目標起始偏移量的批量寫入
        fixedArray.set(externalInput, 2); // 命中
    }

    // P3: 測試 Buffer 寫入字串時未限制寫入長度上限
    public verifyBufferWrite(buf: Buffer, userInputString: string): void {
        // 向固定大小的 Buffer 寫入未知長度的字串，未指定寫入長度上限（第三個參數 length）
        // 這會導致資料遭到截斷、溢位或觸發底層不確定性
        buf.write(userInputString); // 命中

        // 僅指定寫入的 offset，仍未限制最大長度限制
        buf.write(userInputString, 4); // 命中
    }

    // P4: 測試自訂低階資料複製函數中缺乏長度邊界檢查
    public copyBuffer(source: Uint8Array, destination: Uint8Array): void {
        // 此結構符合自訂拷貝函數特徵，內部直接進行了迴圈或其他寫入操作，卻缺乏對長度的安全檢驗
        for (let i = 0; i < source.length; i++) {
            destination[i] = source[i];
        }
    } // 命中
}

// =============================================================================
// TypeScript CWE-434 (Unrestricted File Upload) Pattern-Either 測試檔案
// =============================================================================

import * as fs from 'fs';

// --- 模擬 Express, Multer 與 NestJS 環境型別，防止編譯出錯 ---
interface ExpressRequest {
    file: {
        originalname: string;
        filename: string;
        path: string;
    };
}

interface MulterFile {
    originalname: string;
    filename: string;
}

type MulterCallback = (error: Error | null, filename: string) => void;

interface StorageEngineOptions {
    destination?: any;
    filename?: (req: any, file: MulterFile, cb: MulterCallback) => void;
}

declare const multer: {
    diskStorage(options: StorageEngineOptions): any;
};

declare function Post(path?: string): MethodDecorator;
declare function UseInterceptors(interceptor: any): MethodDecorator;
declare function UploadedFile(): ParameterDecorator;
declare const FileInterceptor: (fieldName: string) => any;

// --- 測試套件主體 ---
class TypeScriptFileUploadTestSuite {

    // P1: 測試 Multer 磁碟儲存引擎直接信任原始檔名
    public verifyMulterStorage(): void {
        const unsafeStorage = multer.diskStorage({
            destination: '/var/www/uploads',
            filename: (req, file, cb) => {
                // 漏洞點：直接使用 file.originalname 作為儲存名稱，無任何副檔名校驗
                cb(null, file.originalname); 
            }
        }); // 命中
    }

    // P2: 測試自訂 Express 路由中直接將原始檔名拼接路徑寫入檔案系統
    public verifyCustomUploadRoute(req: ExpressRequest): void {
        const uploadDir = "/var/www/public/images/";
        const fileData = Buffer.alloc(0);

        // 情況 A: 使用 fs.writeFile 拼接原始檔名
        fs.writeFile(uploadDir + req.file.originalname, fileData, (err) => {}); // 命中

        // 情況 B: 使用 fs.writeFileSync 拼接原始檔名
        fs.writeFileSync(uploadDir + req.file.originalname, fileData); // 命中

        // 情況 C: 使用 fs.createWriteStream 拼接原始檔名
        fs.createWriteStream(uploadDir + req.file.originalname); // 命中
    }
}

// P3: 測試 NestJS 控制器中直接拿 UploadedFile 原始名稱做同步檔案寫入
class NestJsUploadController {

    @Post('upload')
    @UseInterceptors(FileInterceptor('file'))
    public uploadFile(@UploadedFile() file: MulterFile): void {
        const savePath = `./uploads/${file.originalname}`;
        // 漏洞點：沒有任何黑白名單過濾，直接儲存原始副檔名
        fs.writeFileSync(savePath, Buffer.alloc(0)); 
    } // 命中
}

// =============================================================================
// TypeScript CWE-476 (Null Pointer Dereference) Pattern-Either 測試檔案
// =============================================================================

interface UserProfile {
    id: string;
    name: string;
    getRole(): string;
}

class TypeScriptNullPointerTestSuite {

    // P1: 測試 TypeScript 非空斷言操作符 (!.) 的濫用
    public verifyNonNullAssertion(user: UserProfile | null): void {
        // 漏洞點：使用 ! 強制當作非空處理，若 user 真的為 null 則會引發運行時崩潰
        const name = user!.name; // 命中
        const role = user!.getRole(); // 命中
    }

    // P2: 測試 陣列尋找（Array.find）後未經檢查的直接解參照
    public verifyArrayFind(users: UserProfile[]): void {
        // .find 在找不到符合條件的元素時會回傳 undefined
        // 漏洞點：直接存取屬性或呼叫方法
        const targetName = users.find(u => u.id === "101").name; // 命中
        const targetRole = users.find(u => u.id === "102").getRole(); // 命中
    }

    // P3: 測試 映射集合（Map.get）後未經檢查的直接解參照
    public verifyMapGet(userMap: Map<string, UserProfile>): void {
        // .get 在 key 不存在時會回傳 undefined
        // 漏洞點：未經 if 檢查直接讀取
        const specName = userMap.get("admin").name; // 命中
        const specRole = userMap.get("guest").getRole(); // 命中
    }
}

// P4: 測試 明確宣告回傳值包含 null/undefined 的函數直接解參照
function fetchConfig(env: string): { apiToken: string } | null {
    if (env === "prod") return { apiToken: "secret_token" };
    return null;
}

function executeConfig(): void {
    // 漏洞點：fetchConfig 的回傳型別可能為 null，直接點出屬性將造成崩潰
    const token = fetchConfig("dev").apiToken; // 命中
}

function fetchBackupConfig(env: string): { url: string } | undefined {
    if (env === "local") return { url: "http://localhost" };
    return undefined;
}

function executeBackup(): void {
    // 漏洞點：直接解參照可能為 undefined 的回傳值
    const url = fetchBackupConfig("cloud").url; // 命中
}

// =============================================================================
// TypeScript CWE-121 (Stack-based Buffer Overflow) 測試檔案
// =============================================================================

interface NestedNode {
    name: string;
    child?: NestedNode;
}

class TypeScriptStackOverflowTestSuite {

    // P1: 測試局部函式範疇中固定小快取區的不安全寫入（邏輯堆疊溢位）
    public processLocalBuffer(userInput: string): void {
        // 在函式內部局部宣告了一個固定 64 位元組的微小快取
        const localStackBuf = Buffer.alloc(64);
        
        console.log("Processing log internally...");
        // 漏洞點：直接寫入長度未知的 userInput，若 userInput 換算位元組大於 64，
        // 在 Node.js 中雖然不會覆蓋真正暫存器，但會拋出 RangeError 導致當前行程直接當機
        localStackBuf.write(userInput); // 命中
    }

    // P2: 測試局部範疇固定大小 TypedArray 的不安全批量寫入
    public processLocalTypedArray(externalBytes: Uint8Array): void {
        // 內部建立一個固定 16 元素的局部陣列
        const localArray = new Uint8Array(16);

        // 漏洞點：未經長度比較直接 .set()。若外部輸入長度大於 16 則引發 Crash
        localArray.set(externalBytes); // 命中
    }

    // P3: 測試缺乏最大深度限制的惡意遞迴（呼叫堆疊耗盡）
    public parseDeepTree(node: NestedNode): void {
        if (!node) return;

        // 執行某些業務邏輯
        const currentNodeName = node.name;

        // 漏洞點：直接向深處遞迴，如果攻擊者傳入一個故意串接了 20,000 層的惡意 JSON 物件，
        // 將直接引發 "RangeError: Maximum call stack size exceeded" 造成伺服器拒絕服務 (DoS)
        if (node.child) {
            this.parseDeepTree(node.child); // 命中
        }
    }
}

// =============================================================================
// TypeScript CWE-502 (Deserialization of Untrusted Data) 測試檔案
// =============================================================================

// --- 模擬高風險第三方反序列化套件介面，確保編譯無語法錯誤 ---
interface NodeSerialize {
    unserialize(str: string, options?: any): any;
}

interface YamlModule {
    load(str: string, options?: any): any;
    unsafeLoad(str: string, options?: any): any;
}

declare const nodeSerialize: NodeSerialize;
declare const unserialize: (str: string) => any;
declare const yaml: YamlModule;
declare const load: (str: string) => any;

class TypeScriptDeserializationTestSuite {

    // P1: 測試 node-serialize 的不安全反序列化
    public verifyNodeSerialize(userInput: string): void {
        const obj1 = nodeSerialize.unserialize(userInput); // 命中
        const obj2 = unserialize(userInput); // 命中
    }

    // P2: 測試 js-yaml 具備執行任意程式碼風險的載入器
    public verifyYamlDeserialization(userInput: string): void {
        const config1 = yaml.load(userInput); // 命中
        const config2 = yaml.unsafeLoad(userInput); // 命中
        const config3 = load(userInput); // 命中
    }

    // P3: 測試傳統 JavaScript 專案中，利用 eval 惡意還原物件圖形的手法
    public verifyEvalDeserialization(userInput: string): void {
        // 外部傳入一個帶有立即執行函數的物件字串，藉由 eval 還原時會直接觸發執行
        const nativeObj1 = eval('(' + userInput + ')'); // 命中
        
        // 使用樣板字串的動態 eval 還原
        const nativeObj2 = eval(`(${userInput})`); // 命中
    }
}

// =============================================================================
// TypeScript CWE-122 (Heap-based Buffer Overflow - Logical) 測試檔案
// =============================================================================

interface PoolObject {
    id: number;
    active: boolean;
}

class TypeScriptHeapOverflowTestSuite {
    private objectPoolArray: PoolObject[] = new Array(100);
    private customMapPool: Map<number, PoolObject> = new Map();

    // P1: 測試 Heap 上不安全、未初始化快取的分配行為
    public handleHeapAllocation(userInputSize: number, incomingData: Buffer): Buffer {
        // 漏洞點：allocUnsafe 直接在 V8 的 Heap 之外或內部非零初始化一塊記憶體
        // 若隨後沒有用正確長度填滿，這塊緩衝區將包含先前其他操作殘留的敏感資料
        const unsafeHeapBuffer = Buffer.allocUnsafe(userInputSize); // 命中
        
        // 相同原理的慢速非池化分配方法
        const slowHeapBuffer = Buffer.allocUnsafeSlow(userInputSize); // 命中

        // 僅做了部分複製，殘留部分直接回傳即造成記憶體漏洞
        incomingData.copy(unsafeHeapBuffer, 0, 0, 10);
        return unsafeHeapBuffer;
    }

    // P2: 測試自訂堆積物件池中未做邊界檢查的索引越界寫入
    public saveToObjectPool(indexInput: number, obj: PoolObject): void {
        // 情況 A：直接使用外部受控索引對定長陣列 pool 進行寫入
        // 在 TypeScript 中，雖然不會造成傳統 C 的記憶體當機，但會使陣列長度非預期膨脹至百萬級別，
        // 耗盡 V8 堆積記憶體引發 OOM (Out of Memory) 的 DoS 攻擊
        this.objectPoolArray[indexInput] = obj; // 命中

        // 情況 B：使用自訂物件池的類別方法（如 Map 或類別封裝的 set）進行索引指定，且缺乏長度限制
        this.customMapPool.set(indexInput, obj); // 命中
    }
}

// =============================================================================
// TypeScript CWE-863 (Incorrect Authorization) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬資料庫與 HTTP 請求物件，確保編譯無語法錯誤 ---
interface AuthenticatedRequest {
    user: { id: string; role: string };
    params: { id: string };
    body: { id: string; content: string };
}

interface FakeModel {
    findOne(query: any): Promise<any>;
    updateOne(query: any, data: any): Promise<any>;
    findByIdAndUpdate(id: string, data: any): Promise<any>;
    deleteOne(query: any): Promise<any>;
}

declare const documentModel: FakeModel;
declare function Delete(path?: string): MethodDecorator;

class TypeScriptAuthorizationTestSuite {

    // P1: 測試直接信任前端參數進行資料查找或更新（橫向越權/IDOR）
    public async verifyDirectObjectReference(req: AuthenticatedRequest): Promise<void> {
        // 漏洞點：雖然使用者 req.user 已登入，但查詢訂單時僅憑 params.id
        // 任何登入的使用者只要竄改 URL 上的 id，就能偷看或篡改他人的資料
        const order = await documentModel.findOne({ id: req.params.id }); // 命中

        // 直接用 params.id 進行資料更新
        await documentModel.updateOne({ id: req.params.id }, { content: req.body.content }); // 命中

        // 直接用 body.id 進行識別更新
        await documentModel.findByIdAndUpdate(req.body.id, { content: req.body.content }); // 命中
    }

    // P2: 測試查出資料後，缺乏所有權（Ownership）比對就直接刪除資源的邏輯
    public async verifyMissingOwnershipCheck(req: AuthenticatedRequest): Promise<void> {
        const item = await documentModel.findOne({ id: req.params.id }); // 命中
        
        console.log(`Document found: ${item.title}`);
        
        // 漏洞點：查出來之後，沒有檢查 if (item.ownerId !== req.user.id) 
        // 任何人都可以觸發此刪除邏輯，造成越權刪除
        await documentModel.deleteOne({ id: req.params.id });
    }
}

// P3: 測試 NestJS 控制器中，敏感操作完全暴露，缺乏 Guard 或權限裝飾器（縱向越權）
class AdminController {

    // 漏洞點：此為全域或類別內部的敏感刪除功能
    // 方法上卻沒有掛載任何 @UseGuards(RolesGuard) 或 @Roles('admin')，導致一般權限使用者也能存取
    @Delete('user/:id')
    public async deleteUser(req: AuthenticatedRequest): Promise<void> {
        await documentModel.deleteOne({ id: req.params.id });
    } // 命中
}

// =============================================================================
// TypeScript CWE-20 (Improper Input Validation) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬 Express 環境型別，防止編譯出錯 ---
interface ExpressRequest {
    query: any;
    body: any;
}

interface ExpressResponse {
    redirect(url: string): void;
}

class TypeScriptInputValidationTestSuite {

    // P1: 測試直接將外部輸入轉型用於物件動態屬性查詢
    public verifyDynamicPropertyAccess(req: ExpressRequest): void {
        const configStorage: Record<string, string> = { "theme": "dark" };

        // 情況 A：透過 body 賦值後動態存取
        const userInput = req.body;
        const result1 = configStorage[userInput]; // 命中

        // 情況 B：透過 query 賦值後動態存取
        let queryInput = req.query;
        const result2 = configStorage[queryInput]; // 命中
    }

    // P2: 測試不安全的正規表達式動態建立
    public verifyUnsafeRegex(userInput: string): void {
        // 動態拼接外部字串來建立 RegExp，容易導致惡意注入
        const dynamicRegex1 = new RegExp("https://safe-domain.com/" + userInput); // 命中
        const dynamicRegex2 = new RegExp(`^/user/${userInput}/profile`); // 命中
        
        // 直接將外部輸入初始化為規則
        const dynamicRegex3 = new RegExp(userInput); // 命中
    }

    // P3: 測試將未經過濾的輸入直接丟入重定向（開放式重定向漏洞）
    public verifyOpenRedirect(req: ExpressRequest, res: ExpressResponse): void {
        // 漏洞點：直接從 query 中取出參數進行重新導向，無安全域名白名單驗證
        res.redirect(req.query.target); // 命中

        // 漏洞點：直接從 body 中取出參數進行重新導向
        res.redirect(req.body.url); // 命中
    }
}

// =============================================================================
// TypeScript CWE-284 (Improper Access Control) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬 Express & NestJS 環境型別，防止編譯出錯 ---
interface ExpressResponse {
    setHeader(name: string, value: string): void;
}

interface ExpressApp {
    get(path: string, handler: (req: any, res: any) => void): void;
}

interface ExpressRouter {
    post(path: string, handler: (req: any, res: any) => void): void;
}

declare const cors: (options: { origin: string | boolean }) => any;
declare const app: ExpressApp;
declare const router: ExpressRouter;
declare function Controller(prefix: string): ClassDecorator;

// --- 測試套件主體 ---
class TypeScriptAccessControlTestSuite {

    // P1: 測試過於寬鬆的 CORS 配置
    public verifyCorsSettings(res: ExpressResponse): void {
        // 漏洞點：將 origin 設為通配符，允許任何外部惡意網域跨域讀取敏感資料
        const middleware1 = cors({ origin: '*' }); // 命中
        const middleware2 = cors({ origin: true }); // 命中

        // 原生設定頭部漏洞
        res.setHeader('Access-Control-Allow-Origin', '*'); // 命中
    }

    // P2: 測試敏感路由未配置驗證中間件
    public verifyExposedRoutes(): void {
        const sensitiveHandler = (req: any, res: any) => {
            console.log("Accessing sensitive admin area");
        };

        // 漏洞點：/admin 開頭的敏感功能直接綁定處理器，中間沒有任何 authMiddleware 攔截
        app.get('/admin/users', sensitiveHandler); // 命中

        // 路由層級暴露
        router.post('/config/update', sensitiveHandler); // 命中
    }
}

// P3: 測試 NestJS 控制器中，敏感字樣 API 控制器完全暴露且未掛載 @UseGuards
@Controller('admin')
class ExposedAdminController {
    public deleteDatabase(): string {
        return "Database deleted!";
    }
} // 命中

// =============================================================================
// TypeScript CWE-200 (Sensitive Information Exposure) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬 Express 環境型別，防止編譯出錯 ---
interface Response {
    send(body: any): Response;
    json(obj: any): Response;
    status(code: number): Response;
}

class TypeScriptInformationExposureTestSuite {

    // P1: 測試內部錯誤與堆疊追蹤資訊的外洩
    public verifyErrorStackLeak(res: Response): void {
        try {
            throw new Error("Internal database operation failed connection timeout");
        } catch (error: any) {
            // 漏洞點：直接回傳詳細的 stack trace 給用戶，暴露內部檔案路徑與框架漏洞
            res.send(error.stack); // 命中

            // 漏洞點：將整個原生 error 物件包裹在 JSON 中回傳
            res.json({ success: false, error: error }); // 命中

            // 漏洞點：在特定狀態碼後直接傳送原始 error
            res.status(500).send(error); // 命中
        }
    }

    // P2: 測試直接將包含機敏關鍵字欄位的物件序列化回傳
    public verifySensitiveFieldsLeak(res: Response, userRecord: any): void {
        // 漏洞點：直接在響應中夾帶明文字樣的密碼欄位
        res.json({
            id: userRecord.id,
            username: userRecord.username,
            password: userRecord.hashedPassword // 命中
        });

        // 漏洞點：直接在 send 中暴露 secret 欄位
        res.send({
            status: "authenticated",
            secret: "super_secret_api_key_123" // 命中
        });
    }

    // P3: 測試完整環境變數配置的外洩
    public verifyEnvironmentLeak(res: Response): void {
        // 漏洞點：將整個進程的環境變數印到日誌中，容易被日誌收集系統外洩
        console.log(process.env); // 命中

        // 漏洞點：直接透過 API 端點將所有環境變數（包含私鑰、資料庫帳密）回傳給前端
        res.send(process.env); // 命中
    }
}

// =============================================================================
// TypeScript CWE-306 (Missing Authentication) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬 Express & NestJS 環境型別與裝飾器，防止編譯出錯 ---
interface Request { body: any; }
interface Response { send(msg: string): void; }

interface ExpressApp {
    post(path: string, handler: (req: Request, res: Response) => void): void;
    put(path: string, handler: (req: Request, res: Response) => void): void;
}

interface ExpressRouter {
    post(path: string, handler: (req: Request, res: Response) => void): void;
}

declare const app: ExpressApp;
declare const router: ExpressRouter;

declare function Post(path?: string): MethodDecorator;

interface UserService {
    changePassword(uid: string, pass: string): void;
}

interface PaymentService {
    processPayment(amount: number): void;
}

// --- 測試套件主體 ---
class TypeScriptAuthenticationTestSuite {

    // P1: 測試 Express 關鍵路由完全遺漏認證中間件
    public verifyExpressMissingAuth(): void {
        const sensitiveHandler = (req: Request, res: Response) => {
            res.send("Critical action executed");
        };

        // 漏洞點：這些高危險關鍵操作直接暴露給大眾，中間沒有任何如 passport.authenticate() 的中間件
        app.post('/api/checkout', sensitiveHandler); // 命中
        router.post('/user/change-password', sensitiveHandler); // 命中
        app.put('/api/payment/update', sensitiveHandler); // 命中
    }
}

// P2: 測試 NestJS 控制器方法執行關鍵邏輯，卻沒有 Guard 保護
class AccountController {
    private userService!: UserService;
    private paymentService!: PaymentService;

    // 漏洞點：此處執行了修改密碼的關鍵功能，但方法上方完全沒有掛載認證 Guard
    @Post('reset-pass')
    public updatePassword(req: any): void {
        this.userService.changePassword(req.body.userId, req.body.newPassword);
    } // 命中

    // 漏洞點：此處執行了支付功能，同樣缺乏身份驗證攔截
    @Post('pay')
    public executePayment(req: any): void {
        this.paymentService.processPayment(req.body.amount);
    } // 命中
}

// =============================================================================
// TypeScript CWE-918 (Server-Side Request Forgery) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬主流 HTTP 套件型別結構，防範 TypeScript 編譯錯誤 ---
interface AxiosOptions {
    url?: string;
    method?: string;
    data?: any;
    [key: string]: any;
}

interface AxiosInstance {
    (url: string, config?: any): Promise<any>;
    get(url: string, config?: any): Promise<any>;
    post(url: string, data?: any, config?: any): Promise<any>;
    request(config: AxiosOptions): Promise<any>;
}

declare const axios: AxiosInstance;
declare function fetch(url: string, init?: any): Promise<any>;

class TypeScriptSsrfTestSuite {

    // P1: 測試 axios 各種快捷請求方法（get, post, 直調）的不安全 URL 拼接
    public async verifyAxiosShortcuts(userInput: string): Promise<void> {
        const baseUrl = "https://api.external-service.com/v1/data?query=";

        // 漏洞點：將使用者輸入與網址直接進行字串相加，若輸入為 `&url=http://127.0.0.1/admin` 即能引發請求改道
        await axios.get(baseUrl + userInput); // 命中
        await axios.get(`https://example.com/proxy/${userInput}`); // 命中

        // 測試 POST 方法下的直接拼接
        await axios.post("http://partner-service.local/webhook?target=" + userInput, {}); // 命中
        await axios.post(`http://api.internal/fetch?url=${userInput}`); // 命中

        // 測試直接調用建構方法
        await axios("http://target.com/feed/" + userInput); // 命中
        await axios(`https://avatar-service.net/u/${userInput}`); // 命中
    }

    // P2: 測試 axios.request 參數物件中的配置屬性漏洞
    public async verifyAxiosRequestConfig(userInput: string): Promise<void> {
        // 漏洞點：在配置物件中，將 url 欄位直接分配給一個不安全的樣板字串或拼接結果
        await axios.request({
            method: 'GET',
            url: "https://v1.image-fetcher.com/get?path=" + userInput,
            timeout: 5000
        }); // 命中

        await axios.request({
            method: 'POST',
            url: `https://pdf-render.internal/generate?source=${userInput}`
        }); // 命中
    }

    // P3: 測試 node-fetch 或全球通用 fetch 函數的不安全調用
    public async verifyFetchApi(userInput: string): Promise<void> {
        // 漏洞點：直接使用外部受控輸入作為 fetch 的終點路徑
        await fetch("https://rss-reader.org/atom?feed=" + userInput, { method: 'GET' }); // 命中
        await fetch(`http://metadata-mirror.local/query?target=${userInput}`); // 命中
    }
}

// =============================================================================
// TypeScript CWE-77 (Command Injection) Pattern-Either 測試檔案
// =============================================================================

import * as child_process from 'child_process';
import { exec, execSync, spawn } from 'child_process';

class TypeScriptCommandInjectionTestSuite {

    // P1: 測試 child_process.exec 與解構後的 exec 非同步命令注入
    public verifyAsyncExec(userInput: string): void {
        const baseCmd = "ping -c 4 ";

        // 漏洞點：使用全稱 child_process 進行字串拼接，外部若傳入 "127.0.0.1; rm -rf /" 將直接執行後者
        child_process.exec(baseCmd + userInput, (error, stdout, stderr) => {
            console.log(stdout);
        }); // 命中

        // 使用樣板字串拼接
        child_process.exec(`nslookup ${userInput}`, (err, stdout) => {}); // 命中

        // 測試直接調用解構後的 exec 方法
        exec(baseCmd + userInput, (error, stdout) => {}); // 命中
        exec(`curl -s ${userInput}`, (err, stdout) => {}); // 命中
    }

    // P2: 測試 child_process.execSync 與解構後的 execSync 同步命令注入
    public verifySyncExec(userInput: string): void {
        const baseCmd = "tar -xzf ";

        // 漏洞點：同步命令拼接執行，會阻塞執行緒且極度危險
        child_process.execSync(baseCmd + userInput); // 命中
        child_process.execSync(`ls -la ${userInput}`); // 命中

        // 測試直接調用解構後的 execSync 方法
        execSync(baseCmd + userInput); // 命中
        execSync(`echo ${userInput}`); // 命中
    }

    // P3: 測試開啟 shell: true 導致的 spawn 安全邊界破裂
    public verifySpawnWithShell(userInput: string): void {
        // 當 spawn 開啟了 { shell: true }，傳入的第一個字串將交由 shell 解析
        // 漏洞點：此時如果進行字串拼接，spawn 的防護效果將完全失效，退化成 exec 的注入漏洞
        child_process.spawn("cat " + userInput, [], { shell: true }); // 命中
        child_process.spawn(`grep ${userInput} access.log`, [], { shell: true }); // 命中

        // 測試直接調用解構後的 spawn 方法
        spawn("sh " + userInput, [], { shell: true }); // 命中
        spawn(`id ${userInput}`, [], { shell: true }); // 命中
    }
}

// =============================================================================
// TypeScript CWE-639 (User-Controlled Key Authorization Bypass) 測試檔案
// =============================================================================

// --- 模擬強型別 Express 請求與資料庫持久層接口 ---
interface Request {
    user: { id: string; role: string };
    params: { accountId: string; invoiceId: string };
    body: { targetCardId: string; payload: any };
    query: { profileId: string };
}

interface RepositoryFake {
    findOne(options: { where: { id: string } }): Promise<any>;
    find(query: { accountNumber: string }): Promise<any[]>;
    destroy(options: { where: { id: string } }): Promise<void>;
}

interface MongooseModelFake {
    findById(id: string): Promise<any>;
    findOneAndUpdate(query: { _id: string }, updateData: any): Promise<any>;
}

declare const accountRepository: RepositoryFake;
declare const userModel: MongooseModelFake;

class TypeScriptIdorKeyTestSuite {

    // P1: 測試直接將用戶可控的控制鍵傳入查詢方法，缺乏與 req.user.id 關聯
    public async verifyInsecureReads(req: Request): Promise<any> {
        // 漏洞點：直接從 params 獲取 accountId 進行敏感賬戶查詢
        // 攻擊者只需遍歷 accountId 即可獲取任意用戶的賬戶細節
        const account = await accountRepository.findOne({ 
            where: { id: req.params.accountId } 
        }); // 命中

        // 透過 body 控制鍵查詢
        const cards = await accountRepository.find({ 
            accountNumber: req.body.targetCardId 
        }); // 命中

        // 透過 query 控制鍵查詢
        const profile = await userModel.findById(req.query.profileId); // 命中

        return { account, cards, profile };
    }

    // P2: 測試直接使用用戶控制鍵對敏感對象執行寫入、異動或刪除
    public async verifyInsecureWrites(req: Request): Promise<void> {
        // 漏洞點：未經任何當前登入者身分比對，直接根據前端傳來的 invoiceId 進行銷毀
        await accountRepository.destroy({
            where: { id: req.params.invoiceId }
        }); // 命中

        // 漏洞點：直接對前端傳來的對象 Key 進行數據篡改
        await userModel.findOneAndUpdate(
            { _id: req.body.targetCardId }, 
            req.body.payload
        ); // 命中
    }
}

// =============================================================================
// TypeScript CWE-770 (Allocation of Resources Without Limits) 測試檔案
// =============================================================================

// --- 模擬 Express 環境型別，防止編譯出錯 ---
interface ExpressRequest {
    body: any;
    query: any;
}

interface ExpressApp {
    post(path: string, handler: (req: any, res: any) => void): void;
}

interface ExpressRouter {
    post(path: string, handler: (req: any, res: any) => void): void;
}

declare const app: ExpressApp;
declare const router: ExpressRouter;

class TypeScriptResourceAllocationTestSuite {

    // P1: 測試前端非信任資料直接觸發記憶體/陣列分配（OOM 漏洞）
    public verifyMemoryAllocation(req: ExpressRequest): void {
        // 漏洞點：如果 req.body.size 傳入 2,000,000,000，Node.js 記憶體會直接被吃滿並崩潰
        const dynamicBuffer = Buffer.alloc(req.body.size); // 命中

        // 自 query 讀取長度
        const queryBuffer = Buffer.alloc(req.query.length); // 命中

        // 使用非信任輸入直接初始化大陣列
        const hugeArray = new Array(req.body.count); // 命中
    }

    // P2: 測試高危險/高開銷端點暴露，完全沒有掛載限流機制 (Missing Rate Limiting)
    public verifyUnthrottledEndpoints(): void {
        const sensitiveHandler = (req: any, res: any) => {
            console.log("Processing expensive crypto or database operations");
        };

        // 漏洞點：/api/login 端點直接暴露，攻擊者可藉由密集的暴力破解或請求轟炸癱瘓伺服器 IO
        app.post('/api/login', sensitiveHandler); // 命中

        // 漏洞點：簡訊發送端點缺乏速率限制，容易遭到惡意刷簡訊造成營運損失與 DoS
        router.post('/api/sms/send', sensitiveHandler); // 命中
    }

    // P3: 測試受前端控制的計時器資源分配
    public verifyTimerAllocation(req: ExpressRequest): void {
        const dummyTask = () => console.log("Task executed");

        // 漏洞點：攻擊者可以傳入極大的計時數字，讓 Node.js 事件迴圈（Event Loop）中殘留大量定時器物件不被釋放
        setTimeout(dummyTask, req.body.delay); // 命中

        // 循環計時器漏洞
        setInterval(dummyTask, req.query.interval); // 命中
    }
}

// =============================================================================
// TypeScript CWE-287 (Improper Authentication) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬 Express 與外部認證套件型別，防止編譯出錯 ---
interface ExpressRequest {
    headers: {
        authorization?: string;
        'x-api-key'?: string;
    };
    query: any;
}

interface ExpressResponse {
    status(code: number): ExpressResponse;
    sendStatus(code: number): void;
    send(msg: string): ExpressResponse;
}

type NextFunction = () => void;

interface JwtModule {
    verify(token: string, secret: string, options?: any): any;
    decode(token: string): any;
}

declare const jwt: JwtModule;

class TypeScriptAuthenticationTestSuite {

    // P1: 測試密鑰、密碼或驗證碼比對時的弱型別不安全比較 (Weak Comparison)
    public verifyWeakCredentialCheck(inputToken: string, storedSecret: string): boolean {
        // 漏洞點：使用 == 運算子，在 TS/JS 環境中若一端傳入特定物件或布林值，
        // 隱式型別轉換可能導致比對意外成功，應使用 === 或 crypto.timingSafeEqual
        if (storedSecret == inputToken) {
            return true; // 命中
        }

        if (storedSecret != inputToken) {
            return false; // 命中
        }

        return false;
    }

    // P2: 測試自訂中間件漏洞：捕獲錯誤認證或空標頭後未阻斷（遺漏 return）
    public validateAuthMiddleware(req: ExpressRequest, res: ExpressResponse, next: NextFunction): void {
        // 漏洞點：雖然設定了 401 狀態碼，但下方緊接著執行了 next() 且沒有呼叫 return，
        // 導致 Express 路由控制權依然交給後續的敏感處理器，認證形同虛設
        if (!req.headers.authorization) {
            res.status(401);
            next(); // 命中
        }

        // 相同原理的 sendStatus 遺漏阻斷漏洞
        if (!req.headers['x-api-key']) {
            res.sendStatus(401);
            next(); // 命中
        }
    }

    // P3: 測試不安全的 JWT 配置與解碼行為
    public verifyInsecureJwt(req: ExpressRequest): void {
        const token = req.query.token as string;
        const secretKey = "super-secret-key";

        // 漏洞點：在認證選項中，明確允許了 'none' 演算法，攻擊者可偽造無簽章的惡意 Token
        const payload1 = jwt.verify(token, secretKey, {
            algorithms: ['HS256', 'none']
        }); // 命中

        // 漏洞點：直接解碼（decode）獲取資料卻未經驗證（verify）簽章完整性，直接信任內文
        const payload2 = jwt.decode(token); // 命中
    }
}

// =============================================================================
// TypeScript CWE-269 (Improper Privilege Management) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬 Express 與 資料庫持久層型別，防止編譯出錯 ---
interface ExpressRequest {
    body: any;
    query: any;
}

interface UserModel {
    id: string;
    username: string;
    role: string;
    isAdmin: boolean;
}

interface DatabaseModelFake {
    update(data: any, options?: any): Promise<any>;
    findByIdAndUpdate(id: string, data: any, options?: any): Promise<any>;
}

declare const userDb: DatabaseModelFake;

class TypeScriptPrivilegeManagementTestSuite {

    // P1: 測試 Node.js 系統行程（Process）級別的不安全 UID/GID 提權控制
    public verifyProcessPrivilegeSwitch(req: ExpressRequest): void {
        // 漏洞點：將前端傳入的參數直接給予 setuid 執行，
        // 攻擊者可傳入 "0" (root)，讓當前執行緒瞬間獲取作業系統最高管理員權限
        process.setuid(req.body.targetUid); // 命中
        process.setuid(req.query.uid); // 命中

        // 相同的組別提權漏洞
        process.setgid(req.body.targetGid); // 命中
    }

    // P2: 測試物件與資料庫更新時的批量賦值（Mass Assignment / Over-posting）提權漏洞
    public async verifyMassAssignment(req: ExpressRequest, currentUser: UserModel): Promise<void> {
        // 漏洞點：將外部傳入的整個 body 物件與現有使用者物件合併
        // 若 body 內夾帶 { "role": "admin", "isAdmin": true }，使用者就能在不知情下完成自我提權
        Object.assign(currentUser, req.body); // 命中

        // 漏洞點：直接將整個不信任的 body 物件丟進資料庫更新函式
        await userDb.update(req.body); // 命中

        // 漏洞點：根據 ID 更新資料庫時未指定白名單欄位，直接帶入 body
        await userDb.findByIdAndUpdate(currentUser.id, req.body); // 命中
    }

    // P3: 測試屬性層級直接受控賦值漏洞
    public verifyDirectPropertyElevation(req: ExpressRequest, targetUser: UserModel): void {
        // 漏洞點：直接將前端的任意參數直接對核心特權屬性進行覆蓋，缺乏嚴格的角色列舉或布林硬校驗
        targetUser.isAdmin = req.body.adminStatus; // 命中
        targetUser.role = req.body.newRole; // 命中
    }
}

// =============================================================================
// TypeScript CWE-119 (Buffer Bounds Restriction) Pattern-Either 測試檔案
// =============================================================================

interface ExpressRequest {
    body: {
        payload: string;
        offset: number;
        length: number;
        start: number;
        end: number;
    };
}

class TypeScriptBufferBoundsTestSuite {

    // P1: 測試在不安全分配的 Buffer 中，寫入操作的偏移量與長度受控
    public verifyUnsafeBufferWrite(req: ExpressRequest): void {
        // 分配 1024 位元組未初始化的 Heap 空間
        const unsafeBuffer = Buffer.allocUnsafe(1024);

        // 漏洞點：寫入的 offset 與 length 直接由前端 req.body 決定。
        // 若傳入負數或大於 1024 的值，會觸發 Node.js 底層的 RangeError 導致進程崩潰（DoS），
        // 或者當長度不當且隨後輸出時，會把未被覆蓋的堆積記憶體殘留片段（外洩機敏個資）一併回傳。
        unsafeBuffer.write(req.body.payload, req.body.offset, req.body.length); // 命中

        // 僅指定偏移量的寫入特徵
        unsafeBuffer.write(req.body.payload, req.body.offset); // 命中
    }

    // P2: 測試記憶體緩衝區複製 (copy) 過程中的邊界越界風險
    public verifyBufferCopy(req: ExpressRequest, sourceBuffer: Buffer): Buffer {
        const targetBuffer = Buffer.alloc(512); // 安全零初始化

        // 漏洞點：複製操作中，目標起始點、來源起始點與終點皆直接套用前端參數，
        // 未經 `if (targetStart + length > targetBuffer.length)` 這種邊界檢查，極易導致邏輯溢出。
        sourceBuffer.copy(targetBuffer, req.body.start, req.body.offset, req.body.end); // 命中

        // 簡化版的複製特徵
        sourceBuffer.copy(targetBuffer, req.body.start); // 命中

        return targetBuffer;
    }

    // P3: 測試不安全的緩衝區子檢視切片 (subarray / slice)
    public verifyBufferSlicing(req: ExpressRequest): Buffer {
        const sharedMemoryPool = Buffer.allocUnsafe(2048);

        // 漏洞點：直接使用外部輸入的 start 與 end 進行記憶體切片。
        // 在 TypeScript 中，這會使返回的子緩衝區直接映射到未預期的記憶體區塊，造成嚴重的多租戶資料外洩。
        const partialView1 = sharedMemoryPool.subarray(req.body.start, req.body.end); // 命中

        // 舊版或傳統風格的 slice 切片方法
        const partialView2 = sharedMemoryPool.slice(req.body.start, req.body.end); // 命中

        return partialView1;
    }
}

// =============================================================================
// TypeScript CWE-798 (Use of Hard-coded Credentials) Pattern-Either 測試檔案
// =============================================================================

// --- 模擬外部模組與連接配置，防止編譯出錯 ---
interface JwtModule {
    verify(token: string, secret: string, options?: any): any;
}

interface ConnectionOptions {
    type?: string;
    host?: string;
    username?: string;
    password?: string;
    secret?: string;
}

class DataSource {
    constructor(options: ConnectionOptions) {
        console.log("Database initialized with option block.");
    }
}

declare const jwt: JwtModule;
declare function createConnection(options: ConnectionOptions): any;

class TypeScriptHardcodedCredentialsTestSuite {

    // P1: 測試直接將金鑰、密碼以明文字串常量宣告並指派給變數
    public verifyVariableHardcoding(): void {
        // 漏洞點：將敏感金鑰、密碼直接以明文 const/let/var 寫在程式碼中
        const dbPassword = "SuperSecretPassword123!"; // 命中
        let jwtSecret = "my-ultra-secure-private-jwt-sign-key"; // 命中
        var apiKey = "AIzaSyAzN_ExampleApiKey_98765"; // 命中

        console.log("Variables loaded.");
    }

    // P2: 測試在調用函式或實例化類別時，直接就地（Inline）傳入硬編碼憑證
    public verifyFunctionCallHardcoding(token: string): void {
        // 漏洞點：直接將簽章驗證金鑰寫死在驗證函式中
        jwt.verify(token, "fixed_fallback_secret_key_dont_do_this"); // 命中

        // 漏洞點：在 TypeORM / Sequelize 風格的資料庫連接中硬編碼密碼
        new DataSource({
            type: "mysql",
            host: "localhost",
            username: "root",
            password: "mypassword123" // 命中
        });

        // 傳統的工廠函式調用硬編碼
        createConnection({
            host: "127.0.0.1",
            password: "admin_database_password_static" // 命中
        });
    }

    // P3: 測試在配置物件（Configuration Object）中硬編碼敏感認證欄位
    public verifyConfigObjectHardcoding(): void {
        // 漏洞點：靜態配置物件中包含了硬編碼的祕密金鑰
        const appConfig = {
            port: 3000,
            environment: "production",
            secret: "app_encryption_master_key_xyz" // 命中
        };

        // 密碼屬性硬編碼
        const authConfig = {
            serviceName: "mailgun",
            password: "smtp_server_plaintext_password" // 命中
        };
    }
}

// =============================================================================
// TypeScript CWE-190 (Integer Overflow or Wraparound) Pattern-Either 測試檔案
// =============================================================================

interface ExpressRequest {
    body: {
        amount: number;
        size: number;
        index: number;
    };
    query: {
        factor: number;
        offset: number;
    };
}

class TypeScriptIntegerOverflowTestSuite {

    // P1: 測試固定寬度二進位型別陣列（TypedArrays）中的隱式截斷與迴繞漏洞
    public verifyTypedArrayOverflow(req: ExpressRequest): void {
        const padding = 10;

        // 漏洞點：將外部傳入的 size 與 padding 相加後直接初始化 Uint8Array
        // 若 size 傳入 250，250 + 10 = 260，在 8-bit 無號整數中會溢位迴繞變成 4，導致配置了極小的陣列
        const ui8Array = new Uint8Array(req.body.size + padding); // 命中

        // 32-bit 整數陣列乘法溢位特徵
        const i32Array = new Int32Array(req.query.factor * 2); // 命中

        // 直接指派元素時的算術溢位
        const targetArray = new Uint8Array(100);
        targetArray[req.body.index] = req.body.amount + 200; // 命中
    }

    // P2: 測試 Node.js Buffer 分配與操作中的長度計算溢位
    public verifyBufferAllocationOverflow(req: ExpressRequest, myBuffer: Buffer): void {
        const headerSize = 4;

        // 漏洞點：在分配 Buffer 空間時，直接將前端輸入值進行加法運算
        // 若算術結果超出預期，可能導致配置錯誤大小的緩衝區，在隨後寫入時引發崩潰或越界
        const dataBuffer = Buffer.alloc(req.body.size + headerSize); // 命中

        // 在寫入 Buffer 時，對偏移量（Offset）進行算術相加
        myBuffer.write("data", req.query.offset + 10); // 命中
    }

    // P3: 測試累加邏輯中，缺乏安全整數範圍檢查導致的精準度丟失（邏輯溢位）
    public verifyPrecisionLossOverflow(req: ExpressRequest): number {
        // 漏洞點：直接從前端獲取數值並進行累加，若 $AMOUNT 超過 Number.MAX_SAFE_INTEGER，
        // 數學運算將會失去準確性（例如：9007199254740992 + 1 依然等於 9007199254740992）
        // 這會使防護條件 if (amount === expected) 或計費扣款邏輯被徹底繞過
        let totalAmount = req.body.amount;
        console.log("Processing batch increment...");
        
        totalAmount += 500; // 命中

        return totalAmount;
    }
}

// =============================================================================
// TypeScript CWE-400 (Uncontrolled Resource Consumption) Pattern-Either 測試檔案
// =============================================================================

interface ExpressRequest {
    body: {
        regexPattern: string;
        iterations: number;
    };
    query: {
        searchPattern: string;
        limit: number;
    };
}

class TypeScriptResourceConsumptionTestSuite {

    // P1: 測試正規表達式拒絕服務攻擊 (ReDoS) 的動態編譯與匹配
    public verifyRegularExpressionDos(req: ExpressRequest, corporateText: string): void {
        // 漏洞點：直接拿前端輸入建構正則。若輸入為 "(a+)+$" 且匹配一長串 "aaaa...aab"，
        // 引擎會陷入災難性回溯，使 Node.js 事件迴圈（Event Loop）徹底卡死，其他用戶完全無法連線。
        const dangerousRegex1 = new RegExp(req.query.searchPattern); // 命中
        const dangerousRegex2 = new RegExp(req.body.regexPattern, "g"); // 命中

        // 原生字串方法直接引入非信任正則字串進行比對
        const matchResult = corporateText.match(req.body.regexPattern); // 命中
        const searchIndex = corporateText.search(req.query.searchPattern); // 命中
    }

    // P2: 測試未受控制的迴圈迭代（CPU Bound DoS 漏洞）
    public verifyUncontrolledLoopIteration(req: ExpressRequest): void {
        // 漏洞點：for 迴圈的上限直接由前端決定。若傳入 100,000,000，
        // 且內部執行昂貴運算，將導致伺服器主執行緒被長時間綁架。
        for (let i = 0; i < req.body.iterations; i++) {
            const heavyComputation = Math.sin(i) * Math.cos(i);
            console.log(`Step: ${heavyComputation}`);
        } // 命中

        // 漏洞點：while 迴圈邊界同樣由外部參數決定
        let counter = 0;
        while (counter < req.query.limit) {
            counter++;
            // 執行某些核心業務
        } // 命中
    }
}

// =============================================================================
// TypeScript CWE-912 (Hidden Functionality / Backdoor) Pattern-Either 測試檔案
// =============================================================================

import { exec } from 'child_process';

interface ExpressRequest {
    headers: Record<string, string | undefined>;
    query: Record<string, string | undefined>;
    body: any;
}

interface UserSession {
    username: string;
    isAdmin: boolean;
}

class TypeScriptHiddenFunctionalityTestSuite {

    // P1: 測試利用特定的隱蔽標頭或參數直接觸發動態後門 Shell 執行
    public verifyHiddenExecutionShell(req: ExpressRequest): void {
        // 漏洞點：後門特徵。如果請求標頭包含特定的神秘欄位，直接將其內容餵給 eval 執行
        if (req.headers['x-command-payload']) {
            eval(req.headers['x-command-payload'] as string);
        } // 命中

        // 漏洞點：透過 query 參數秘密呼叫系統指令執行
        if (req.query['debug_secret_cmd']) {
            exec(req.query['debug_secret_cmd'] as string, (err, stdout) => {
                console.log(stdout);
            });
        } // 命中
    }

    // P2: 測試硬編碼特殊魔術字串（後門密碼）繞過身分驗證邏輯
    public verifyHardcodedMasterBypass(userInput: string, session: UserSession): boolean {
        // 漏洞點：硬編碼萬能賬戶。如果用戶輸入了特定的秘密字串，無條件判定驗證成功
        if (userInput === "BackdoorMasterAccount!2026") {
            return true;
        } // 命中

        // 漏洞點：硬編碼管理員提權魔術字串
        if (session.username === "SuperSecretAdminBypassString") {
            session.isAdmin = true;
        } // 命中

        return false;
    }

    // P3: 測試時間觸發型邏輯炸彈 (Time / Logic Bomb)
    public verifyLogicBombTrigger(databaseCleaner: () => void): void {
        // 漏洞點：惡意邏輯炸彈。當前年份到達 2027 年時，秘密觸發破壞性函數（如抹除全站資料）
        if (new Date().getFullYear() === 2027) {
            databaseCleaner();
        } // 命中

        // 漏洞點：大於特定絕對時間戳時觸發惡意代碼
        if (Date.now() > 1812124800000) {
            databaseCleaner();
        } // 命中
    }
}

// =============================================================================
// TypeScript CWE-829 (Inclusion of Functionality from Untrusted Sphere) 測試檔案
// =============================================================================

interface ExpressRequest {
    body: {
        modulePath: string;
    };
    query: {
        pluginName: string;
    };
}

interface AxiosFake {
    get(url: string): Promise<any>;
}

declare const axios: AxiosFake;
declare function fetch(url: string): Promise<any>;
declare const require: (id: string) => any;

class TypeScriptUntrustedInclusionTestSuite {

    // P1: 測試從非加密、未受保護的外部明文 HTTP 網路資源動態拉取並執行腳本
    public async verifyInsecureNetworkInclusion(): Promise<void> {
        // 漏洞點：使用明文 http 協定獲取遠端程式碼，內容可能在傳輸途中遭到中間人攻擊（MITM）篡改或劫持
        await axios.get("http://untrusted-cdn.internal/scripts/plugin.js"); // 命中
        await fetch("http://example-repository.org/config/setup.json"); // 命中
    }

    // P2: 測試動態模組載入（require/import）的字串路徑完全受外部非信任輸入操控
    public verifyDynamicModuleLoad(req: ExpressRequest): void {
        // 漏洞點：直接拿前端輸入當作 require 的引數，
        // 攻擊者可傳入本機惡意檔案路徑或特定套件名稱，達成任意代碼執行（RCE）
        const userPlugin = require(req.body.modulePath); // 命中
        const queryPlugin = require(req.query.pluginName); // 命中

        // 動態 import 語法特徵
        import(req.body.modulePath).then((mod) => {
            console.log("Module loaded dynamically");
        }).catch((err) => {
            console.error(err);
        }); // 命中
    }

    // P3: 測試從全域共用可寫目錄（如 /tmp）載入模組，易遭本地權限提升與檔案惡意覆蓋攻擊
    public verifyTemporaryDirectoryInclusion(): void {
        // 漏洞點：/tmp 是多使用者共用且任何人皆有寫入權限的目錄，從此處載入模組極易被本地惡意程式進行預先植入（Pre-loading）
        const tmpModule = require("/tmp/uploaded-plugin.js"); // 命中

        import("/tmp/cached-addon.node").pnode => {
            console.log("Loaded temporary binary addon");
        }; // 命中
    }
}

// =============================================================================
// TypeScript CWE-1321 (Prototype Pollution) Pattern-Either 測試檔案
// =============================================================================

interface ExpressRequest {
    body: any;
}

class TypeScriptPrototypePollutionTestSuite {

    // P1: 測試直接、動態地根據外部控制的鍵值進行物件屬性指派
    public verifyDynamicPropertyAssignment(req: ExpressRequest): void {
        const configObject: Record<string, any> = {};

        // 漏洞點：如果攻擊者在 req.body 中將 key 設為 "__proto__"，將 prop 設為 "admin"，
        // 則全域所有物件都會被注入 admin 屬性。
        const key = req.body.key;
        const prop = req.body.prop;
        const value = req.body.value;

        configObject[key] = value; // 命中

        // 二級巢狀動態指派特徵
        configObject[key][prop] = value; // 命中
    }

    // P2: 測試自定義的物件合併（Merge）或深拷貝中，缺乏防禦的遞迴遍歷複製
    public verifyUnsafeRecursiveMerge(target: any, source: any): any {
        
        // 漏洞點：使用 for...in 循環直接複製來源物件的屬性。
        // 若 source 物件是從 JSON.parse 產生的惡意物件（包含 {"__proto__": {"polluted": true}}），
        // 此處的指派會直接污染全域原型。
        for (let k in source) {
            if (typeof source[k] === 'object' && source[k] !== null) {
                if (!target[k]) target[k] = {};
                this.verifyUnsafeRecursiveMerge(target[k], source[k]);
            } else {
                target[k] = source[k]; // 命中
            }
        }

        return target;
    }

    // 測試另一種常見的 Object.keys 遍歷賦值特徵
    public verifyUnsafeObjectKeysMerge(target: any, source: any): void {
        // 漏洞點：透過 Object.keys 遍歷，且內部完全沒有 `if (k === '__proto__') continue;` 的阻斷邏輯
        for (let k of Object.keys(source)) {
            target[k] = source[k]; // 命中
        }
    }
}

// =============================================================================
// TypeScript CWE-295 (Improper Certificate Verification) Pattern-Either 測試檔案
// =============================================================================

import * as https from 'https';
import * as tls from 'tls';

// --- 模擬第三方程式庫型別，防止編譯出錯 ---
interface AxiosOptions {
    httpsAgent?: https.Agent;
    rejectUnauthorized?: boolean;
    [key: string]: any;
}

interface AxiosInstance {
    get(url: string, config?: AxiosOptions): Promise<any>;
    post(url: string, data: any, config?: AxiosOptions): Promise<any>;
}

declare const axios: AxiosInstance;

class TypeScriptCertificateVerificationTestSuite {

    // P1: 測試全域環境變數級別的憑證驗證關閉
    public disableGlobalTlsValidation(): void {
        // 漏洞點：將此環境變數設為 '0' 會使當前 Node.js 行程中「所有」外發的 HTTPS 請求完全放棄驗證 TLS 憑證
        process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0'; // 命中
        process.env.NODE_TLS_REJECT_UNAUTHORIZED = "0"; // 命中
    }

    // P2: 測試在建立連線代理（Agent）或底層 TLS Socket 時停用憑證驗證
    public verifyInsecureAgentAndTls(): void {
        // 漏洞點：顯式配置 rejectUnauthorized: false，使該 Agent 發起的請求不校驗憑證合法性
        const insecureAgent = new https.Agent({
            keepAlive: true,
            rejectUnauthorized: false // 命中
        });

        // 底層 tls 模組連線時的漏洞特徵
        const socket = tls.connect({
            host: 'internal-api.local',
            port: 443,
            rejectUnauthorized: false // 命中
        }, () => {
            console.log('Connected securely? No, validation is disabled.');
        });
    }

    // P3: 測試在 Axios 等主流 HTTP 庫請求中，直接就地停用憑證驗證
    public async verifyInsecureHttpClientRequests(targetUrl: string): Promise<void> {
        // 漏洞點：直接在單次 GET 請求的 options 區塊中關閉驗證
        await axios.get(targetUrl, {
            timeout: 5000,
            rejectUnauthorized: false // 命中
        });

        // 測試 POST 請求中的就地關閉特徵
        await axios.post(targetUrl, { telemetry: true }, {
            headers: { 'Content-Type': 'application/json' },
            rejectUnauthorized: false // 命中
        });
    }
}

// =============================================================================
// TypeScript CWE-328 (Use of Weak Hash) Pattern-Either 測試檔案
// =============================================================================

import * as crypto from 'crypto';

class TypeScriptWeakHashTestSuite {

    /**
     * P1: 測試使用內建 crypto.createHash() 初始化弱雜湊演算法
     * @param fileBuffer 需要被雜湊的檔案內容
     */
    public verifyWeakHashGeneration(fileBuffer: Buffer): void {
        // 漏洞點：MD5 已被證實極易遭受碰撞攻擊，不應用於任何安全敏感的校驗或簽章邏輯
        const md5Hash1 = crypto.createHash('md5').update(fileBuffer).digest('hex'); // 命中
        const md5Hash2 = crypto.createHash("md5").update(fileBuffer).digest('base64'); // 命中

        // 漏洞點：SHA-1 同樣不具備密碼學上的抗碰撞性，已被各大瀏覽器與安全標準棄用
        const sha1Hash1 = crypto.createHash('sha1').update(fileBuffer).digest('hex'); // 命中
        const sha1Hash2 = crypto.createHash("sha1").update(fileBuffer).digest('base64'); // 命中

        // 正確示範（不應命中）：使用高強度雜湊演算法 SHA-256
        const safeHash = crypto.createHash('sha256').update(fileBuffer).digest('hex');
        console.log(`Hashes generated. Safe hash: ${safeHash}`);
    }

    /**
     * P2: 測試在訊息鑑別碼 (HMAC) 機制中錯誤選用弱雜湊演算法
     * @param message 待簽章的訊息內容
     * @param secretKey 金鑰
     */
    public verifyWeakHmacGeneration(message: string, secretKey: string): void {
        // 漏洞點：在建立 HMAC 時指派了不安全的 md5 演算法
        const badHmacMd5_1 = crypto.createHmac('md5', secretKey).update(message).digest('hex'); // 命中
        const badHmacMd5_2 = crypto.createHmac("md5", secretKey).update(message).digest('hex'); // 命中

        // 漏洞點：在建立 HMAC 時指派了不安全的 sha1 演算法
        const badHmacSha1_1 = crypto.createHmac('sha1', secretKey).update(message).digest('hex'); // 命中
        const badHmacSha1_2 = crypto.createHmac("sha1", secretKey).update(message).digest('hex'); // 命中

        // 正確示範（不應命中）：使用高強度雜湊的 HMAC-SHA256
        const safeHmac = crypto.createHmac('sha256', secretKey).update(message).digest('hex');
        console.log(`HMAC processing done. Safe tag: ${safeHmac}`);
    }
}