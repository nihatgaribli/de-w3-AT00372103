# Həftə 3 — Ulduz sxemi və analitik SQL (ID 372103)

**Ad, soyad:** Nihat Garibli · **Qrup:** M656a4 · **Tələbə ID:** AT00372103 (generatora verilən ədəd: 372103)

Data `python gen_w3.py 372103` ilə yaradılıb. Generatorun çıxışı:

```text
Domen: onlayn_kurs (tələbə, kurs, qeydiyyat); filiallar: ['Yasamal', 'Binəqədi', 'Xətai']
```

Bütün rəqəmlər `python run_all.py 372103` ilə yenidən alınır. Baza: DuckDB (`data/w3_372103.duckdb`, repoya yüklənmir).

## 1. Domen təhlili

Onlayn kurs platformasının 3 filialı (regional mərkəzi) var: Yasamal, Binəqədi, Xətai. Tələbə bir filiala bağlıdır və `standart` və ya `premium` plan seçir. Hər qeydiyyatda tələbə bir kursa 1–4 yer alır və yer başına qiymət ödəyir. Tələbə sonradan filialını və ya planını dəyişə bilər; bu dəyişikliklər `changes` faylındadır.

**Dənəvərlik:** `fact_event`-in bir sətri bir qeydiyyat hadisəsidir: bir tələbə, bir kurs, bir filial, bir gün; ölçülər `quantity` və `revenue = quantity × price`.

## 2. Sxem

- Əl ilə çəkilmiş sxem: `schema_hand_drawn.jpg` (küncdə ad, ID, tarix).
- Kodla çəkilmiş eyni sxem: `schema.mmd` (Mermaid `erDiagram`).
- DDL: `schema.sql`. 4 ölçü (`dim_date`, `dim_person`, `dim_item`, `dim_branch`) və 1 fakt (`fact_event`).
  Birinci açarlar, xarici açarlar, `NOT NULL`, `UNIQUE` və 11 `CHECK` məhdudiyyəti var
  (məs. `quantity BETWEEN 1 AND 4`, `plan IN ('standart','premium')`, `valid_from < valid_to`).

## 3. Yükləmə

Python + SQLAlchemy (`src/load.py`). Bütün dəyər qəbul edən sorğular parametrlidir: CSV yolu `read_csv(:path)`, tarixlər `:start` / `:end`, SCD addımları `:pid`, `:day` və s.
`dim_date` data aralığına görə bir `INSERT … SELECT … FROM range(:start, :end)` ilə dolduruldu: 2026-01-01 — 2026-11-28.

Staging: people 800, items 300, events 25000, changes 53.

| Cədvəl | Sətir sayı |
|---|---|
| `dim_date` | 332 |
| `dim_branch` | 3 |
| `dim_item` | 300 |
| `dim_person` | 846 |
| `fact_event` | 25000 |

`fact_event` = 25000 = staging-dəki hadisə sayı (25000): heç bir hadisə itmədi.

## 4. SCD tip 2

`changes` faylında 53 dəyişiklik var. Tətbiqdən sonra:
- **46** yeni versiya yarandı (köhnə versiya `valid_to = changed_at`, `is_current = false` ilə bağlandı);
- **7** dəyişiklik heç nəyi dəyişmirdi (filial və plan cari versiya ilə eynidir), versiya yaradılmadı;
- **0** dəyişiklik cari versiya ilə eyni gündə idi və həmin versiyanın üzərinə yazıldı;
- dəyişikliyi olan şəxs (tələbə) sayı: 44. `dim_person`: 800 → 846 sətir.

Ən çox dəyişikliyi olan şəxsin (tələbə) bütün versiyaları:

```sql
-- Task 4: all versions of the person with the most SCD2 versions.
-- Ties are broken by the smaller person_id.
WITH version_counts AS (
    SELECT person_id, COUNT(*) AS n_versions
    FROM dim_person
    GROUP BY person_id
),
top_person AS (
    SELECT person_id
    FROM version_counts
    ORDER BY n_versions DESC, person_id
    LIMIT 1
)
SELECT p.person_sk, p.person_id, p.name, p.branch, p.plan,
       p.valid_from, p.valid_to, p.is_current
FROM dim_person AS p
JOIN top_person AS t ON t.person_id = p.person_id
ORDER BY p.valid_from
```

