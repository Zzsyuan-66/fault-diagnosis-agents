@echo off
REM load_env.bat - 加载 .env 文件到环境变量

setlocal enabledelayedexpansion

for /f "tokens=1,* delims==" %%a in (.env) do (
    if "%%a" neq "" if "%%a" neq " " (
        if not "%%a"=="#" (
            set "%%a=%%b"
            echo 设置环境变量: %%a=%%b
        )
    )
)

echo.
echo ✅ .env 文件已加载到当前会话
echo.
echo 🚀 启动 Claude Code...
echo.

REM 启动 Claude
claude