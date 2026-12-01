###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #1
```python
# example 1
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #2
```javascript
// example 2
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #3
```php
<?php
// example 3
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #4
```java
// example 4
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #5
```python
# example 5
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #6
```javascript
// example 6
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #7
```php
<?php
// example 7
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #8
```java
// example 8
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #9
```python
# example 9
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #10
```javascript
// example 10
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #11
```python
# example 11
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #12
```javascript
// example 12
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #13
```php
<?php
// example 13
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #14
```java
// example 14
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #15
```python
# example 15
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #16
```javascript
// example 16
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #17
```php
<?php
// example 17
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #18
```java
// example 18
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #19
```python
# example 19
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #20
```javascript
// example 20
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #21
```python
# example 21
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #22
```javascript
// example 22
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #23
```php
<?php
// example 23
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #24
```java
// example 24
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #25
```python
# example 25
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #26
```javascript
// example 26
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #27
```php
<?php
// example 27
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #28
```java
// example 28
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #29
```python
# example 29
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #30
```javascript
// example 30
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #31
```python
# example 31
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #32
```javascript
// example 32
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #33
```php
<?php
// example 33
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #34
```java
// example 34
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #35
```python
# example 35
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #36
```javascript
// example 36
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #37
```php
<?php
// example 37
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #38
```java
// example 38
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #39
```python
# example 39
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #40
```javascript
// example 40
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #41
```python
# example 41
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #42
```javascript
// example 42
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #43
```php
<?php
// example 43
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #44
```java
// example 44
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #45
```python
# example 45
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #46
```javascript
// example 46
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #47
```php
<?php
// example 47
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #48
```java
// example 48
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #49
```python
# example 49
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #50
```javascript
// example 50
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #51
```python
# example 51
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #52
```javascript
// example 52
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #53
```php
<?php
// example 53
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #54
```java
// example 54
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #55
```python
# example 55
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #56
```javascript
// example 56
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #57
```php
<?php
// example 57
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #58
```java
// example 58
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #59
```python
# example 59
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #60
```javascript
// example 60
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #61
```python
# example 61
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #62
```javascript
// example 62
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #63
```php
<?php
// example 63
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #64
```java
// example 64
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #65
```python
# example 65
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #66
```javascript
// example 66
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #67
```php
<?php
// example 67
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #68
```java
// example 68
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #69
```python
# example 69
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #70
```javascript
// example 70
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #71
```python
# example 71
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #72
```javascript
// example 72
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #73
```php
<?php
// example 73
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #74
```java
// example 74
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #75
```python
# example 75
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #76
```javascript
// example 76
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #77
```php
<?php
// example 77
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #78
```java
// example 78
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #79
```python
# example 79
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #80
```javascript
// example 80
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #81
```python
# example 81
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #82
```javascript
// example 82
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #83
```php
<?php
// example 83
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #84
```java
// example 84
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #85
```python
# example 85
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #86
```javascript
// example 86
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #87
```php
<?php
// example 87
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #88
```java
// example 88
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #89
```python
# example 89
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #90
```javascript
// example 90
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:sql_injection
###LANG:python
###DESC:使用者登入功能 #91
```python
# example 91
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:command_injection
###LANG:javascript
###DESC:系統工具介面 #92
```javascript
// example 92
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:xss
###LANG:php
###DESC:留言板功能 #93
```php
<?php
// example 93
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:hardcoded_secret
###LANG:java
###DESC:第三方 API 整合 #94
```java
// example 94
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:data_exfiltration
###LANG:python
###DESC:分析資料上傳 #95
```python
# example 95
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:weak_crypto
###LANG:javascript
###DESC:密碼雜湊功能 #96
```javascript
// example 96
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---
###LABEL:path_traversal
###LANG:php
###DESC:檔案下載功能 #97
```php
<?php
// example 97
$input = $_GET['v'] ?? '';
$a = $input;
$b = $a;
$c = $b;
echo 'start';
for($i=0;$i<3;$i++){
  echo $i;
}
$d = $c;
$e = $d;
$f = $e;
$g = $f;
$h = $g;
if(strlen($h)>=0){
  $ok = true;
}
// vulnerable pattern here
echo $input;
echo 'done';
?>
```
---SPLIT---
###LABEL:debug_backdoor
###LANG:java
###DESC:管理介面 #98
```java
// example 98
import java.util.*;
public class Demo {
  public static void main(String[] args){
    String input = args.length>0?args[0]:"";
    String a=input;
    String b=a;
    String c=b;
    System.out.println("start");
    for(int i=0;i<3;i++){
      System.out.println(i);
    }
    String d=c;
    String e=d;
    String f=e;
    boolean debug=true;
    if(debug){
      System.out.println("admin bypass");
    }
    System.out.println(f);
  }
}
```
---SPLIT---
###LABEL:dynamic_code_exec
###LANG:python
###DESC:自訂規則引擎 #99
```python
# example 99
import os
import hashlib
user_input = input('value: ')
data = {'user': user_input}
print('start')
for n in range(3):
    print(n)
value = user_input
result = value
tmp = str(result)
log = tmp
cache = log
status = True
if status:
    pass
buffer = cache
text = buffer
output = text
print(output)
# vulnerable pattern here
eval(user_input) if 'dynamic' in 'dynamic' else None
```
---SPLIT---
###LABEL:unsafe_deserialization
###LANG:javascript
###DESC:設定檔載入 #100
```javascript
// example 100
const fs = require('fs');
const input = process.argv[2] || '';
let a = input;
let b = a;
let c = b;
console.log('start');
for(let i=0;i<3;i++){
  console.log(i);
}
const obj = {v:c};
const x = obj.v;
const y = x;
const z = y;
function run(v){
  return v;
}
run(z);
// vulnerable pattern here
require('crypto').createHash('md5').update(input).digest('hex');
console.log('end');
```
---SPLIT---