@echo off
REM Project validation script for Windows
REM Verifies all required files and directories are present

echo.
echo ==========================================
echo Chat Server - Project Validation
echo ==========================================
echo.

setlocal enabledelayedexpansion
set VALID=0
set INVALID=0
set WARNINGS=0

REM Check function
:check_file
if exist "%1" (
    echo [OK] %1
    set /A VALID=!VALID!+1
) else (
    echo [ERROR] %1
    set /A INVALID=!INVALID!+1
)
goto :eof

:check_dir
if exist "%1\" (
    echo [OK] %1/
    set /A VALID=!VALID!+1
) else (
    echo [ERROR] %1/
    set /A INVALID=!INVALID!+1
)
goto :eof

:check_optional
if exist "%1" (
    echo [OK] %1 (optional)
    set /A VALID=!VALID!+1
) else (
    echo [WARN] %1 (optional)
    set /A WARNINGS=!WARNINGS!+1
)
goto :eof

REM Configuration Files
echo == Configuration Files ==
call :check_file "Dockerfile"
call :check_file "docker-compose.yml"
call :check_file ".dockerignore"
call :check_file "requirements.txt"
call :check_file ".env.example"
call :check_file ".gitignore"
call :check_file "pyproject.toml"
echo.

REM Documentation
echo == Documentation Files ==
call :check_file "README.md"
call :check_file "CONTRIBUTING.md"
call :check_file "CHANGELOG.md"
call :check_file "DEPLOYMENT.md"
call :check_file "TESTING.md"
call :check_file "PROJECT_SUMMARY.md"
call :check_optional "LICENSE"
call :check_optional "RELEASE_CHECKLIST.md"
echo.

REM Source code
echo == Source Code ==
call :check_dir "src\chat_server"
call :check_file "src\chat_server\__init__.py"
call :check_file "src\chat_server\main.py"
call :check_file "src\chat_server\config.py"
call :check_file "src\chat_server\logger.py"
call :check_dir "src\chat_server\models"
call :check_file "src\chat_server\models\schemas.py"
call :check_dir "src\chat_server\database"
call :check_file "src\chat_server\database\models.py"
call :check_file "src\chat_server\database\connection.py"
call :check_file "src\chat_server\database\repositories.py"
call :check_dir "src\chat_server\services"
call :check_file "src\chat_server\services\room_manager.py"
call :check_file "src\chat_server\services\message_service.py"
call :check_dir "src\chat_server\handlers"
call :check_file "src\chat_server\handlers\websocket.py"
echo.

REM Frontend
echo == Frontend Files ==
call :check_dir "static"
call :check_file "static\index.html"
call :check_dir "static\css"
call :check_file "static\css\style.css"
call :check_dir "static\js"
call :check_file "static\js\chat.js"
echo.

REM Tests
echo == Test Files ==
call :check_dir "tests"
call :check_file "tests\__init__.py"
call :check_file "tests\conftest.py"
call :check_file "tests\test_config.py"
call :check_file "tests\test_api.py"
call :check_file "tests\test_repositories.py"
call :check_file "tests\test_message_service.py"
call :check_file "tests\test_room_manager.py"
echo.

REM GitHub
echo == GitHub Configuration ==
call :check_dir ".github"
call :check_dir ".github\workflows"
call :check_file ".github\workflows\ci.yml"
echo.

REM Summary
echo ==========================================
echo Valid files:     %VALID%
echo Missing files:   %INVALID%
echo Optional:        %WARNINGS%
echo ==========================================
echo.

if %INVALID% equ 0 (
    echo [SUCCESS] Project structure complete!
    echo.
    echo Next steps:
    echo   1. Run tests: pytest
    echo   2. Check coverage: pytest --cov=src/chat_server tests/
    echo   3. Format code: black src/ tests/
    echo   4. Lint: ruff check src/ tests/
    echo   5. Type check: mypy src/chat_server
    exit /b 0
) else (
    echo [ERROR] Project structure incomplete!
    echo   Please create missing files before pushing.
    exit /b 1
)
