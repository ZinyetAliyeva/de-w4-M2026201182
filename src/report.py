"""Generate evidence-based Azerbaijani report from executed pipeline."""
import re
import sqlite3
from src.extract import ROOT, STUDENT_ID
from src.load import DB


def main():
    path = ROOT / "logs" / "pipeline.log"
    lines = path.read_text(encoding="utf-8").splitlines()
    requests = [x for x in lines if "event=request " in x]
    statuses = [re.search(r"status=(\S+)", x).group(1) for x in requests]
    retry = [x for x in lines if "event=retry " in x]
    waits = [float(re.search(r"wait_seconds=([\d.]+)", x).group(1)) for x in retry]
    extraction = [x for x in lines if "event=extract " in x]
    proof = [x for x in lines if "event=idempotence " in x]
    with sqlite3.connect(DB) as conn:
        total = conn.execute("SELECT COUNT(*) FROM gold_readings").fetchone()[0]
        best = conn.execute("""SELECT sensor, day, hours_pm25_gt35 FROM gold_readings
                              ORDER BY hours_pm25_gt35 DESC, sensor, day LIMIT 1""").fetchone()
        cities = conn.execute("SELECT DISTINCT city FROM gold_readings ORDER BY city").fetchall()
        by_day = conn.execute("SELECT day, COUNT(*) FROM gold_readings GROUP BY day ORDER BY day").fetchall()
    if not best or not extraction or not proof:
        raise RuntimeError("Execute backfill and idempotence proof first")
    output = [
        "# Həftə 4 — İcra hesabatı",
        f"**Tələbə:** Zinyət Əliyeva | **ID:** {STUDENT_ID}",
        "## Mənbə",
        "Aşağıdakı göstəricilər [logs/pipeline.log](logs/pipeline.log) və SQLite Gold cədvəlindən avtomatik hesablanıb. API xətaları təsadüfi olduğundan təkrar icrada dəyişə bilər.",
        f"- Şəhər: {', '.join(row[0] for row in cities)}",
        f"- Cəmi pipeline HTTP sorğu cəhdi: {len(requests)}",
        f"- HTTP 200: {statuses.count('200')}",
        f"- HTTP 429: {statuses.count('429')}",
        f"- HTTP 503: {statuses.count('503')}",
        f"- Şəbəkə/timeout xətası: {statuses.count('network_error')}",
        f"- Təkrar cəhd: {len(retry)}",
        f"- Ən uzun planlaşdırılmış gözləmə: {max(waits, default=0):.3f} saniyə",
        f"- Gold sətirləri: {total}",
        f"- Həddi ən çox aşan sensor: {best[0]}, tarix: {best[1]}, PM2.5 > 35: {best[2]} saat.",
        "## Günlər üzrə Gold",
        "| Tarix | Sensor sayı |", "|---|---:|",
    ]
    output.extend(f"| {d} | {n} |" for d, n in by_day)
    output += ["## Səhifələmə sübutu", "Son uğurlu extract qeydi:", "", "~~~text", extraction[-1], "~~~", 
               "## İdempotentlik sübutu", "", "~~~text", proof[-1], "~~~",
               "## Airflow və ekran sübutu",
               "Airflow run statuslarını və qrafı ayrıca yoxlamaq lazımdır. Bu hesabat yalnız yuxarıdakı log və SQLite məlumatını təsdiqləyir."]
    (ROOT / "REPORT.md").write_text("\n".join(output) + "\n", encoding="utf-8")
    print("\n".join(output))


if __name__ == "__main__":
    main()
