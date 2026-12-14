@echo off
if not exist "%~dp0arquivos\comum.ps1" (
  echo.
  echo Extraia o ZIP inteiro antes: botao direito no ZIP ^> Extrair tudo.
  echo Extract the whole ZIP first: right-click the ZIP ^> Extract All.
  echo.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0arquivos\desinstalar.ps1" -ApagarPasta
pause
