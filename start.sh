#!/bin/bash
cd /Users/barmate_lakshya/Documents/resume-improver
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
