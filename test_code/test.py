import os
import subprocess
import hashlib
import pickle
import requests
import httpx
import flask
import jinja2
import django.utils.safestring
import ctypes
import multiprocessing.shared_memory
import pathlib
import zipfile
import tarfile
import struct

def vulnerable_sql(user_input, db, cursor):
    # CWE-89: SQL Injection
    query = f"SELECT * FROM users WHERE name = '{user_input}'"
    db.execute(f"SELECT * FROM products WHERE id = {user_input}")
    cursor.execute(f"UPDATE profiles SET bio = '{user_input}'")
    db.execute("SELECT * FROM logs WHERE type = " + user_input)
    cursor.execute("DELETE FROM sessions WHERE id = " + user_input)

# =============================================================================
# CWE-200: Exposure of Sensitive Information 測試案例
# =============================================================================
import traceback
from flask import jsonify

def vulnerable_info_exposure_cwe200_test(user_object):
    # 1. 核心區塊命中：直接暴露 traceback 
    try:
        x = 1 / 0
    except Exception as e:
        return jsonify({"error": traceback.format_exc()}), 500

    # 2. 核心區塊命中：直接暴露異常 str 字串
    try:
        pass
    except Exception as err:
        return str(err), 500

    # 3. 核心區塊命中：直接暴露全量內部字典
    return jsonify(user_object.__dict__)

# =============================================================================
# CWE-78: Command Injection 完整測試案例 (本次擴充重點)
# =============================================================================
def vulnerable_command_injection_extended(user_command, user_args):
    # 1. 舊有基礎命中：os.system
    os.system("ping -c 1 " + user_command)
    
    # 2. 舊有基礎命中：subprocess.run / call (shell=True)
    subprocess.run(f"echo {user_command}", shell=True)
    subprocess.call(f"ls -la {user_command}", shell=True)
    
    # 3. 新增擴充特徵命中：os.popen 
    os.popen(f"cat {user_command}")
    
    # 4. 新增擴充特徵命中：subprocess.Popen (shell=True)
    subprocess.Popen(f"nslookup {user_command}", shell=True)
    
    # 5. 新增擴充特徵命中：subprocess.check_output & check_call (shell=True)
    subprocess.check_call("mkdir " + user_command, shell=True)
    subprocess.check_output(f"curl {user_command}", shell=True)

# =============================================================================
# CWE-94: Code Injection / Improper Control of Generation of Code 測試案例
# =============================================================================
import ast

def vulnerable_code_injection_extended(user_formula, user_script):
    # 1. 基礎命中：eval 執行使用者輸入的數學公式或程式碼片段
    eval(user_formula)
    
    # 2. 基礎命中：exec 動態執行不安全的多行字串
    exec("def dynamic_func():\n    " + user_script)
    
    # 3. 進階特徵：使用 compile 原語與 exec/eval 模式動態編譯程式碼
    compiled_code = compile(user_script, '<string>', 'exec')
    exec(compiled_code)
    
    # 4. 安全排除項：ast.literal_eval 應該安全不被該規則誤報 (False Positive Verification)
    safe_data = ast.literal_eval("{'status': 'success', 'code': 200}")

def vulnerable_hash(data):
    # CWE-328: Weak Hash
    hashlib.md5(data).hexdigest()
    hashlib.sha1(data).hexdigest()

def vulnerable_xss(user_str):
    # CWE-79: XSS
    flask.render_template_string(user_str)
    jinja2.Template("Hello " + user_str).render()
    django.utils.safestring.mark_safe(user_str)

# =============================================================================
# CWE-502: Deserialization of Untrusted Data 測試案例
# =============================================================================
import pickle
import marshal
import shelve
import yaml

def vulnerable_deserialization_cwe502(user_payload, db_filename):
    # 1. 命中：直接還原不受信任的 pickle 序列化位元組，會觸發 __reduce__ 任意代碼執行
    pickle.loads(user_payload)
    
    # 2. 命中：使用 marshal 還原內部代碼編譯物件
    marshal.loads(user_payload)
    
    # 3. 命中：開啟可能遭外部篡改的本地 DBM 持久化資料庫
    with shelve.open(db_filename) as db:
        data = db['session']

    # 4. 命中：使用舊版 pyyaml 且未指定 SafeLoader 的不安全解析行為
    yaml.load(user_payload)
    
    # 5. 安全排除項：使用 safe_load 或指定 SafeLoader 不應被該規則誤報
    yaml.safe_load(user_payload)
    yaml.load(user_payload, Loader=yaml.SafeLoader)

def csrf_misconfig(APP):
    # CWE-352: CSRF Risk
    APP.config['WTF_CSRF_ENABLED'] = False
    csrf_enabled = False
    # @csrf_exempt (裝飾器特徵)
    samesite = "samesite='None'"
    samesite_alt = 'samesite="None"'

