@echo off
chcp 65001 >nul
title Telegram 自动回复机器人

:: 请在此设置你的 Bot Token
:: 从 @BotFather 获取: https://t.me/BotFather
set BOT_TOKEN=你的机器人Token

echo ========================================
echo   Telegram 自动回复机器人
echo   规则数量: 91条
echo ========================================
echo.
echo 请先编辑本文件，将 BOT_TOKEN 设置为你的 Token
echo.
pause

python bot.py
pause
