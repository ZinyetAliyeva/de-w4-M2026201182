# Qərar jurnalı — M2026201182

| Qərar | Seçilən üsul | Rədd edilən alternativ | Səbəb |
|---|---|---|---|
| Retry sayı və gecikmə | Maksimum 8 cəhd, 10 saniyə timeout, eksponensial full jitter, 30 saniyə backoff həddi, Retry-After minimum həddi | Sabit 2 saniyə sonsuz retry | 429/503 və şəbəkə xətalarında bərpa; server yükü və sonsuz dövr riskini azaldır. |
| İdempotentlik | SQLite, PRIMARY KEY(sensor, day), ON CONFLICT DO UPDATE | Sadəcə INSERT, əvvəlcə bütün cədvəli silmək | Təkrar icra yeni dublikat yaratmır və digər günlərin məlumatı qorunur. |
| Partisiyalama | Bronze, Silver, Gold ayrılıqda YYYY-MM-DD qovluqları | Bütün tarixlərin eyni JSON/Parquet faylında toplanması | Hər gün müstəqil təkrar işlənə bilir; geriyə tarixlə icra və araşdırma sadələşir. |
| Səhifələmə | 20 elementlə generator, son qısa və ya boş səhifəyə qədər | Yalnız ilk səhifəni oxumaq və ya sabit səhifə sayı | Sensor sayı fərdi olduğundan son səhifəni məlumatın uzunluğundan müəyyən edirik. |
| Təqdim edilmiş mock API | Orijinal faylı dəyişmədən `2026201182` ədədi arqumentini ötürürəm, repozitoriya və DAG-da `M2026201182` saxlayıram | `M2026201182` sətrini birbaşa int() çağırışına göndərmək | Müəllimin skripti int(sys.argv[1]) istifadə edir, M prefiksi ilə işə düşmür. |

Parametrlər müzakirə və şifahi müdafiə zamanı MAX_ATTEMPTS, BACKOFF_BASE və BACKOFF_CAP dəyişənləri ilə dəyişdirilə bilər.
