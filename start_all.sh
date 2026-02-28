#!/bin/bash

echo "Starting Resume Improver..."
echo ""
echo "Backend API: http://localhost:8000"
echo "Frontend UI: http://localhost:8001"
echo ""
echo "Press Ctrl+C to stop"
echo ""

cd "$(dirname "$0")"

# Start backend
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Start frontend (simple HTTP server)
cd frontend
python3 -m http.server 8001 &
FRONTEND_PID=$!

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
