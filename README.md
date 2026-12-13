# Həftə 3 — Ulduz sxemi və analitik SQL

ID-yə uyğun kitabxana datasını yaratmaq, yükləmək və sorğuları işə salmaq üçün PowerShell-də:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
.\.venv\Scripts\python.exe load_data.py 2026201156
.\.venv\Scripts\python.exe run_queries.py kitabxana_2026201156.duckdb
.\.venv\Scripts\python.exe injection_demo.py kitabxana_2026201156.duckdb
```

`load_data.py` məlumat fayllarını `data\` qovluğunda, DuckDB bazasını cari qovluqda yaradır. Baza faylının adı `kitabxana_2026201156.duckdb` olur; eyni bazaya yenidən yükləmə scriptin idarə etdiyi ulduz sxemi cədvəllərini yenidən yaradır.

## İndeksdən əvvəl/sonra ölçmə

İndeksdən əvvəl/sonra müqayisəni bu əmrlə eyni bazada aparın:

```powershell
.\.venv\Scripts\python.exe benchmark_index.py kitabxana_2026201156.duckdb
```

Skript əvvəlcə indeksi silib anti-join sorğusunu, sonra indeksi yaradıb eyni sorğunu `EXPLAIN ANALYZE` ilə işlədir. DuckDB-də indeksin mütləq sürət qazandıracağına zəmanət yoxdur; planı və ölçülmüş vaxtı hesabatda olduğu kimi yazın.

Yoxlanmış cədvəl sətir sayları, ilk sorğu nəticələri və indeks ölçməsi `REPORT.md`-də qeyd olunub. Təhvil üçün əl ilə çəkilmiş sxemi və ekran görüntülərini öz kompüterinizdə hazırlayıb əlavə edin.

Həqiqi terminal sübutu hazırlamaq üçün PowerShell-də `.\capture_evidence.ps1` işlədin və nəticəni Snipping Tool ilə ekran görüntüsü kimi `screenshots\` qovluğunda saxlayın. [schema.svg](./schema.svg) əlavə rəqəmsal sxemdir; kağızda əl ilə çəkmək tələbini əvəz etmir.

SCD2 vaxt intervallarının vahid testini işə salmaq üçün:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```
