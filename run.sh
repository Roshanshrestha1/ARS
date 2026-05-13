#!/bin/bash

# ============================================================
# ARS Nepal Admin Panel - Production Start Script
# ============================================================

echo "🎬 Starting ARS Nepal Admin Panel..."
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

# ============================================================
# 📁 ENVIRONMENT SETUP
# ============================================================
echo -e "${YELLOW}1️⃣ Loading environment configuration...${NC}"

# Set default environment if not set
export FLASK_ENV=${FLASK_ENV:-"development"}

# Load .env file if it exists
ENV_FILE="/home/roshan/Web_Projects/main/.env"
if [ -f "$ENV_FILE" ]; then
    echo -e "${GREEN}   ✅ Loading environment from $ENV_FILE${NC}"
    # Use while loop to handle special characters in values
    while IFS= read -r line || [ -n "$line" ]; do
        # Skip comments and empty lines
        [[ "$line" =~ ^#.*$ ]] && continue
        [[ -z "$line" ]] && continue
        
        # Export variable (handle values with = in them)
        export "$line" 2>/dev/null || echo -e "${YELLOW}   ⚠️  Skipping malformed line: ${line:0:50}...${NC}"
    done < "$ENV_FILE"
else
    echo -e "${YELLOW}   ⚠️  No .env file found at $ENV_FILE${NC}"
    echo -e "${BLUE}   💡 Create .env from .env.example template${NC}"
fi

# Validate environment
echo -e "${YELLOW}   🔍 Validating environment...${NC}"
cd /home/roshan/Web_Projects/main/backend
if ./venv/bin/python -c "from utils.env_validator import validate_environment; validate_environment()" 2>/dev/null; then
    echo -e "${GREEN}   ✅ Environment validation passed${NC}"
else
    echo -e "${RED}   ❌ Environment validation failed!${NC}"
    echo -e "${BLUE}   💡 Run: cd backend && ./venv/bin/python -m utils.env_validator${NC}"
    if [ "$FLASK_ENV" = "production" ]; then
        echo -e "${RED}   ❌ Cannot start in production with invalid environment${NC}"
        exit 1
    fi
fi

# ============================================================
# 🎯 SMART IP DETECTION (Configurable)
# ============================================================
echo -e "${YELLOW}2️⃣ Detecting network configuration...${NC}"

# Use environment variable or default
PREFERRED_IP=${PREFERRED_IP:-"10.226.43.40"}
CURRENT_IP=$(hostname -I | awk '{print $1}')
IP_ADDR=""

# Check if preferred IP is available
if ip addr | grep -q "$PREFERRED_IP"; then
    IP_ADDR="$PREFERRED_IP"
    echo -e "${GREEN}   ✅ Using preferred IP: ${IP_ADDR}${NC}"
else
    IP_ADDR="$CURRENT_IP"
    echo -e "${YELLOW}   ⚠️  Preferred IP not available${NC}"
    echo -e "${YELLOW}   Using current IP: ${IP_ADDR}${NC}"
    echo -e "${BLUE}   💡 Set PREFERRED_IP environment variable to customize${NC}"
fi

# ============================================================
# 🔧 PROCESS CLEANUP
# ============================================================
echo -e "${YELLOW}3️⃣ Cleaning up existing processes...${NC}"
lsof -i :5000 2>/dev/null | grep python | awk '{print $2}' | xargs kill -9 2>/dev/null || true
lsof -i :8000 2>/dev/null | grep python | awk '{print $2}' | xargs kill -9 2>/dev/null || true
sleep 1

echo ""

# ============================================================
# 🚀 START BACKEND
# ============================================================
echo -e "${YELLOW}4️⃣ Starting Backend (Flask API)...${NC}"

# Use environment variables for host/port
BACKEND_HOST=${HOST:-"0.0.0.0"}
BACKEND_PORT=${PORT:-"5000"}
BACKEND_URL="http://${IP_ADDR}:${BACKEND_PORT}"

cd /home/roshan/Web_Projects/main/backend

# Set Flask environment variables
export FLASK_APP="app.py"
export PYTHONPATH="/home/roshan/Web_Projects/main/backend:$PYTHONPATH"

echo -e "${BLUE}   Host: ${BACKEND_HOST}, Port: ${BACKEND_PORT}, Env: ${FLASK_ENV}${NC}"

# Start backend with gunicorn in production, flask dev server in development
if [ "$FLASK_ENV" = "production" ]; then
    echo -e "${GREEN}   🏭 Starting with Gunicorn (production mode)${NC}"
    ./venv/bin/gunicorn \
        --bind "${BACKEND_HOST}:${BACKEND_PORT}" \
        --workers 4 \
        --threads 2 \
        --timeout 120 \
        --access-logfile /tmp/gunicorn-access.log \
        --error-logfile /tmp/gunicorn-error.log \
        app:app > /tmp/flask.log 2>&1 &
else
    echo -e "${GREEN}   🛠️  Starting with Flask dev server${NC}"
    ./venv/bin/python app.py > /tmp/flask.log 2>&1 &
fi

sleep 5

# Check if backend started successfully
if curl -s "http://localhost:${BACKEND_PORT}/api/health" > /dev/null 2>&1; then
    echo -e "${GREEN}   ✅ Backend running on ${BACKEND_URL}${NC}"
else
    echo -e "${RED}   ❌ Backend failed to start!${NC}"
    echo -e "${YELLOW}   Checking logs...${NC}"
    tail -20 /tmp/flask.log
    if [ "$FLASK_ENV" = "production" ]; then
        exit 1
    fi
fi

# ============================================================
# 🌐 START FRONTEND
# ============================================================
echo -e "${YELLOW}5️⃣ Starting Frontend (Static Server)...${NC}"

FRONTEND_PORT=${FRONTEND_PORT:-"8000"}
FRONTEND_URL="http://${IP_ADDR}:${FRONTEND_PORT}"

cd "/home/roshan/Web_Projects/main/Aaba Ramilo Suru App/web"

# Check if frontend directory exists
if [ ! -f "index.html" ]; then
    echo -e "${RED}   ❌ Frontend not found at $(pwd)${NC}"
    echo -e "${YELLOW}   Skipping frontend startup${NC}"
    FRONTEND_STARTED=false
else
    python -m http.server ${FRONTEND_PORT} --bind 0.0.0.0 > /tmp/frontend.log 2>&1 &
    sleep 3
    
    if curl -s "http://localhost:${FRONTEND_PORT}/" > /dev/null 2>&1; then
        echo -e "${GREEN}   ✅ Frontend running on ${FRONTEND_URL}${NC}"
        FRONTEND_STARTED=true
    else
        echo -e "${RED}   ❌ Frontend failed to start!${NC}"
        FRONTEND_STARTED=false
    fi
fi

# ============================================================
# 📊 STARTUP SUMMARY
# ============================================================
echo ""
echo -e "${GREEN}🎉 ARS Nepal Admin Panel Ready!${NC}"
echo ""
echo "   Environment: ${FLASK_ENV}"
echo "   Backend:     ${BACKEND_URL}"
if [ "$FRONTEND_STARTED" = true ]; then
    echo "   Frontend:    ${FRONTEND_URL}"
else
    echo "   Frontend:    ❌ Not running"
fi
echo ""
echo "   API Documentation: ${BACKEND_URL}/api/docs"
echo "   Health Check:      ${BACKEND_URL}/api/health"
echo ""
if [ "$FRONTEND_STARTED" = true ]; then
    echo "   Login at: ${FRONTEND_URL}"
    echo "   Default Admin Credentials:"
    echo "   • Email:    admin@arsnepal.com"
    echo "   • Password: admin123"
    echo ""
    echo "   💡 Change default credentials in production!"
fi
echo "   Press Ctrl+C to stop servers"
echo ""

# ============================================================
# 🛑 CLEANUP HANDLER
# ============================================================
cleanup() {
    echo ""
    echo -e "${YELLOW}🛑 Stopping servers...${NC}"
    
    # Kill backend processes
    lsof -i :${BACKEND_PORT} 2>/dev/null | grep -E "(python|gunicorn)" | awk '{print $2}' | xargs kill -9 2>/dev/null || true
    
    # Kill frontend processes
    if [ "$FRONTEND_STARTED" = true ]; then
        lsof -i :${FRONTEND_PORT} 2>/dev/null | grep python | awk '{print $2}' | xargs kill -9 2>/dev/null || true
    fi
    
    echo -e "${GREEN}✅ Servers stopped!${NC}"
    echo ""
}

# Set trap for cleanup
trap cleanup EXIT INT TERM

# ============================================================
# ⏳ WAIT FOR USER INTERRUPT
# ============================================================
echo -e "${BLUE}📡 Servers are running. Logs are being written to /tmp/*.log${NC}"
echo -e "${BLUE}   Use 'tail -f /tmp/flask.log' to monitor backend logs${NC}"
if [ "$FRONTEND_STARTED" = true ]; then
    echo -e "${BLUE}   Use 'tail -f /tmp/frontend.log' to monitor frontend logs${NC}"
fi
echo ""

wait
