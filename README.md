# de-w3 — Həftə 3: ulduz sxemi və analitik SQL

Python ilə Data Mühəndisliyi · AzTU · M656a4 · Baza: DuckDB

## İşə salmaq

```bash
pip install duckdb sqlalchemy duckdb-engine pandas
python run_all.py <ID>
```

`run_all.py` datanı `gen_w3.py <ID>` ilə `data/`-da yaradır, bazanı sıfırdan qurur və bütün
tapşırıqları icra edir. Xam data və `.duckdb` faylı repoya yüklənmir.

| Tapşırıq | Fayl |
|---|---|
| 2. Sxem | `schema.sql` (DDL), `schema.mmd` (Mermaid), `schema_hand_drawn.jpg` (əl ilə) |
| 3. Yükləmə (SQLAlchemy, parametrli) | `src/load.py` |
| 4. SCD tip 2 | `src/scd2.py`, `queries/q4_scd2_most_changed_person.sql` |
| 5. Analitik sorğular | `queries/q5a…q5f`, `src/queries.py` |
| 6. SQL injection | `src/injection.py` |
| Hesabat | `REPORT.md`, `DECISIONS.md` (`src/report.py` ilə yaranır) |

İstənilən sorğunu bazada işə salmaq üçün:

```bash
python src/sql.py <ID> queries/q5b_top3_items_per_month.sql
python src/sql.py <ID> "SELECT COUNT(*) FROM fact_event"
```

Ekran görüntüləri üçün: `./show.ps1 <ID> <addım>` (`whoami`, `date` və ID-ni çıxışın başında göstərir), şəkillər `screenshots/` qovluğundadır.
