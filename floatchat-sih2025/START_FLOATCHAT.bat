@echo off
echo ========================================
echo FloatChat - AI Oceanographic Assistant
echo Smart India Hackathon 2025
echo ========================================
echo.

cd /d "%~dp0"

set GROQ_API_KEY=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

echo Starting FloatChat system...
echo Access at: http://localhost:8502
echo.

streamlit run floatchat_main.py --server.port=8502

pause