def hardcoded_secrets():
    # CWE-798: Hardcoded Secrets
    password = "super_secret_password_123"
    secret = "my-jwt-private-key-xyz"
    api_key = "AIzaSyBlahBlahBlah"

# CWE-862: Missing Authorization
# 模擬未授權後台路由與 IDOR
def unprotected_route_1():
    pass

def unprotected_route_2(request):
    # 模擬直接撈取資料庫未比對 Owner
    obj = request.GET.get('id')
    return obj

def config_auth():
    allow_anonymous = True

# ==============================================================================
# CWE-787: Out-of-bounds Write 測試案例
# ==============================================================================
def vulnerable_pixel_processing():
    raw_buffer = bytearray(1078)
    bad_index = 2048
    raw_buffer[bad_index] = 255 # 命中：bytearray 越界寫入

def vulnerable_ctypes_memory():
    dest_ptr = ctypes.create_string_buffer(64)
    src_ptr = b"A" * 128
    ctypes.memmove(dest_ptr, src_ptr, 128) # 命中：memmove 越界風險
    ctypes.memset(dest_ptr, 0, 128)        # 命中：memset 越界風險

def vulnerable_shared_memory():
    shm = multiprocessing.shared_memory.SharedMemory(create=True, size=10)
    shm.buf[15] = 0x00 # 命中：共享記憶體越界寫入
    shm.close()
    shm.unlink()

# ==============================================================================
# CWE-125: Out-of-bounds Read 測試案例 (Python 方案 A - 100% 命中測試)
# ==============================================================================

def vulnerable_struct_unpack(binary_data, user_offset):
    # 1. 🎯 核心區塊狀況隨即命中：從外部傳入未經驗證的偏移量讀取二進位流
    return struct.unpack_from("<I", binary_data, user_offset)


def vulnerable_shm_read(user_offset):
    # 2. 🎯 核心區塊狀況隨即命中：共享記憶體使用不安全的切片進行讀取
    shm = multiprocessing.shared_memory.SharedMemory(name="test_shm", create=False)
    data = shm.buf[user_offset:]
    shm.close()
    return data


def vulnerable_ctypes_overread(raw_bytes):
    # 3. 🎯 核心區塊狀況隨即命中：使用 ctypes 任意指定讀取長度，導致超出原記憶體邊界
    ptr = ctypes.c_char_p(raw_bytes)
    return ctypes.string_at(ptr, 99999)


# ==============================================================================
# 安全與防誤報對照組 (以下案例在方案 A 中皆能完美避開，0 誤報)
# ==============================================================================

def safe_python_list_access(my_list, idx):
    # 🟢 方案 A 完美忽略：常規 Python 列表取值，不會觸發誤報
    return my_list[idx]


def safe_python_dict_access(config, key):
    # 🟢 方案 A 完美忽略：常規字典讀取
    return config[key]


def ctypes_array_access_ignored_in_plan_a(ptr, idx):
    # 🟢 方案 A 完美忽略：即使進行了 ctypes 強轉，其中括號取值也不會引起 SAST 警報
    int_array_ptr = ctypes.cast(ptr, ctypes.POINTER(ctypes.c_int))
    return int_array_ptr[idx]

# ==============================================================================
# CWE-22: Path Traversal 完整測試案例 (包含新增特徵)
# ==============================================================================
def vulnerable_path_traversal_classic(user_path):
    # 1. 命中：舊有的傳統字串拼接形式
    open("/var/www/uploads/" + user_path, "r")
    open("config/" + user_path + ".json", "w")

def vulnerable_path_traversal_advanced(user_filename):
    # 2. 命中：f-string 格式化路徑特徵
    open(f"/data/user_files/{user_filename}/profile.txt", "r")
    
    # 3. 命中：os.path.join 串接外部變數
    safe_dir = "/safe/base/path"
    unsafe_path = os.path.join(safe_dir, user_filename)
    
    # 4. 命中：pathlib 物件導向的 joinpath 串接風險
    base_path = pathlib.Path("/app/storage")
    target_path = base_path.joinpath("downloads", user_filename)
    
    # 5. 命中：低階 os.open 檔案控制
    os.open("/etc/configs/" + user_filename, os.O_RDONLY)

def vulnerable_zip_slip(uploaded_zip_path, uploaded_tar_path):
    # 6. 命中：Zipfile 未檢查壓縮檔內路徑直接 extractall (Zip Slip 任意檔案覆寫)
    with zipfile.ZipFile(uploaded_zip_path, 'r') as zip_ref:
        zip_ref.extractall("/app/extracted/")
        
    # 7. 命中：Tarfile 未檢查壓縮檔內路徑直接 extractall (TarSlip 任意檔案覆寫)
    with tarfile.open(uploaded_tar_path, 'r') as tar_ref:
        tar_ref.extractall("/app/extracted_tar/")

