@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0"

echo [0/4] Sincronizando dependencias...
uv sync
if errorlevel 1 goto :error

echo.
echo [1/4] Gerando CSV para ring, hub, clusters...
uv run python generate_csv.py ring.yaml hub.yaml clusters.yaml > gen_csv.log 2>&1
type gen_csv.log
if errorlevel 1 goto :error

set /a IDX=0
for /f "tokens=3" %%i in ('findstr /c:"Run :" gen_csv.log') do (
    set /a IDX+=1
    if "!IDX!"=="1" set "RING_RUN=%%i"
    if "!IDX!"=="2" set "HUB_RUN=%%i"
    if "!IDX!"=="3" set "CLUSTERS_RUN=%%i"
)

if not defined RING_RUN goto :no_run
if not defined HUB_RUN goto :no_run
if not defined CLUSTERS_RUN goto :no_run

echo.
echo Runs identificadas:
echo   ring     = %RING_RUN%
echo   hub      = %HUB_RUN%
echo   clusters = %CLUSTERS_RUN%

echo.
echo [2/4] Gerando graficos...
uv run python generate_graphs.py "%RING_RUN%"
if errorlevel 1 goto :error
uv run python generate_graphs.py "%HUB_RUN%"
if errorlevel 1 goto :error
uv run python generate_graphs.py "%CLUSTERS_RUN%"
if errorlevel 1 goto :error

echo.
echo [3/4] Visualizando redes...
uv run python visualize.py ring.yaml --run "%RING_RUN%"
if errorlevel 1 goto :error
uv run python visualize.py hub.yaml --run "%HUB_RUN%"
if errorlevel 1 goto :error
uv run python visualize.py clusters.yaml --run "%CLUSTERS_RUN%"
if errorlevel 1 goto :error

echo.
echo [4/4] Combinando graficos (ultimas 3 runs por rede)...
uv run python combine.py
if errorlevel 1 goto :error

echo.
echo ==========================================
echo Concluido com sucesso
echo ==========================================
echo.
echo Observacao: combine.py so gera paineis
echo quando ha 2 ou mais runs da mesma rede.
echo Rode este .bat novamente para acumular.
del gen_csv.log 2>nul
exit /b 0

:no_run
echo.
echo ERRO: nao consegui identificar os run dirs no log.
echo Conteudo de gen_csv.log:
echo.
type gen_csv.log
exit /b 1

:error
echo.
echo ERRO durante a execucao.
exit /b 1