| person_sk | person_id | name | branch | plan | valid_from | valid_to | is_current |
|---|---|---|---|---|---|---|---|
| 29 | 29 | tələbə_29 | Binəqədi | premium | 2026-01-01 | 2026-08-01 | False |
| 821 | 29 | tələbə_29 | Yasamal | standart | 2026-08-01 | 2026-11-01 | False |
| 838 | 29 | tələbə_29 | Yasamal | premium | 2026-11-01 | 9999-12-31 | True |

## 5. Analitik sorğular

Hər sorğu `queries/`-də ayrıca fayldır; tam nəticələr `results/`-dədir.

### a. Filial üzrə aylıq hadisə sayı və gəlir (CTE)

```sql
-- Task 5a: events and revenue per branch per month (CTE).
-- Branch = where the event happened (fact_event.branch_key).
WITH monthly AS (
    SELECT b.branch_name, d.year, d.month,
           COUNT(*)       AS events,
           SUM(f.revenue) AS revenue
    FROM fact_event AS f
    JOIN dim_branch AS b ON b.branch_key = f.branch_key
    JOIN dim_date   AS d ON d.date_key = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT branch_name, year, month, events, revenue
FROM monthly
ORDER BY branch_name, year, month
```

| branch_name | year | month | events | revenue |
|---|---|---|---|---|
| Binəqədi | 2026 | 1 | 799 | 43164.50 |
| Binəqədi | 2026 | 2 | 763 | 42342.60 |
| Binəqədi | 2026 | 3 | 767 | 41289.25 |
| Binəqədi | 2026 | 4 | 802 | 43498.80 |
| Binəqədi | 2026 | 5 | 780 | 42041.34 |
| Binəqədi | 2026 | 6 | 754 | 42169.99 |
| Binəqədi | 2026 | 7 | 733 | 38393.75 |
| Binəqədi | 2026 | 8 | 728 | 39659.93 |
| Binəqədi | 2026 | 9 | 755 | 41298.74 |
| Binəqədi | 2026 | 10 | 749 | 40645.93 |

_İlk 10 sətir; cəmi 33 sətir: `results/`._

### b. Hər ayın top-3 elementi (kurs, DENSE_RANK)

```sql
-- Task 5b: top-3 items of every month by number of events.
-- DENSE_RANK: items with equal counts share a rank and no rank number is skipped,
-- so "top-3" always means the three highest counts, ties included.
-- QUALIFY filters on the window result without a subquery (DuckDB).
WITH item_month AS (
    SELECT d.year, d.month, i.title,
           COUNT(*)       AS events,
           SUM(f.revenue) AS revenue
    FROM fact_event AS f
    JOIN dim_item AS i ON i.item_key = f.item_key
    JOIN dim_date AS d ON d.date_key = f.date_key
    GROUP BY d.year, d.month, i.title
)
SELECT year, month, title, events, revenue,
       DENSE_RANK() OVER (PARTITION BY year, month ORDER BY events DESC) AS rnk
FROM item_month
QUALIFY rnk <= 3
ORDER BY year, month, rnk, title
```

| year | month | title | events | revenue | rnk |
|---|---|---|---|---|---|
| 2026 | 1 | kurs_129 | 14 | 492.69 | 1 |
| 2026 | 1 | kurs_172 | 14 | 1206.20 | 1 |
| 2026 | 1 | kurs_192 | 14 | 986.00 | 1 |
| 2026 | 1 | kurs_78 | 14 | 606.43 | 1 |
| 2026 | 1 | kurs_107 | 13 | 80.96 | 2 |
| 2026 | 1 | kurs_138 | 13 | 179.80 | 2 |
| 2026 | 1 | kurs_186 | 13 | 376.25 | 2 |
| 2026 | 1 | kurs_203 | 13 | 321.30 | 2 |
| 2026 | 1 | kurs_206 | 13 | 69.44 | 2 |
| 2026 | 1 | kurs_234 | 13 | 698.82 | 2 |

_İlk 10 sətir; cəmi 131 sətir: `results/`._

