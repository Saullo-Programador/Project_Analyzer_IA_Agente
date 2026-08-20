```bat
@echo off
setlocal EnableExtensions

title AI Project Analyzer

cd /d "%~dp0"

echo.
echo ============================================================
echo                 AI PROJECT ANALYZER
echo ============================================================
echo.

REM ============================================================
REM CONFIGURACAO
REM ============================================================

set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"

set "BACKEND_PORT=8000"
set "FRONTEND_PORT=3000"

set "OLLAMA_URL=http://127.0.0.1:11434"

REM ============================================================
REM VERIFICAR PYTHON
REM ============================================================

echo [1/8] Verificando Python...

python --version >nul 2>&1

if errorlevel 1 (
    echo.
    echo ERRO: Python nao encontrado.
    echo Instale o Python e tente novamente.
    echo.
    pause
    exit /b 1
)

echo Python encontrado.
python --version

REM ============================================================
REM VERIFICAR NODE
REM ============================================================

echo.
echo [2/8] Verificando Node.js...

node --version >nul 2>&1

if errorlevel 1 (
    echo.
    echo ERRO: Node.js nao encontrado.
    echo Instale o Node.js e tente novamente.
    echo.
    pause
    exit /b 1
)

echo Node encontrado.
node --version

REM ============================================================
REM VERIFICAR NPM
REM ============================================================

echo.
echo [3/8] Verificando npm...

npm --version >nul 2>&1

if errorlevel 1 (
    echo.
    echo ERRO: npm nao encontrado.
    echo.
    pause
    exit /b 1
)

echo npm encontrado.
npm --version

REM ============================================================
REM VERIFICAR OLLAMA
REM ============================================================

echo.
echo [4/8] Verificando Ollama...

ollama --version >nul 2>&1

if errorlevel 1 (
    echo.
    echo ERRO: Ollama nao encontrado.
    echo O projeto precisa do Ollama para executar os agentes.
    echo.
    pause
    exit /b 1
)

echo Ollama encontrado.
ollama --version

REM ============================================================
REM INICIAR OLLAMA
REM ============================================================

echo.
echo [5/8] Verificando servidor Ollama...

curl -s "%OLLAMA_URL%/api/tags" >nul 2>&1

if errorlevel 1 (
    echo Ollama nao esta rodando.
    echo Iniciando Ollama...

    start "AI Analyzer - Ollama" cmd /k "ollama serve"

    echo Aguardando Ollama iniciar...
    timeout /t 5 /nobreak >nul
) else (
    echo Ollama ja esta rodando.
)

REM ============================================================
REM PREPARAR BACKEND
REM ============================================================

echo.
echo [6/8] Preparando Backend...

if not exist "%BACKEND%" (
    echo.
    echo ERRO: Pasta backend nao encontrada.
    echo %BACKEND%
    echo.
    pause
    exit /b 1
)

cd /d "%BACKEND%"

REM ============================================================
REM CRIAR VENV SE NECESSARIO
REM ============================================================

if not exist ".venv\Scripts\python.exe" (
    echo.
    echo Ambiente virtual nao encontrado.
    echo Criando .venv...

    python -m venv .venv

    if errorlevel 1 (
        echo.
        echo ERRO ao criar ambiente virtual.
        echo.
        pause
        exit /b 1
    )
)

echo Ambiente virtual OK.

REM ============================================================
REM INSTALAR DEPENDENCIAS APENAS UMA VEZ
REM ============================================================

if not exist ".venv\.installed" (

    echo.
    echo Primeira execucao detectada.
    echo Instalando dependencias do backend...

    .venv\Scripts\python.exe -m pip install --upgrade pip

    if exist "requirements.txt" (

        .venv\Scripts\python.exe -m pip install -r requirements.txt

        if errorlevel 1 (
            echo.
            echo ERRO ao instalar requirements.txt
            echo.
            pause
            exit /b 1
        )
    ) else (
        echo.
        echo AVISO: requirements.txt nao encontrado.
    )

    echo installed > ".venv\.installed"

) else (
    echo Dependencias do backend ja instaladas.
)

REM ============================================================
REM INICIAR BACKEND
REM ============================================================

echo.
echo Iniciando FastAPI...

start "AI Analyzer - Backend" cmd /k ^
"cd /d "%BACKEND%" && .venv\Scripts\python.exe -m uvicorn app.main:app --reload --port %BACKEND_PORT%"

timeout /t 3 /nobreak >nul

REM ============================================================
REM PREPARAR FRONTEND
REM ============================================================

echo.
echo [7/8] Preparando Frontend...

if not exist "%FRONTEND%" (
    echo.
    echo ERRO: Pasta frontend nao encontrada.
    echo %FRONTEND%
    echo.
    pause
    exit /b 1
)

cd /d "%FRONTEND%"

REM ============================================================
REM INSTALAR NODE_MODULES APENAS UMA VEZ
REM ============================================================

if not exist "node_modules" (

    echo.
    echo node_modules nao encontrado.
    echo Instalando dependencias...

    call npm install

    if errorlevel 1 (
        echo.
        echo ERRO ao instalar dependencias do frontend.
        echo.
        pause
        exit /b 1
    )

) else (
    echo Dependencias do frontend ja instaladas.
)

REM ============================================================
REM INICIAR FRONTEND
REM ============================================================

echo.
echo Iniciando Next.js...

start "AI Analyzer - Frontend" cmd /k ^
"cd /d "%FRONTEND%" && npm run dev"

REM ============================================================
REM AGUARDAR SERVICOS
REM ============================================================

echo.
echo [8/8] Aguardando inicializacao...

timeout /t 5 /nobreak >nul

echo.
echo ============================================================
echo              AI PROJECT ANALYZER INICIADO
echo ============================================================
echo.
echo Backend:
echo http://127.0.0.1:%BACKEND_PORT%
echo.
echo Swagger:
echo http://127.0.0.1:%BACKEND_PORT%/docs
echo.
echo Frontend:
echo http://localhost:%FRONTEND_PORT%
echo.
echo Ollama:
echo %OLLAMA_URL%
echo.
echo ============================================================
echo.

start http://localhost:%FRONTEND_PORT%

echo.
echo Sistema iniciado com sucesso.
echo.
pause
```
