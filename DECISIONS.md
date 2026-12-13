# Qərar jurnalı

## 1. Fakt dənəvərliyi

`fact_event` cədvəlində bir sətir generatorun yaratdığı bir hadisədir (`event_id`). Məbləğ `quantity * unit_price` hesablanır. Gün/filial üzrə əvvəlcədən aqreqasiya etmədim: bu, gündəlik sətirləri itirər və sonrakı analitik qruplaşdırmaları məhdudlaşdırardı.

## 2. Ölçü açarları

Ölçülərdə texniki tam ədəd surrogate açarlar istifadə olunur; mənbə identifikatorları (`person_id`, `source_item_id`) ayrıca saxlanılır. Şəxs üçün `person_sk` hər SCD2 versiyasına ayrıdır. Təbii mənbə ID-sini birbaşa fakt xarici açarı etmək ilkin alternativ idi, amma bu, tarixi versiyaları fərqləndirməzdi.

## 3. SCD strategiyası

Şəxs ölçüsü Type 2-dir: dəyişiklik tarixində əvvəlki versiya bağlanır, yeni versiya açılır; tarix intervalları `[valid_from, valid_to)` kimi şərh edilir. Eyni şəxs və gün üçün bir neçə dəyişiklik varsa, CSV-də sonuncu sətir qalib gəlir. Type 1 seçilmədi, çünki əvvəlki filial/plana görə tarixi hesabat aparmaq mümkün olmazdı.

## 4. Tarix və gəlir

`dim_date` hadisə tarixlərinin minimum və maksimumu arasındakı bütün günləri saxlayır. Hadisə filialı (`event_branch_sk`) və şəxsin həmin tarixdəki filialı ayrı saxlanılır: tapşırığın SCD2/SCD1 müqayisəsi şəxsin filialuna əsaslanır. Gəlir hadisə zamanı item qiymətinin fakt cədvəlində saxlanmış snapshot-ı ilə hesablanır.

## 5. Top-3 sıralaması

`RANK()` seçilib. Üçüncü yerdə eyni gəlirli elementlər olduqda hamısı göstərilir; buna görə bəzi aylarda nəticə üç sətirdən çox ola bilər. `ROW_NUMBER()` nəticəni dəqiq üç sətirlə məhdudlaşdırardı, lakin bərabər nəticələrin fərqini gizlədərdi.

## 6. Mühərrik və indeks

DuckDB seçilib ki, ayrıca server qurulmadan lokal, təkrarlana bilən tapşırıq işləsin. `fact_event(item_sk)` indeksi yaradılır və anti-join sorğusu indeksdən əvvəl/sonra `EXPLAIN ANALYZE` ilə ölçülür. Kiçik lokal datasetdə indeksin sürət qazandıracağı əvvəlcədən fərz edilmir; plan və faktiki vaxt hesabatda olduğu kimi qeyd edilməlidir.