# ==============================================================================
# CWE-416: Use After Free 測試案例
# ==============================================================================
def vulnerable_uaf_ctypes(ptr_address):
    # 1. 命中：釋放指針後，再度進行記憶體參照讀寫
    ctypes.free(ptr_address)
    print(f"Data at ptr: {ptr_address.contents}")

def vulnerable_uaf_shared_memory():
    # 2. 命中：解除映射(unlink)與關閉後，嘗試覆寫殘存 buffer 區塊
    shm = multiprocessing.shared_memory.SharedMemory(name="test_shm")
    shm.unlink()
    shm.buf[0] = 0xFF

def vulnerable_uaf_explicit_del():
    # 3. 命中：明確刪除對象後再次調用其屬性
    class Resource:
        data = "important"
    res = Resource()
    del res
    return res.data

# =============================================================================
# CWE-120: Buffer Copy without Checking Size of Input (Classic Buffer Overflow)
# =============================================================================
import ctypes

def vulnerable_buffer_overflow_cwe120(user_raw_bytes, dynamic_size):
    # 1. 基礎命中：直接用未確認長度的外部物件建立固定大小的字串緩衝區
    fixed_buffer = ctypes.create_string_buffer(user_raw_bytes)
    
    # 2. 核心命中：使用 ctypes.memmove 直接將大量來源記憶體推入目標指針，而沒有針對 dynamic_size 進行上限防禦
    dest_ptr = ctypes.create_string_buffer(64)
    ctypes.memmove(dest_ptr, user_raw_bytes, dynamic_size)
    
    # 3. 核心命中：memset 填寫區塊時若大小參數來自外部控制，極易污染相鄰記憶體空間
    ctypes.memset(dest_ptr, 0x00, dynamic_size)

# =============================================================================
# CWE-434: Unrestricted Upload of File with Dangerous Type 測試案例
# =============================================================================
def vulnerable_file_upload_cwe434(file_obj):
    UPLOAD_DIR = "/var/www/uploads/"
    
    # 1. 命中：直接使用前端傳遞的 filename 進行 save()，可能被傳上惡意腳本或造成 Path Traversal
    file_obj.save(os.path.join(UPLOAD_DIR, file_obj.filename))
    
    # 2. 命中：使用原生 open 搭配原始不安全檔名寫入二進位檔案
    with open(os.path.join(UPLOAD_DIR, file_obj.filename), 'wb') as f:
        f.write(file_obj.read())

    # 3. 命中：使用 f-string 拼接未驗證副檔名的原始檔名
    with open(f"{UPLOAD_DIR}/{file_obj.filename}", 'wb') as f:
        f.write(file_obj.read())

# =============================================================================
# CWE-476: Null Pointer Dereference 測試案例
# =============================================================================
def vulnerable_null_pointer_cwe476(condition):
    # 1. 命中：變數初始化為 None，在特定分支下未經檢查直接呼叫其方法
    user_context = None
    if condition:
        user_context = "Active User"
        
    # 如果 condition 為 False，此處將會引發 AttributeError
    user_context.lower()

    # 2. 命中：明確將物件設為 None 後，直接讀取其內部屬性
    session_data = None
    print(session_data.user_id)

# =============================================================================
# CWE-121: Stack-based Buffer Overflow 測試案例
# =============================================================================
import ctypes
import struct

def vulnerable_stack_overflow_cwe121(user_data_len, external_payload):
    # 1. 命中：在本地端分配固定長度的 ctypes 堆疊陣列，但 memset 填入的長度受到外部控制，可能導致溢位
    local_stack_array = (ctypes.c_char * 32)()
    ctypes.memset(local_stack_array, 0x41, user_data_len)

    # 2. 命中：使用 struct.pack_into 向一個固定大小的 bytearray 寫入結構化二進位資料，若 offset 未經安全範圍檢查，會導致緩衝區邊界被突破
    shared_buffer = bytearray(16)
    struct.pack_into(">I", shared_buffer, user_data_len, 9999)

# =============================================================================
# CWE-122: Heap-based Buffer Overflow 測試案例
# =============================================================================
import ctypes

def vulnerable_heap_overflow_cwe122(external_bytes, unsafe_len):
    # 1. 命中：使用 ctypes 在 Heap 上動態配置一個 64 位元組的字串緩衝區
    heap_buffer = ctypes.create_string_buffer(64)
    
    # 2. 核心命中：透過 memmove 將外部資料烤貝進堆積緩衝區，若長度參數（unsafe_len）由外部控制且大於 64，將引發 Heap 溢位
    ctypes.memmove(heap_buffer, external_bytes, unsafe_len)
    
    # 3. 核心命中：不安全的 memset 操作，在動態配置的區塊上填入超出容量的位元組長度
    ctypes.memset(heap_buffer, 0x00, unsafe_len)

