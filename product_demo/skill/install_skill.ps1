# 安裝 NetLens Agent Skill 到 Claude Code（使用者層級：所有專案都能用）
#   powershell -ExecutionPolicy Bypass -File skill\install_skill.ps1
$ErrorActionPreference = 'Stop'
$demo = Split-Path -Parent $PSScriptRoot
$python = Join-Path $demo '.venv\Scripts\python.exe'
$checker = Join-Path $demo 'netlens_check.py'
if (-not (Test-Path $python)) { throw "找不到 $python，請先執行 setup_local.bat" }

$target = Join-Path $env:USERPROFILE '.claude\skills\netlens-guard'
New-Item -ItemType Directory -Force $target | Out-Null
$text = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'netlens-guard\SKILL.md'), [Text.Encoding]::UTF8)
$text = $text.Replace('{{PYTHON}}', $python.Replace('\', '/')).Replace('{{CHECKER}}', $checker.Replace('\', '/'))
[IO.File]::WriteAllText((Join-Path $target 'SKILL.md'), $text, (New-Object Text.UTF8Encoding $false))
Write-Host "已安裝：$target\SKILL.md"
Write-Host "在任何資料夾開 Claude Code，請它寫程式，它會在交付前自動用 NetLens 檢查。"
