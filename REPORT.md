# Həftə 3 — Fərdi tapşırıq

**Ad, soyad:** Turgay Jafarov  
**Tələbə ID-si:** M2026201156  
**Generator ID-si:** 2026201156  
**Domen:** Kitabxana  
**Mühərrik:** DuckDB (SQLAlchemy vasitəsilə)

## Domen və dənəvərlik

Kitabxana oxuculara kitabları seçilmiş filiallarda təqdim edir. Hər hadisə oxucunun kitabı götürməsi kimi qeydə alınır; hadisə tarixi, filialı və miqdarı saxlanılır. Kitabın kateqoriyası və qiyməti, oxucunun planı və filialı analitik kəsimlər üçün ölçülərdə saxlanılır. Oxucunun filialı və planı dəyişdikdə əvvəlki vəziyyət tarixçədə qalır.

**Fakt cədvəlinin dənəvərliyi:** `fact_event` cədvəlində generatorun yaratdığı hər bir `event_id` üçün bir sətir var.

## Sxem

Əsas sxem [schema.sql](./schema.sql)-də, Mermaid təsviri [schema.mmd](./schema.mmd)-də, oxunaqlı rəqəmsal diaqram [schema.svg](./schema.svg)-dədir. Təqdimat üçün rəqəmsal təsvir kifayət deyil: sxemi kağızda əl ilə çəkin, şəklin küncündə adınızı, ID-nizi və tarixi əl yazısı ilə əlavə edin və şəklini repozitoriyaya daxil edin.

## Yükləmə və sətir sayları

`load_data.py` generatorun ID-yə uyğun CSV-lərini yaradır, `dim_date`-i hadisə tarixlərinin aralığı üzrə doldurur və parametrli SQLAlchemy əmrləri ilə DuckDB-yə yükləyir. Faktdakı `person_sk` hadisə tarixinə uyğun SCD2 versiyasına bağlanır.

| Cədvəl | Sətir sayı |
|---|---:|
| `dim_date` | 332 |
| `dim_branch` | 3 |
| `dim_item` | 300 |
| `dim_person` | 848 (SCD2 versiyaları daxil) |
| `stg_person_change` | 56 (mənbə dəyişiklik sətirləri) |
| `fact_event` | 25,000 |

Generator domeni **kitabxana**, filialları **Nərimanov, Səbail, Yasamal** verdi.

## Analitik sorğular

`queries/` qovluğunda hər analitik tapşırıq üçün ayrıca SQL var:

1. Aylıq filial hadisəsi və gəliri — CTE.
2. Aylıq ən çox gəlir gətirən elementlər — `RANK()`, bərabər nəticələr saxlanır.
3. Filial üzrə aylıq hadisə artımı — `LAG()`.
4. İstifadə olunmamış elementlər — `NOT EXISTS` anti-join.
5. Şəxsin tarixi filialı (SCD2) ilə cari filialı (SCD1) üzrə gəlir fərqi.
6. Ən çox dəyişiklik olan şəxsin bütün versiyaları — `RANK()` ilə seçim.
7. İstifadə olunmamış element axtarışının indeksdən əvvəl/sonra `EXPLAIN ANALYZE` ölçməsi.

### Nəticələrin ilk sətirləri

- **Aylıq filial gəliri:** Nərimanov, 2026-01 — 704 hadisə, 35,235.91; Səbail — 776 hadisə, 41,035.65; Yasamal — 762 hadisə, 39,728.36.
- **Yanvar top-3 element:** kitab_209 — 1,446.90 (1-ci); kitab_59 — 1,373.05 (2-ci); kitab_62 — 1,349.95 (3-cü).
- **Aylıq artım:** Nərimanov, 2026-01 — 704 hadisə, əvvəlki ay yoxdur; 2026-02 — 772 hadisə, 9.66% artım.
- **İstifadə olunmamış elementlər:** nəticə boşdur; generatorun bu ID üçün yaratdığı 300 elementin hamısı ən azı bir hadisədə istifadə olunub.
- **SCD2/SCD1 gəlir fərqi:** Nərimanov 446,435.27 / 456,424.24 (fərq +9,988.97); Səbail 394,023.00 / 391,229.81 (-2,793.19); Yasamal 443,820.61 / 436,624.83 (-7,195.78).
- **Ən çox dəyişmiş şəxs:** `person_id=30`, iki mənbə dəyişikliyi; versiyalar Yasamal/standart → Səbail/standart → Nərimanov/premium-dur.
- **İndeks ölçməsi:** anti-join üçün indeksdən əvvəl 0.0026 s, sonra 0.0018 s göstərildi. Hər iki planda `fact_event` sequential scan edildi; dataset kiçik olduğundan bu bir ölçmə indeksdən sürətlənmə nəticəsi çıxarmaq üçün yetərli deyil.

## SQL injection və alət

`injection_demo.py` yalnız bu repozitoriyanın lokal DuckDB bazasında sətir birləşdirməsi ilə qurulan təhlükəli sorğunu parametrli sorğu ilə müqayisə edir. Injection mətni təhlükəli sorğuda şərti doğru edib bütün filialları qaytarır; parametrli variant isə mətni filial adı kimi axtarır və sətir qaytarmır.

**İstifadə olunan məsləhətlər:** sxem Mermaid ilə kodlaşdırılıb; aylıq dəyişmə `LAG()` pəncərə funksiyası ilə hesablanıb. SQL üslubu və query planı lokal əmrlərlə yoxlanılır.

## Təqdimat üçün qalanlar

- Əl ilə çəkilmiş sxemin şəklini əlavə edin.
- `screenshots/` üçün terminalda `whoami`, tarix və ID görünən orijinal ekran görüntülərini əlavə edin.
- Sorğulardan birini yerində dəyişdirib nəticəsini izah etməyə hazır olun.
