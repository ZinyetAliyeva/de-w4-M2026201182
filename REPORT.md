# Həftə 4 — İcra hesabatı
**Tələbə:** Zinyət Əliyeva | **ID:** M2026201182
## Mənbə
Aşağıdakı göstəricilər [logs/pipeline.log](logs/pipeline.log) və SQLite Gold cədvəlindən avtomatik hesablanıb. API xətaları təsadüfi olduğundan təkrar icrada dəyişə bilər.
- Şəhər: Naxçıvan
- Cəmi pipeline HTTP sorğu cəhdi: 76
- HTTP 200: 63
- HTTP 429: 3
- HTTP 503: 10
- Şəbəkə/timeout xətası: 0
- Təkrar cəhd: 13
- Ən uzun planlaşdırılmış gözləmə: 2.000 saniyə
- Gold sətirləri: 35
- Həddi ən çox aşan sensor: S95-4, tarix: 2026-11-07, PM2.5 > 35: 11 saat.
## Günlər üzrə Gold
| Tarix | Sensor sayı |
|---|---:|
| 2026-11-01 | 5 |
| 2026-11-02 | 5 |
| 2026-11-03 | 5 |
| 2026-11-04 | 5 |
| 2026-11-05 | 5 |
| 2026-11-06 | 5 |
| 2026-11-07 | 5 |
## Səhifələmə sübutu
Son uğurlu extract qeydi:

~~~text
2026-12-17 10:17:46,989 INFO event=extract student_id=M2026201182 date=2026-11-03 city=Naxçıvan rows=120 data_pages=6 successful_pages=7
~~~
## İdempotentlik sübutu

~~~text
2026-12-17 10:17:46,993 INFO event=idempotence date=2026-11-03 count_first=35 count_second=35 pass=True
~~~
## Airflow və ekran sübutu
2026-11-01 – 2026-11-07 üçün Airflow backfill faktiki olaraq icra edilib. [Airflow icra logu](logs/airflow_backfill.log) hər 7 DAG run-ın success olduğunu, 21 task-ın uğurlu və 0 task-ın uğursuz olduğunu göstərir. İlk CI işində son `airflow dags list-runs` yoxlama əmri metadata dag cədvəlində qeyd olmadığına görə uğursuz oldu; DAG backfill-in özü uğurla tamamlanıb. Yoxlama əmri metadata cədvəlindən birbaşa status oxuyacaq formada düzəldilib. Ekran görüntülərinin şəxsi kompüterdə alınması hələ tələb olunur.

## İcranın mənbəyi və API kəşfi
Bu log və hesabat GitHub Actions-da faktiki icra olunan [pipeline yoxlamasından](https://github.com/ZinyetAliyeva/de-w4-M2026201182/actions/runs/50029683328/job/154223909687) götürülüb; tələbənin şəxsi kompüterində çəkilmiş terminal ekranı deyil.

Gündə 5 × 24 = 120 oxunuş var. per_page=20: altı dolu data səhifəsi, yeddinci boş sonlandırıcı sorğu. Statuslar: HTTP 200, 429, 503.

- curl -i ilə cavabın statusunu və başlıqlarını gördük; statusa görə retry qərarının niyə verildiyini aydınlaşdırır.
- Təqdim olunan mock API mənbəyini oxuduq: ID şəhər, sensorlar və məlumatı müəyyənləşdirir, xətalar isə random yaranır. Retry-After 429 üçün minimum iki saniyədir.

## Yekun CI təsdiqi
[İkinci GitHub Actions yoxlaması](https://github.com/ZinyetAliyeva/de-w4-M2026201182/actions/runs/50030226627) uğurla tamamlandı: pipeline job — success; airflow job — success; 7/7 backfill run və 21/21 task uğurlu. Sorğu/retry göstəriciləri yuxarıdakı ilkin pipeline loguna aiddir; təsadüfi API xətaları ikinci icrada dəyişə bilər.
