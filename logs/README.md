# Pipeline logları

`python -m src.pipeline backfill 2026-11-01 2026-11-07` və `python -m src.pipeline prove 2026-11-03` icra ediləndə `pipeline.log` avtomatik yaranır.

Logda hər sorğunun statusu, retry və gözləmə müddəti, mərhələlərin və idempotentlik yoxlamasının nəticəsi qeyd olunur. `python -m src.report` həmin logdan REPORT.md yaradır. İcra olunmamış log sübut kimi göstərilmir.
