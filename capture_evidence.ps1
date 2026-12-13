$ErrorActionPreference = "Stop"

Write-Output "=== Identity / date / assignment ==="
Write-Output "whoami:"
whoami
Write-Output "date:"
Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"
Write-Output "Student ID: M2026201156"
Write-Output "Generator ID: 2026201156"
Write-Output "Project: Week 3 star schema and analytical SQL"
Write-Output "Database: kitabxana_2026201156.duckdb"
Write-Output "=== Tables ==="
& ".\.venv\Scripts\python.exe" table_counts.py
if ($LASTEXITCODE -ne 0) {
    throw "Could not read the table counts from the local DuckDB database."
}
Write-Output "=== Query / test evidence ==="
Write-Output "Run .\.venv\Scripts\python.exe run_queries.py kitabxana_2026201156.duckdb"
Write-Output "Run .\.venv\Scripts\python.exe -m unittest discover -s tests"
Write-Output "Capture this real terminal with Snipping Tool and save the PNG in screenshots\."
