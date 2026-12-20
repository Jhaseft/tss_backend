# Restaura el seed de TSS en un PostgreSQL local (Windows / PowerShell).
# Deja la base con las 2 encuestas cargadas (14 = 80 empleadores, 15 = 184 titulados)
# y los usuarios admin, lista para arrancar el backend.
#
# Uso:
#   .\restore.ps1                       # usa valores por defecto (localhost, db=tss, user=tss)
#   .\restore.ps1 -DbHost 127.0.0.1 -Port 5432 -DbName tss -DbUser postgres
#
# Requisitos: PostgreSQL 17 instalado y psql/createdb en el PATH.

param(
  [string]$DbHost = "localhost",
  [int]$Port = 5432,
  [string]$DbName = "tss",
  [string]$DbUser = "postgres"
)

$ErrorActionPreference = "Stop"
$seed = Join-Path $PSScriptRoot "tss_seed.sql"
if (-not (Test-Path $seed)) { throw "No se encontró tss_seed.sql junto a este script." }

Write-Host "Creando base '$DbName' (si no existe)..." -ForegroundColor Cyan
# createdb falla si ya existe; se ignora ese caso.
try { & createdb -h $DbHost -p $Port -U $DbUser $DbName 2>$null } catch {}

Write-Host "Restaurando datos desde tss_seed.sql..." -ForegroundColor Cyan
& psql -h $DbHost -p $Port -U $DbUser -d $DbName -v ON_ERROR_STOP=1 -f $seed

Write-Host "Listo. Verificación de conteos:" -ForegroundColor Green
& psql -h $DbHost -p $Port -U $DbUser -d $DbName -c "SELECT survey_id, COUNT(*) FROM submissions GROUP BY survey_id ORDER BY survey_id;"
