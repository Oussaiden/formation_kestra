@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

if not exist docker-compose.yml (
  echo Ce fichier doit rester dans le dossier formation_kestra.
  pause
  exit /b 1
)

echo.
echo  REMISE A ZERO DE LA FORMATION
echo  =============================
echo.
echo  Dossier : %CD%
echo.
echo  Ce programme efface DEFINITIVEMENT :
echo    - dans Docker : l'historique de Kestra (PostgreSQL) et les tables ClickHouse
echo    - les flux            flux\*.yml
echo    - le script dlt       dlt\*.py
echo    - les modeles dbt     dbt\models et dbt\tests
echo    - les fichiers CSV    donnees\sortie
echo.
echo  Il garde les reglages Docker, le generateur et le mode d'emploi.
echo.
set "REPONSE="
set /p "REPONSE= Tape EFFACER pour continuer, ou Entree pour annuler : "
if not "%REPONSE%"=="EFFACER" (
  echo.
  echo  Annule : rien n'a ete efface.
  pause
  exit /b 0
)

echo.
echo  Arret de Docker et suppression des bases...
docker compose down -v
if errorlevel 1 (
  echo.
  echo  Docker n'a pas repondu. Demarre Docker Desktop, puis recommence.
  echo  Aucun fichier n'a ete efface.
  pause
  exit /b 1
)

echo  Suppression des exercices et des CSV...
del /q flux\*.yml dlt\*.py donnees\sortie\*.csv 2>nul
for %%D in (dbt\models dbt\tests dbt\target dbt\logs) do if exist "%%D" rmdir /s /q "%%D"

echo.
echo  Termine. Pour repartir : docker compose up -d
pause