**Niyə DENSE_RANK:** sıralama hadisə sayına görədir və eyni say tez-tez təkrarlanır. `DENSE_RANK` bərabər sayları eyni yerə qoyur və yer nömrəsini buraxmır, ona görə "top-3" həmişə ən yüksək üç sayı göstərir. `RANK` ilə eyni sorğu 46 sətir qaytarır, `DENSE_RANK` ilə 131: `RANK` 1-ci yerdə bərabərlik olanda 2-ci yeri buraxır və 3-cü yerdəki elementləri itirə bilər.

### c. Filial üzrə aylıq artım faizi (LAG)

```sql
-- Task 5c: month-over-month revenue growth per branch (LAG).
-- The first month of each branch has no previous month, so growth is NULL.
WITH monthly AS (
    SELECT b.branch_name, d.year, d.month, SUM(f.revenue) AS revenue
    FROM fact_event AS f
    JOIN dim_branch AS b ON b.branch_key = f.branch_key
    JOIN dim_date   AS d ON d.date_key = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT branch_name, year, month, revenue,
       LAG(revenue) OVER w AS prev_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER w) / LAG(revenue) OVER w, 2) AS growth_pct
FROM monthly
WINDOW w AS (PARTITION BY branch_name ORDER BY year, month)
ORDER BY branch_name, year, month
```

| branch_name | year | month | revenue | prev_revenue | growth_pct |
|---|---|---|---|---|---|
| Binəqədi | 2026 | 1 | 43164.50 |  |  |
| Binəqədi | 2026 | 2 | 42342.60 | 43164.50 | -1.9 |
| Binəqədi | 2026 | 3 | 41289.25 | 42342.60 | -2.49 |
| Binəqədi | 2026 | 4 | 43498.80 | 41289.25 | 5.35 |
| Binəqədi | 2026 | 5 | 42041.34 | 43498.80 | -3.35 |
| Binəqədi | 2026 | 6 | 42169.99 | 42041.34 | 0.31 |
| Binəqədi | 2026 | 7 | 38393.75 | 42169.99 | -8.95 |
| Binəqədi | 2026 | 8 | 39659.93 | 38393.75 | 3.3 |
| Binəqədi | 2026 | 9 | 41298.74 | 39659.93 | 4.13 |
| Binəqədi | 2026 | 10 | 40645.93 | 41298.74 | -1.58 |

_İlk 10 sətir; cəmi 33 sətir: `results/`._

### d. Heç vaxt istifadə olunmamış elementlər (kurs, anti-join)

```sql
-- Task 5d: items that never appear in fact_event (anti-join with NOT EXISTS).
SELECT i.item_id, i.title, i.category, i.price
FROM dim_item AS i
WHERE NOT EXISTS (
    SELECT 1 FROM fact_event AS f WHERE f.item_key = i.item_key
)
ORDER BY i.item_id
```

_(nəticə boşdur)_

Nəticə: **0** element. Yoxlama: `SELECT COUNT(DISTINCT item_key) FROM fact_event` = 300, `dim_item`-də 300 element var. 25 000 hadisə 300 elementə paylandığı üçün (orta hesabla ~83 hadisə) istifadə olunmamış element qalmayıb.

### e. Filial üzrə gəlir: SCD 2 və SCD 1

```sql
-- Task 5e: revenue per person's branch, two ways.
-- SCD2: the branch of the version valid on the event day (history as it was).
-- SCD1: the person's current branch for every event (history rewritten).
WITH scd2 AS (
    SELECT v.branch, SUM(f.revenue) AS revenue_scd2
    FROM fact_event AS f
    JOIN dim_person AS v ON v.person_sk = f.person_sk
    GROUP BY v.branch
),
scd1 AS (
    SELECT cur.branch, SUM(f.revenue) AS revenue_scd1
    FROM fact_event AS f
    JOIN dim_person AS v   ON v.person_sk = f.person_sk
    JOIN dim_person AS cur ON cur.person_id = v.person_id AND cur.is_current
    GROUP BY cur.branch
)
SELECT COALESCE(a.branch, b.branch) AS branch,
       a.revenue_scd2,
       b.revenue_scd1,
       b.revenue_scd1 - a.revenue_scd2 AS difference
FROM scd2 AS a
FULL JOIN scd1 AS b ON b.branch = a.branch
ORDER BY branch
```

