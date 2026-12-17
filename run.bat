@echo off
setlocal
if not defined OLLAMA_NUM_GPU set "OLLAMA_NUM_GPU=0"
"%~dp0.venv\Scripts\pdf-chatbot.exe" %*
exit /b %errorlevel%
