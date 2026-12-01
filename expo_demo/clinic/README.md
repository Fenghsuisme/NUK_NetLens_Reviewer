# 杏安診所 線上掛號平台

> ⚠ 這是 NetLens 畢業專題展的**示範專案**。診所、病患、醫師全部是虛構的，資料由 `db/seed.php` 隨機產生。
> 程式裡**刻意保留了幾個真實世界常見的漏洞與過時寫法**，用來示範 NetLens 的檢查流程，請勿部署到網路上。

小型診所的掛號系統，2022 年上線，之後陸續加上通知服務。

| 子專案 | 技術 | 功能 |
|---|---|---|
| `web/` | PHP 8.1（無框架，PSR-4、PDO） | 線上掛號、查詢掛號（網站與 LINE bot 共用 API）、病患專區、檢驗報告下載、櫃台看診名單與健保申報匯出 |
| `services/notify/` | Python 3.9、Flask | 回診簡訊提醒、檢驗報告 PDF 產生、內部統計 API |
| `db/` | SQLite（正式環境 MySQL 8） | schema 與示範資料 |

## 本機開發

```bash
php db/seed.php                                  # 建立 web/storage/clinic.sqlite
cp web/.env.example web/.env
php -S 127.0.0.1:8780 -t web/public web/public/index.php
```

## 架構

```
瀏覽器 / LINE bot ──► web (PHP)  ──► SQLite / MySQL
                        │
                        └──► notify (Python, 內網) ──► 簡訊閘道、wkhtmltopdf
```
