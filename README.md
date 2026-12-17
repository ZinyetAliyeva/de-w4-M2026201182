# Həftə 4 — Etibarsız API-dən idempotent pipeline

**Tələbə:** Zinyət Əliyeva | **ID:** M2026201182 | **Qrup:** M656a

Fərdi mock API → Bronze JSON → Silver Parquet → Gold Parquet → SQLite upsert.

## Quraşdırma və icra

Python 3.11 tövsiyə edilir. Repository qovluğunda:

~~~bash
python -m pip install -r requirements.txt
python mock_api_w4.py 2026201182
~~~

API serverini işlək saxlayıb yeni terminal açın:

~~~bash
python -m src.pipeline run 2026-11-03
python -m src.pipeline backfill 2026-11-01 2026-11-07
python -m src.pipeline prove 2026-11-03
python -m src.report
~~~

**ID qeydi:** təqdim edilən mock API int() qəbul etdiyindən serverə M olmadan 2026201182 ötürülür. Repository və DAG tam M2026201182 ID-sini saxlayır.

Həqiqi sınaq nəticələri: [REPORT.md](REPORT.md) və [logs/pipeline.log](logs/pipeline.log).
[GitHub Actions yoxlaması](https://github.com/ZinyetAliyeva/de-w4-M2026201182/actions/runs/50029683328).

## Airflow 2.10.5 (Linux/WSL2)

API ayrıca terminalda işləməlidir. Airflow əmrlərini layihə kökündə Linux və ya WSL2 terminalında icra edin.

~~~bash
python -m pip install "apache-airflow==2.10.5" --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt"
python -m pip install -r requirements.txt
export AIRFLOW_HOME="$HOME/airflow-week4"
export AIRFLOW__CORE__DAGS_FOLDER="$(pwd)/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__EXECUTOR=SequentialExecutor
export PYTHONPATH="$(pwd)"
airflow db migrate
airflow dags backfill week4_M2026201182 -s 2026-11-01 -e 2026-11-07
airflow standalone
~~~

Airflow UI: http://localhost:8080 . Quraşdırma şifrəsi terminalda göstərilir; onu repozitoriyaya yükləməyin. Scheduler DAG-ı metadata bazasına qeyd etdikdən sonra UI-da run siyahısını açın və ya ayrıca terminalda `airflow dags list-runs -d week4_M2026201182` icra edin. GitHub Actions-da scheduler olmadan backfill statusları birbaşa DagRun metadata-sından yoxlanılır.

## Müdafiədə nə izah etmək lazımdır?

- Retry: 429 və 503 müvəqqəti xətaları; timeout, backoff, jitter və Retry-After.
- Bronze xam API cavabıdır; Silver düzgün tiplənmiş təmiz data; Gold sensor/gün üzrə aqreqatdır.
- SQLite composite primary key (sensor, day) və ON CONFLICT DO UPDATE eyni sətrin təkrar əlavə olunmasına mane olur.
- Airflow DAG: extract → transform → load, {{ ds }} məntiqi tarixi bildirir.
- `MAX_ATTEMPTS`, `BACKOFF_BASE`, `BACKOFF_CAP` mühit dəyişənləri ilə retry parametrləri dəyişdirilə bilir.

## Ekran sübutu

[screenshots/README.md](screenshots/README.md) real terminal və Airflow ekran görüntülərinin siyahısını verir. Şəxsi kompüterdə görüntülər hələ əlavə edilməyib. GitHub Actions logları şəxsi terminal screenshot-u ilə eyni deyil.

[Qərar jurnalı](DECISIONS.md) · [AI istifadəsi](AI_USAGE.md)