| branch | revenue_scd2 | revenue_scd1 | difference |
|---|---|---|---|
| Binəqədi | 473089.55 | 474555.29 | 1465.74 |
| Xətai | 418602.66 | 425953.11 | 7350.45 |
| Yasamal | 471750.12 | 462933.93 | -8816.19 |

Ümumi gəlir hər iki üsulda eynidir (1 363 442.33); dəyişən yalnız gəlirin filiallar arasında bölünməsidir. Filiallar arasında **8 816.19** gəlir yer dəyişir.

### f. EXPLAIN ANALYZE: indeksdən əvvəl və sonra

Ən yavaş sorğu: `q5b_top3_items_per_month.sql`.

| Sorğu | Orta vaxt, ms (5 ölçmə) |
|---|---|
| `q4_scd2_most_changed_person.sql` | 2.6 |
| `q5a_branch_monthly.sql` | 8.0 |
| `q5b_top3_items_per_month.sql` | 18.1 |
| `q5c_branch_growth.sql` | 8.4 |
| `q5d_unused_items.sql` | 1.8 |
| `q5e_branch_revenue_scd2_vs_scd1.sql` | 4.5 |

İndekslər (`queries/q5f_indexes.sql`): `idx_fact_date`, `idx_fact_item`, `idx_fact_person`, `idx_person_id`.
Ən yavaş sorğu indeksdən əvvəl **14.9 ms**, sonra **13.7 ms**.
Fərq ölçmə səs-küyü səviyyəsindədir: DuckDB sütunlu analitik mühərrikdir, join-ləri hash join ilə edir və ART indekslərini yalnız çox seçici nöqtə sorğularında (`WHERE id = ...`) işlədir. Bu sorğu bütün fakt cədvəlini aqreqasiya etdiyi üçün plan dəyişmədi; PostgreSQL-də eyni indekslər nested-loop/index scan seçimini dəyişə bilərdi.

Tam planlar: `results/explain_before_372103.txt`, `results/explain_after_372103.txt`.

## 6. SQL injection (yalnız lokal test bazası)

`src/injection.py`: filial adı ilə hadisə sayını axtaran funksiya.

| Funksiya | Giriş | Nəticə |
|---|---|---|
| sətir birləşdirmə | `Binəqədi` | 8400 |
| sətir birləşdirmə | `x' OR '1'='1` | **25000** (bütün 25000 hadisə: `OR '1'='1'` şərti həmişə doğrudur) |
| parametrli (`:name`) | `Binəqədi` | 8400 |
| parametrli (`:name`) | `x' OR '1'='1` | **0** (giriş sadəcə ad kimi müqayisə olunur) |

## Maraqlı sual: SCD 1 və SCD 2 niyə fərqli rəqəm verir?

SCD 2 hər hadisəni şəxsin (tələbə) **həmin gün** aid olduğu filiala yazır, SCD 1 isə bütün keçmişi onun **indiki** filialına köçürür. Filial dəyişən şəxslərin köhnə gəliri SCD 1-də yeni filiala keçir; bizdə bu, 8 816.19 gəlirdir.
- **Filial müdiri** (keçmiş ayların planı və mükafat): SCD 2 düzgündür, çünki gəlir hadisə vaxtı hansı filialda qazanılıbsa, orada sayılmalıdır.
- **Müştəri / marketinq rəhbəri** (indiki bazanın dəyəri, kimə nə təklif edək): SCD 1 rahatdır, çünki şəxsin hazırkı filialı vacibdir.

## Sınadığım məsləhətlər

- **Sxem kodla:** `schema.mmd` Mermaid `erDiagram`-dır; sxem Git-də mətn kimi saxlanılır, diff-də dəyişiklik görünür.
- **`dim_date` bir sorğu ilə:** DuckDB `range(start, end, INTERVAL 1 DAY)` bütün günləri bir `INSERT … SELECT` ilə yaratdı, Python dövrü lazım olmadı.
- **`QUALIFY`:** top-3 sorğusunda pəncərə nəticəsini alt sorğusuz filtrlədi; sorğu bir səviyyə qısaldı.
- **Sorğu vaxtı:** hər sorğu 5 dəfə işlədilib orta götürüldü; tək ölçmə millisaniyə səviyyəsində çox dəyişkəndir.