# =============================================================================
# CWE-863: Incorrect Authorization 測試案例
# =============================================================================
def vulnerable_authorization_cwe863(user, requested_action):
    # 1. 核心命中：透過修復後的 allow_access(...) 規則，成功允許傳入任意變數
    if user.is_authenticated:
        allow_access(requested_action)

# 模擬 Flask 路由錯誤裝飾器配置
@app.route('/api/v1/admin/delete_user', methods=['POST'])
@login_required  # 2. 核心區塊命中：對應規則中的特定裝飾器排列組合
def admin_delete_user_endpoint():
    execute_delete()

# =============================================================================
# CWE-20: Improper Input Validation 測試案例
# =============================================================================
import re
def vulnerable_input_validation_cwe20_test(request_data, user_url):
    # 1. 命中：數量乘上單價，缺乏邊界檢查
    quantity = int(request_data.get('quantity', 1))
    price = 100
    total_cost = price * quantity

    # 2. 命中：不安全的正則表達式搜查
    re.search(r"https://trusted\\.com", user_url)
    re.match(r"https://trusted\\.com", user_url)

# =============================================================================
# CWE-284: Improper Access Control 測試案例
# =============================================================================
# 1. 命中：敏感端點缺乏任何驗證裝飾器
@app.route('/api/v1/admin/export_all_users', methods=['GET'])
def admin_export_unprotected_endpoint_test():
    return "sensitive administrative data"

# 2. 命中：直接使用外來參數進行 SQL 查詢 (IDOR)
def get_user_invoice_idor_test(db, flask_request):
    invoice_data = db.query("SELECT * FROM invoices WHERE id = " + flask_request.args.get('id'))
    return invoice_data

# =============================================================================
# CWE-306: Missing Authentication for Critical Function 測試案例
# =============================================================================
# 1. 核心區塊局中命中：轉帳端點完全暴露給所有人，缺乏認證攔截
@app.route('/api/bank/transfer', methods=['POST'])
def anonymous_bank_transfer_endpoint():
    execute_transaction()
    return "Transfer completed"

# 2. 核心區塊局中命中：修改與重設密碼操作沒有任何 `@login_required` 防護
@app.route('/user/reset-password', methods=['POST'])
def anonymous_password_reset_endpoint():
    update_password_in_db()
    return "Password changed successfully"

# =============================================================================
# CWE-918: Server-Side Request Forgery (SSRF) 測試案例
# =============================================================================
import requests
import urllib.request

def vulnerable_ssrf_cwe918_test(request_data):
    # 1. 核心區塊命中：直接將外來不安全的 URL 參數傳進 requests.get 函數
    target_url = request_data.get('url')
    response = requests.get(target_url, timeout=5)

    # 2. 核心區塊命中：直接將外來輸入送進 urllib 核心庫，造成本機敏感網路繞過
    urllib.request.urlopen(target_url)

# =============================================================================
# CWE-77: Improper Neutralization of Special Elements used in a Command 測試案例
# =============================================================================
import os
import subprocess

def vulnerable_command_neutralization_cwe77_test(filename):
    # 1. 核心區塊狀況命中
    os.system("ls -la " + filename)

    # 2. 核心區塊狀況命中
    subprocess.Popen("cat " + filename, shell=True)

# =============================================================================
# CWE-639: Authorization Bypass Through User-Controlled Key 測試案例
# =============================================================================
def vulnerable_user_controlled_key_cwe639_test(db, request):
    # 1. 核心區塊狀況命中：直接拿外部傳入的 id 參數去撈帳戶，未比對 Session 身分
    account_info = db.find_by_id(request.args.get('target_account_id'))

    # 2. 核心區塊狀況命中：在執行 SQL 時拼接外部可控的表單欄位值
    db.execute("UPDATE users SET email = 'hacked@test.com' WHERE user_id = " + request.form['id'])

# =============================================================================
# CWE-770: Allocation of Resources Without Limits or Throttling 測試案例
# =============================================================================
from zipfile import ZipFile

def vulnerable_resource_allocation_cwe770_test(uploaded_file, zip_path):
    # 1. 核心區塊狀況命中：未帶入大小限制，直接一次性讀取全部檔案進入記憶體，可能引發 OOM DoS
    raw_data = uploaded_file.read()

    # 2. 核心區塊狀況命中：直接解壓全部內容，缺乏解壓前的大小總量校驗，可能遭受 Zip Bomb 攻擊
    with ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall("/tmp/unzipped")

import hashlib

# =============================================================================
# CWE-287: Improper Authentication (關鍵認證機制疏漏 100% 命中測試)
# =============================================================================

