@echo off
cls
color 0A
title PIZZARIA PDV - Sistema de Pedidos

echo.
echo ===================================================
echo     PIZZARIA PDV - Sistema de Gestao
echo ===================================================
echo.

REM Verificar Python
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo ERRO: Python nao esta instalado ou nao esta no PATH!
    echo.
    echo Faca download em: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM Verificar MySQL
mysql --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0E
    echo AVISO: MySQL nao detectado
    echo Certifique-se que o MySQL esta rodando na maquina
    echo.
)

echo Iniciando sistema...
echo.

REM Primeiro setup (se necessario)
if not exist "db_setup_done.txt" (
    echo Primeira execucao - Criando banco de dados...
    python db_setup.py
    if %ERRORLEVEL% NEQ 0 (
        color 0C
        echo ERRO ao criar banco de dados!
        pause
        exit /b 1
    )
    echo. > db_setup_done.txt
    echo.
)

REM Iniciar aplicacao
color 0B
echo Abrindo sistema...
python main.py

if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo.
    echo ERRO ao iniciar o sistema!
    pause
)

exit /b 0
