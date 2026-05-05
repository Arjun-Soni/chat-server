#!/bin/bash

# Project validation script
# Verifies all required files and directories are present

echo "=========================================="
echo "Chat Server - Project Validation"
echo "=========================================="
echo ""

VALID=0
INVALID=0
WARNINGS=0

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check function
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $1"
        ((VALID++))
    else
        echo -e "${RED}✗${NC} $1"
        ((INVALID++))
    fi
}

check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✓${NC} $1/"
        ((VALID++))
    else
        echo -e "${RED}✗${NC} $1/"
        ((INVALID++))
    fi
}

check_optional() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $1 (optional)"
        ((VALID++))
    else
        echo -e "${YELLOW}~${NC} $1 (optional)"
        ((WARNINGS++))
    fi
}

# Header files
echo "== Configuration Files =="
check_file "Dockerfile"
check_file "docker-compose.yml"
check_file ".dockerignore"
check_file "requirements.txt"
check_file ".env.example"
check_file ".gitignore"
check_file "pyproject.toml"
echo ""

# Documentation
echo "== Documentation Files =="
check_file "README.md"
check_file "CONTRIBUTING.md"
check_file "CHANGELOG.md"
check_file "DEPLOYMENT.md"
check_file "TESTING.md"
check_file "PROJECT_SUMMARY.md"
check_optional "LICENSE"
check_optional "RELEASE_CHECKLIST.md"
echo ""

# Source code
echo "== Source Code =="
check_dir "src/chat_server"
check_file "src/chat_server/__init__.py"
check_file "src/chat_server/main.py"
check_file "src/chat_server/config.py"
check_file "src/chat_server/logger.py"
check_dir "src/chat_server/models"
check_file "src/chat_server/models/schemas.py"
check_dir "src/chat_server/database"
check_file "src/chat_server/database/models.py"
check_file "src/chat_server/database/connection.py"
check_file "src/chat_server/database/repositories.py"
check_dir "src/chat_server/services"
check_file "src/chat_server/services/room_manager.py"
check_file "src/chat_server/services/message_service.py"
check_dir "src/chat_server/handlers"
check_file "src/chat_server/handlers/websocket.py"
echo ""

# Frontend
echo "== Frontend Files =="
check_dir "static"
check_file "static/index.html"
check_dir "static/css"
check_file "static/css/style.css"
check_dir "static/js"
check_file "static/js/chat.js"
echo ""

# Tests
echo "== Test Files =="
check_dir "tests"
check_file "tests/__init__.py"
check_file "tests/conftest.py"
check_file "tests/test_config.py"
check_file "tests/test_api.py"
check_file "tests/test_repositories.py"
check_file "tests/test_message_service.py"
check_file "tests/test_room_manager.py"
echo ""

# GitHub
echo "== GitHub Configuration =="
check_dir ".github"
check_dir ".github/workflows"
check_file ".github/workflows/ci.yml"
echo ""

# Summary
echo "=========================================="
echo -e "Valid files:     ${GREEN}$VALID${NC}"
echo -e "Missing files:   ${RED}$INVALID${NC}"
echo -e "Optional:        ${YELLOW}$WARNINGS${NC}"
echo "=========================================="
echo ""

if [ $INVALID -eq 0 ]; then
    echo -e "${GREEN}✓ Project structure complete!${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Run tests: pytest"
    echo "  2. Check coverage: pytest --cov=src/chat_server tests/"
    echo "  3. Format code: black src/ tests/"
    echo "  4. Lint: ruff check src/ tests/"
    echo "  5. Type check: mypy src/chat_server"
    exit 0
else
    echo -e "${RED}✗ Project structure incomplete!${NC}"
    echo "  Please create missing files before pushing."
    exit 1
fi