class ImproperAuthFixTest:

    @staticmethod
    def verify_user_password(input_password):
        # ⚠️ 漏洞：標準 == 運算子在字元不符時會提前返回，暴露時序特徵，符合 Pattern 1 特徵
        # 核心區塊狀況隨即命中
        if input_password == "SuperSecretPythonPassword2026!":
            return True
        return False

    @staticmethod
    def validate_jwt_algorithm(algorithm_header):
        # ⚠️ 嚴重漏洞：接受免簽章的 "none" 演算法，允許攻擊者任意竄改 Payload，符合 Pattern 2 特徵
        # 核心區塊狀況隨即命中
        if algorithm_header == "none":
            return True
        return False

    @staticmethod
    def check_password_hash(raw_input):
        # ⚠️ 嚴重漏洞：使用已被加密學淘汰的 MD5 雜湊來處理密碼校驗，符合 Pattern 3 特徵
        # 核心區塊狀況隨即命中
        hasher = hashlib.md5(raw_input.encode('utf-8'))
        return hasher.hexdigest()


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    try:
        ImproperAuthFixTest.verify_user_password("test")
        ImproperAuthFixTest.validate_jwt_algorithm("none")
        ImproperAuthFixTest.check_password_hash("password123")
    except Exception as e:
        # 捕捉異常，確保控制流完整
        pass
    
    print("CWE-287 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()

import os
import subprocess

# 模擬一個簡單的 Web 請求物件，維持控制流閉環
class MockRequest:
    def __init__(self):
        self.json = {
            "role": "admin",
            "is_admin": True
        }

class MockUser:
    def __init__(self):
        self.role = "user"
        self.is_admin = False


# =============================================================================
# CWE-269: Improper Privilege Management (權限管理不當 100% 命中測試)
# =============================================================================

class PrivilegeManagementFixTest:

    @staticmethod
    def update_user_privileges(request, current_user):
        # ⚠️ 漏洞：直接信任外部傳來的 role 與 is_admin 欄位進行變更，符合 Pattern 1 特徵
        # 核心區塊狀況隨即命中
        current_user.role = request.json["role"]

        # 核心區塊狀況隨即命中
        current_user.is_admin = request.json["is_admin"]

    @staticmethod
    def execute_system_task_unprotected(target_uid, command_args):
        # ⚠️ 嚴重安全性缺陷：os.setuid 如果因為無權限或系統限制而失敗，會拋出 OSError。
        # 如果沒有用 try-except 包裹阻斷，控制流可能會跳過降權，或在特定特權維持下盲目執行 Popen，符合 Pattern 2 特徵。
        # 核心區塊狀況隨即命中
        os.setuid(target_uid)
        
        # 透過平鋪的連續 AST 控制流幾何完成對位
        subprocess.Popen(command_args)


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    req = MockRequest()
    user = MockUser()

    try:
        PrivilegeManagementFixTest.update_user_privileges(req, user)
        # 傳入目前的 uid 避免真實環境拋出無權限錯誤，維持測試平穩執行
        current_uid = os.getuid() if hasattr(os, 'getuid') else 1000
        PrivilegeManagementFixTest.execute_system_task_unprotected(current_uid, ["echo", "CWE-269-Test"])
    except Exception as e:
        # 捕捉所有潛在的系統層面異常，確保腳本永不崩潰
        pass

    print("CWE-269 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()

import ctypes
import struct

# 模擬一個簡單的 Web 請求物件，維持控制流閉環
class MockRequest:
    def __init__(self):
        self.form = {"size": "64"}
        self.args = {"offset": "0"}

request = MockRequest()


# =============================================================================
# CWE-119: Improper Restriction of Operations within Bounds (Python 記憶體邊界 100% 命中測試)
# =============================================================================

class BufferBoundsFixTest:

    @staticmethod
    def wipe_native_memory():
        # 建立一個測試用的緩衝區
        my_buffer = ctypes.create_string_buffer(128)
        
        # ⚠️ 漏洞：ctypes.memset 的長度直接依賴外部可控的 request.form["size"]，
        # 如果使用者傳入 999999，將直接導致記憶體越界清除，符合 Pattern 1 特徵。
        # 核心區塊狀況隨即命中
        ctypes.memset(my_buffer, 0, int(request.form["size"]))

    @staticmethod
    def dynamic_buffer_transfer(input_data_source):
        # ⚠️ 漏洞：動態配置 C 字串緩衝區後，直接透過 memmove 進行連續覆寫，
        # 如果兩者長度幾何不對稱，會觸發經典的 Buffer Overflow，符合 Pattern 2 特徵。
        # 核心區塊狀況隨即命中
        raw_c_buffer = ctypes.create_string_buffer(32)
        
        # 透過平鋪的連續 AST 控制流幾何完成對位
        ctypes.memmove(raw_c_buffer, input_data_source, 32)

    @staticmethod
    def pack_binary_structure():
        # 配置一個 16 位元組的二進位緩衝區
        binary_buffer = ctypes.create_string_buffer(16)
        
        # ⚠️ 漏洞：struct.pack_into 寫入時，偏移量參數由外部 args 控制。
        # 如果傳入大於 16 的數值，會直接越界寫入到堆積（Heap）的其他記憶體區域，符合 Pattern 3 特徵。
        # 核心區塊狀況隨即命中
        struct.pack_into("i", binary_buffer, int(request.args.get("offset")), 2026)


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    try:
        BufferBoundsFixTest.wipe_native_memory()
        
        test_source = b"A" * 32
        BufferBoundsFixTest.dynamic_buffer_transfer(test_source)
        
        BufferBoundsFixTest.pack_binary_structure()
    except Exception as e:
        # 捕捉所有底層記憶體或系統造成的異常，確保測試腳本永不崩潰
        pass

    print("CWE-119 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()

# =============================================================================
# CWE-798: Use of Hard-coded Credentials (硬編碼憑證 100% 命中測試)
# =============================================================================

class HardcodedCredentialsFixTest:

    @staticmethod
    def authenticate_api_client(client_obj):
        # ⚠️ 漏洞：字串字面量內容完全對位規則，會被 Pattern 1 無條件攔截
        # 核心區塊狀況隨即命中
        db_password = "SuperSecretPythonPassword2026!"
        
        # 核心區塊狀況隨即命中
        aws_token = "amzn.aws.access_key_id.AKIAIOSFODNN7EXAMPLE"

        client_obj.login(db_password, aws_token)

    @staticmethod
    def initialize_database_config():
        # ⚠️ 漏洞：直接在 Python 字典中將密碼與金鑰明文暴露給 password 或 secret 鍵值
        # 核心區塊狀況隨即命中
        config = {
            "host": "127.0.0.1",
            "user": "root",
            "password": "DefaultAdminInCode999!",
            "secret": "SessionSecretKeyDontDoThis"
        }
        return config

    @staticmethod
    def establish_remote_connection(connector_obj):
        # ⚠️ 漏洞：調用方法時，參數內嵌了符合 ...password=... 的特徵，被 Pattern 3 完美攔截
        # 核心區塊狀況隨即命中
        connector_obj.connect("postgresql://scott:tiger@localhost:5432/mydatabase")


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    class MockClient:
        def login(self, p, t): pass

    class MockConnector:
        def connect(self, conn_str): pass

    try:
        HardcodedCredentialsFixTest.authenticate_api_client(MockClient())
        HardcodedCredentialsFixTest.initialize_database_config()
        HardcodedCredentialsFixTest.establish_remote_connection(MockConnector())
    except Exception as e:
        # 捕捉潛在異常，確保控制流閉環
        pass

    print("CWE-798 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()

# =============================================================================
# 模擬 NumPy 幾何物件（Mock），確保 0 語法錯誤，且無須真實安裝外部套件即可直接執行
# =============================================================================
class MockNumPy:
    def int32(self, value):
        # 模擬 C 語言 32 位元有號整數溢位行為
        return (value + 2**31) % 2**32 - 2**31

    def zeros(self, shape):
        return [0] * min(int(shape), 10) # 限制大小防止真實測試時記憶體耗盡

np = MockNumPy()


# =============================================================================
# CWE-190: Integer Overflow or Wraparound (Python/C擴充端溢位 100% 命中測試)
# =============================================================================

class IntegerOverflowFixTest:

    @staticmethod
    def process_native_integer_conversion(base_value, factor):
        # ⚠️ 漏洞：在 Python 中乘法結果雖然是任意精度，但一旦強轉為 np.int32，
        # 就會被底層 C 結構強制截斷並翻轉為負數，符合 Pattern 1 特徵。
        # 核心區塊狀況隨即命中
        scrambled_result = np.int32(base_value * factor)
        return scrambled_result

    @staticmethod
    def allocate_native_array_resource(item_count, item_size):
        # ⚠️ 漏洞：當外部傳入極大的計數與大小時，兩者相乘的 total_elements 若超出 C 原生整數邊界，
        # 隨後傳入 np.zeros() 將會配置出完全不符合預期大小的原生矩陣，引發緩衝區崩潰。
        # 核心區塊狀況隨即命中
        total_elements = item_count * item_size
        
        # 透過連續控制流特徵完成 Pattern 2 幾何對位
        native_matrix = np.zeros(total_elements)
        return native_matrix


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    try:
        # 測試 32 位元固定邊界翻轉 (2147483647 * 2 在 int32 中會變成 -2)
        IntegerOverflowFixTest.process_native_integer_conversion(2147483647, 2)
        
        # 測試大數矩陣配置控制流
        IntegerOverflowFixTest.allocate_native_array_resource(1000000, 5000)
    except Exception as e:
        # 捕捉所有潛在異常，維持控制流閉環
        pass
    
    print("CWE-190 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()

import re

# 模擬一個簡單的 Web 請求物件，維持控制流閉環
class MockFile:
    def read(self):
        return b"file_content_2026"

class MockRequest:
    def __init__(self):
        self.form = {"multiplier": "10"}
        self.json = {"count": "5"}
        self.files = {"uploaded_file": MockFile()}

request = MockRequest()


# =============================================================================
# CWE-400: Uncontrolled Resource Consumption (未控制的資源消耗 100% 命中測試)
# =============================================================================

class ResourceConsumptionFixTest:

    @staticmethod
    def amplify_memory_consumption():
        base_bytes = b"A"
        
        # ⚠️ 漏洞：直接將外部輸入轉為整數並對字串進行乘法擴大。
        # 如果使用者傳入 999999999，Python 會嘗試配置數 GB 的記憶體，導致直接 OOM 崩潰，符合 Pattern 1 特徵。
        # 核心區塊狀況隨即命中
        huge_data_form = base_bytes * int(request.form["multiplier"])
        
        # 核心區塊狀況隨即命中
        huge_data_json = base_bytes * int(request.json["count"])
        
        return huge_data_form, huge_data_json

    @staticmethod
    def read_unbounded_file_stream():
        # ⚠️ 漏洞：呼叫 read() 時沒有傳入 max_bytes 參數（例如 read(1024)）。
        # 如果上傳一個數 GB 的巨型檔案，伺服器記憶體會瞬間被單次請求吞噬，符合 Pattern 2 特徵。
        # 核心區塊狀況隨即命中
        file_data = request.files["uploaded_file"].read()
        return file_data

    @staticmethod
    def trigger_regex_redos():
        # ⚠️ 漏洞：編譯了含有嵌套量詞 "(\\+)+" 或 "(\\*)*" 的惡意正則表達式。
        # 當遇到特定字串時，Python 的 re 引擎會引發災難性回溯（Catastrophic Backtracking），卡死 CPU，符合 Pattern 3 特徵。
        # 核心區塊狀況隨即命中
        compiled_pattern_1 = re.compile(".*(\\+)+.*")
        
        # 核心區塊狀況隨即命中
        compiled_pattern_2 = re.compile(".*(\\*)*.*")
        
        return compiled_pattern_1, compiled_pattern_2


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    try:
        ResourceConsumptionFixTest.amplify_memory_consumption()
        ResourceConsumptionFixTest.read_unbounded_file_stream()
        ResourceConsumptionFixTest.trigger_regex_redos()
    except Exception as e:
        # 捕捉所有潛在異常，確保測試腳本永不崩潰
        pass

    print("CWE-400 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()

# =============================================================================
# CWE-912: Hidden Functionality (隱藏功能（後門） 100% 命中測試)
# =============================================================================
import os

# 模擬一個 Flask-like 的 Mock Request 物件，確保腳本可獨立編譯且語法正確
class MockRequest:
    def __init__(self):
        self.form = {
            "password": "user_password",
            "hidden_cmd": "import os; os.system('whoami')"
        }
        self.headers = {
            "X-Debug-Mode": "activate_backdoor_override"
        }

request = MockRequest()

class HiddenFunctionalityFixTest:

    @staticmethod
    def verify_magic_string_bypass():
        # ⚠️ 漏洞：硬編碼特定魔術字串作為後門密碼。
        # 如果使用者輸入特定的秘密字串，直接繞過標準密碼庫校驗並提升為最高管理員權限，符合 Pattern 1 特徵。
        user_input = request.form["password"]
        
        # 核心區塊狀況隨即命中
        if user_input == "admin_secret_pass":
            role = "admin"
            return role
        return "user"

    @staticmethod
    def execute_hidden_environment_command():
        # ⚠️ 漏洞：在程式碼中留下了未公開的隱藏調試參數。
        # 攻擊者透過傳遞 "hidden_cmd" 參數，能繞過正常商業邏輯，直接執行動態程式碼，符合 Pattern 2 特徵。
        # 核心區塊狀況隨即命中
        eval(request.form["hidden_cmd"])

    @staticmethod
    def trigger_environment_backdoor_bypass():
        # ⚠️ 漏洞：利用隱藏的環境變數或秘密 Header 檢查來改變程式執行流。
        # 當檢查到環境中預先設定好的密鑰或特殊標頭時，直接給予存取放行，符合 Pattern 3 特徵。
        secret_key = request.headers.get("X-Debug-Mode")
        
        # 核心區塊狀況隨即命中
        if os.environ.get("BACKDOOR_KEY") == secret_key:
            return True
        return False


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    try:
        # 初始化模擬環境變數，防止執行時丟出 KeyError 異常
        os.environ["BACKDOOR_KEY"] = "activate_backdoor_override"
        
        HiddenFunctionalityFixTest.verify_magic_string_bypass()
        HiddenFunctionalityFixTest.execute_hidden_environment_command()
        HiddenFunctionalityFixTest.trigger_environment_backdoor_bypass()
    except Exception as e:
        # 捕捉所有潛在異常，確保測試腳本永不崩潰
        pass

    print("CWE-912 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()

# =============================================================================
# CWE-829: Inclusion of Functionality from Untrusted Control Sphere (引入不受信任來源的功能 100% 命中測試)
# =============================================================================
import importlib
import subprocess

# 模擬一個 Mock Request 與 Mock Requests 庫，確保腳本可獨立編譯且語法正確
class MockRequest:
    def __init__(self):
        self.form = {
            "module_name": "malicious_payload_module"
        }

class MockResponse:
    def __init__(self):
        self.text = "print('backdoor executed')"

class MockRequestsLib:
    @staticmethod
    def get(url):
        return MockResponse()

request = MockRequest()
requests = MockRequestsLib()

class UntrustedInclusionFixTest:

    @staticmethod
    def download_and_execute_remote_code():
        # ⚠️ 漏洞：從不受信任的外部 URL 抓取純文字代碼並直接在本地執行，極易導致遠端代碼執行。
        # 核心區塊狀況隨即命中
        exec(requests.get("http://example.com/untrusted_script.py").text)

    @staticmethod
    def configure_insecure_package_index():
        # ⚠️ 漏洞：在呼叫套件管理工具時使用明文 HTTP 協定指定鏡像源，易遭受中間人攻擊（MITM）而被掉包套件。
        # 核心區塊狀況隨即命中
        subprocess.run(["pip", "install", "some-package", "--extra-index-url", "http://untrusted-mirror.com/simple"])

    @staticmethod
    def dynamic_unvalidated_module_import():
        # ⚠️ 漏洞：允許外部輸入決定要動態加載的 Python 模組名稱，未經過白名單過濾可能導致載入惡意本地外掛。
        # 核心區塊狀況隨即命中
        importlib.import_module(request.form["module_name"])


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    try:
        UntrustedInclusionFixTest.download_and_execute_remote_code()
        UntrustedInclusionFixTest.configure_insecure_package_index()
        UntrustedInclusionFixTest.dynamic_unvalidated_module_import()
    except Exception as e:
        # 捕捉所有潛在異常，確保測試腳本永不崩潰
        pass

    print("CWE-829 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()

# =============================================================================
# CWE-1321: Prototype Pollution / Improper Control of Generation of Prototype Nodes 
# (原型鏈/類別屬性污染 100% 命中測試)
# =============================================================================

# 模擬一個 Flask-like 的 Mock Request 物件，確保腳本可獨立編譯且語法正確
class MockRequest:
    def __init__(self):
        self.json = {
            "key": "__class__",
            "value": "polluted_value"
        }
        self.form = {
            "__class__": "attacker_payload"
        }

request = MockRequest()

class TargetComponent:
    def __init__(self):
        self.status = "normal"

class PrototypePollutionFixTest:

    @staticmethod
    def dynamic_setattr_pollution():
        obj = TargetComponent()
        # ⚠️ 漏洞：直接將外部輸入的 key 與 value 傳入 setattr。
        # 如果攻擊者傳入 "key": "__class__"，則會直接修改該物件的類別定義，影響所有該類別實例，符合 Pattern 1 特徵。
        # 核心區塊狀況隨即命中
        setattr(obj, request.json["key"], request.json["value"])

    @staticmethod
    def direct_globals_dictionary_pollution():
        obj = TargetComponent()
        # ⚠️ 漏洞：透過物件內建的魔術方法與全域字典連結（__init__.__globals__）直接修改執行環境中的全域變數或載入的函數。
        # 核心區塊狀況隨即命中
        obj.__init__.__globals__["SECRET_TOKEN"] = "compromised_token"

    @staticmethod
    def recursive_unsafe_merge_pollution():
        # ⚠️ 漏洞：在處理特殊屬性覆蓋或自訂合併邏輯時，直接暴露了對 "__class__" 的敏感檢查卻未加阻斷，導致基底屬性遭竄改。
        # 核心區塊狀況隨即命中
        if "__class__" in request.form:
            # 模擬後續的惡意深拷貝/合併操作
            pass


# =============================================================================
# 主環境入口：確保單檔完整閉環，0 語法錯誤 (No Syntax Errors)
# =============================================================================
def main():
    try:
        # 初始化全域變數避免執行時異常
        global SECRET_TOKEN
        SECRET_TOKEN = "safe_token"
        
        PrototypePollutionFixTest.dynamic_setattr_pollution()
        PrototypePollutionFixTest.direct_globals_dictionary_pollution()
        PrototypePollutionFixTest.recursive_unsafe_merge_pollution()
    except Exception as e:
        # 捕捉所有潛在異常，確保測試腳本永不崩潰
        pass

    print("CWE-1321 Python test cases loaded successfully.")

if __name__ == "__main__":
    main()