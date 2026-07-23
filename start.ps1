# Telegram 自动回复机器人启动脚本 (PowerShell)
# 使用方法:
#   1. 设置你的 Bot Token
#   2. 运行: powershell -ExecutionPolicy Bypass .\start.ps1

param(
    [string]$Token = ""
)

if (-not $Token) {
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host "  Telegram 自动回复机器人" -ForegroundColor Cyan
    Write-Host "  规则数量: 91条" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "请提供你的 Bot Token:" -ForegroundColor White
    Write-Host "  1. 直接传入: .\start.ps1 -Token '你的Token'" -ForegroundColor Gray
    Write-Host "  2. 或者运行后输入" -ForegroundColor Gray
    Write-Host ""
    $Token = Read-Host "请输入 Bot Token"
}

if (-not $Token) {
    Write-Host "错误: 未提供 Bot Token！" -ForegroundColor Red
    exit 1
}

$env:BOT_TOKEN = $Token
Write-Host "正在启动机器人..." -ForegroundColor Green
python bot.py
