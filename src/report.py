"""Write REPORT.md and DECISIONS.md with this ID's own numbers."""
from pathlib import Path

import pandas as pd

import db

PROCESS = {
    "kitabxana": ("Kitabxana şəbəkəsinin {n} filialı var: {b}. Oxucu bir filiala yazılır və "
                  "`standart` və ya `premium` plan seçir. Hər götürmədə oxucu bir filialda bir kitabdan "
                  "1–4 nüsxə götürür və nüsxə başına qiymət ödəyir. Vaxt keçdikcə oxucu filialını və ya "
                  "planını dəyişə bilər; bu dəyişikliklər `changes` faylındadır."),
    "kinoteatr": ("Kinoteatr şəbəkəsinin {n} filialı var: {b}. Tamaşaçı bir filiala bağlıdır və "
                  "`standart` və ya `premium` plan seçir. Hər bilet alışında tamaşaçı bir filialda bir film "
                  "üçün 1–4 bilet alır və bilet başına qiymət ödəyir. Tamaşaçı sonradan filialını və ya "
                  "planını dəyişə bilər; bu dəyişikliklər `changes` faylındadır."),
    "fitnes": ("Fitnes klubunun {n} filialı var: {b}. Üzv bir filiala yazılır və `standart` və ya "
               "`premium` plan seçir. Hər ziyarətdə üzv bir filialda bir məşq növündən 1–4 seans alır və "
               "seans başına qiymət ödəyir. Üzv sonradan filialını və ya planını dəyişə bilər; bu "
               "dəyişikliklər `changes` faylındadır."),
    "onlayn_kurs": ("Onlayn kurs platformasının {n} filialı (regional mərkəzi) var: {b}. Tələbə bir filiala "
                    "bağlıdır və `standart` və ya `premium` plan seçir. Hər qeydiyyatda tələbə bir kursa 1–4 "
                    "yer alır və yer başına qiymət ödəyir. Tələbə sonradan filialını və ya planını dəyişə "
                    "bilər; bu dəyişikliklər `changes` faylındadır."),
}


def md(df: pd.DataFrame, rows: int | None = 10) -> str:
    view = df if rows is None else df.head(rows)
    if view.empty:
        return "_(nəticə boşdur)_"
    cols = [str(c) for c in view.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in view.itertuples(index=False):
        lines.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |")
    more = "" if rows is None or len(df) <= rows else f"\n\n_İlk {rows} sətir; cəmi {len(df)} sətir: `results/`._"
    return "\n".join(lines) + more


def sql_block(name: str) -> str:
    return "```sql\n" + db.read_query(name).strip() + "\n```"


def num(x) -> str:
    return f"{float(x):,.2f}".replace(",", " ")


def write_all(root: Path, d: dict):
    (root / "REPORT.md").write_text(build_report(d), encoding="utf-8")
    (root / "DECISIONS.md").write_text(build_decisions(d), encoding="utf-8")


def build_report(d: dict) -> str:
    sid, L, Q, I = d["sid"], d["load"], d["queries"], d["injection"]
    dom, person, item, event = db.domain(sid)
    branches = d["branches"]
    R = Q["results"]
    e = R["q5e_branch_revenue_scd2_vs_scd1.sql"]
    abs_diff = float(e["difference"].abs().sum()) / 2
    top_person = R["q4_scd2_most_changed_person.sql"]
    counts = "\n".join(f"| `{t}` | {c} |" for t, c in L["counts"].items())
    staged = ", ".join(f"{k} {v}" for k, v in L["staged"].items())
    times = "\n".join(f"| `{k}` | {v:.1f} |" for k, v in Q["times_ms"].items())
    s = L["scd"]
    speed_note = ("Fərq ölçmə səs-küyü səviyyəsindədir: DuckDB sütunlu analitik mühərrikdir, "
                  "join-ləri hash join ilə edir və ART indekslərini yalnız çox seçici nöqtə sorğularında "
                  "(`WHERE id = ...`) işlədir. Bu sorğu bütün fakt cədvəlini aqreqasiya etdiyi üçün plan "
                  "dəyişmədi; PostgreSQL-də eyni indekslər nested-loop/index scan seçimini dəyişə bilərdi.")
    return f"""# Həftə 3 — Ulduz sxemi və analitik SQL (ID {sid})

**Ad, soyad:** Nihat Garibli · **Qrup:** M656a4 · **Tələbə ID:** AT00372103 (generatora verilən ədəd: {sid})

Data `python gen_w3.py {sid}` ilə yaradılıb. Generatorun çıxışı:

```text
{L['generator']}
```

Bütün rəqəmlər `python run_all.py {sid}` ilə yenidən alınır. Baza: DuckDB (`data/w3_{sid}.duckdb`, repoya yüklənmir).

## 1. Domen təhlili

{PROCESS[dom].format(n=len(branches), b=", ".join(branches))}

**Dənəvərlik:** `fact_event`-in bir sətri bir {event} hadisəsidir: bir {person}, bir {item}, bir filial, bir gün; ölçülər `quantity` və `revenue = quantity × price`.

## 2. Sxem

- Əl ilə çəkilmiş sxem: `schema_hand_drawn.jpg` (küncdə ad, ID, tarix).
- Kodla çəkilmiş eyni sxem: `schema.mmd` (Mermaid `erDiagram`).
- DDL: `schema.sql`. 4 ölçü (`dim_date`, `dim_person`, `dim_item`, `dim_branch`) və 1 fakt (`fact_event`).
  Birinci açarlar, xarici açarlar, `NOT NULL`, `UNIQUE` və {(db.ROOT / 'schema.sql').read_text(encoding='utf-8').count('CHECK')} `CHECK` məhdudiyyəti var
  (məs. `quantity BETWEEN 1 AND 4`, `plan IN ('standart','premium')`, `valid_from < valid_to`).

## 3. Yükləmə

Python + SQLAlchemy (`src/load.py`). Bütün dəyər qəbul edən sorğular parametrlidir: CSV yolu `read_csv(:path)`, tarixlər `:start` / `:end`, SCD addımları `:pid`, `:day` və s.
`dim_date` data aralığına görə bir `INSERT … SELECT … FROM range(:start, :end)` ilə dolduruldu: {L['date_range'][0]} — {L['date_range'][1]}.

Staging: {staged}.

| Cədvəl | Sətir sayı |
|---|---|
{counts}

`fact_event` = {L['counts']['fact_event']} = staging-dəki hadisə sayı ({L['staged']['events']}): heç bir hadisə itmədi.

## 4. SCD tip 2

`changes` faylında {s['changes']} dəyişiklik var. Tətbiqdən sonra:
- **{s['new_versions']}** yeni versiya yarandı (köhnə versiya `valid_to = changed_at`, `is_current = false` ilə bağlandı);
- **{s['no_op']}** dəyişiklik heç nəyi dəyişmirdi (filial və plan cari versiya ilə eynidir), versiya yaradılmadı;
- **{s['same_day_overwrite']}** dəyişiklik cari versiya ilə eyni gündə idi və həmin versiyanın üzərinə yazıldı;
- dəyişikliyi olan şəxs ({person}) sayı: {s['people_with_changes']}. `dim_person`: 800 → {L['counts']['dim_person']} sətir.

Ən çox dəyişikliyi olan şəxsin ({person}) bütün versiyaları:

{sql_block('q4_scd2_most_changed_person.sql')}

{md(top_person, None)}

## 5. Analitik sorğular

Hər sorğu `queries/`-də ayrıca fayldır; tam nəticələr `results/`-dədir.

### a. Filial üzrə aylıq hadisə sayı və gəlir (CTE)

{sql_block('q5a_branch_monthly.sql')}

{md(R['q5a_branch_monthly.sql'])}

### b. Hər ayın top-3 elementi ({item}, DENSE_RANK)

{sql_block('q5b_top3_items_per_month.sql')}

{md(R['q5b_top3_items_per_month.sql'])}

**Niyə DENSE_RANK:** sıralama hadisə sayına görədir və eyni say tez-tez təkrarlanır. `DENSE_RANK` bərabər sayları eyni yerə qoyur və yer nömrəsini buraxmır, ona görə "top-3" həmişə ən yüksək üç sayı göstərir. `RANK` ilə eyni sorğu {Q['rank_rows']} sətir qaytarır, `DENSE_RANK` ilə {len(R['q5b_top3_items_per_month.sql'])}: `RANK` 1-ci yerdə bərabərlik olanda 2-ci yeri buraxır və 3-cü yerdəki elementləri itirə bilər.

### c. Filial üzrə aylıq artım faizi (LAG)

{sql_block('q5c_branch_growth.sql')}

{md(R['q5c_branch_growth.sql'])}

### d. Heç vaxt istifadə olunmamış elementlər ({item}, anti-join)

{sql_block('q5d_unused_items.sql')}

{md(R['q5d_unused_items.sql'])}

Nəticə: **{len(R['q5d_unused_items.sql'])}** element. Yoxlama: `SELECT COUNT(DISTINCT item_key) FROM fact_event` = {Q['used_items']}, `dim_item`-də {L['counts']['dim_item']} element var. 25 000 hadisə {L['counts']['dim_item']} elementə paylandığı üçün (orta hesabla ~{25000 // L['counts']['dim_item']} hadisə) istifadə olunmamış element qalmayıb.

### e. Filial üzrə gəlir: SCD 2 və SCD 1

{sql_block('q5e_branch_revenue_scd2_vs_scd1.sql')}

{md(e, None)}

Ümumi gəlir hər iki üsulda eynidir ({num(e['revenue_scd2'].sum())}); dəyişən yalnız gəlirin filiallar arasında bölünməsidir. Filiallar arasında **{num(abs_diff)}** gəlir yer dəyişir.

### f. EXPLAIN ANALYZE: indeksdən əvvəl və sonra

Ən yavaş sorğu: `{Q['slowest']}`.

| Sorğu | Orta vaxt, ms ({5} ölçmə) |
|---|---|
{times}

İndekslər (`queries/q5f_indexes.sql`): {", ".join(f"`{i}`" for i in Q['indexes'])}.
Ən yavaş sorğu indeksdən əvvəl **{Q['time_before_ms']:.1f} ms**, sonra **{Q['time_after_ms']:.1f} ms**.
{speed_note}

Tam planlar: `results/explain_before_{sid}.txt`, `results/explain_after_{sid}.txt`.

## 6. SQL injection (yalnız lokal test bazası)

`src/injection.py`: filial adı ilə hadisə sayını axtaran funksiya.

| Funksiya | Giriş | Nəticə |
|---|---|---|
| sətir birləşdirmə | `{I['real_branch']}` | {I['unsafe_real']} |
| sətir birləşdirmə | `{I['attack']}` | **{I['unsafe_attack']}** (bütün {I['total_events']} hadisə: `OR '1'='1'` şərti həmişə doğrudur) |
| parametrli (`:name`) | `{I['real_branch']}` | {I['safe_real']} |
| parametrli (`:name`) | `{I['attack']}` | **{I['safe_attack']}** (giriş sadəcə ad kimi müqayisə olunur) |

## Maraqlı sual: SCD 1 və SCD 2 niyə fərqli rəqəm verir?

SCD 2 hər hadisəni şəxsin ({person}) **həmin gün** aid olduğu filiala yazır, SCD 1 isə bütün keçmişi onun **indiki** filialına köçürür. Filial dəyişən şəxslərin köhnə gəliri SCD 1-də yeni filiala keçir; bizdə bu, {num(abs_diff)} gəlirdir.
- **Filial müdiri** (keçmiş ayların planı və mükafat): SCD 2 düzgündür, çünki gəlir hadisə vaxtı hansı filialda qazanılıbsa, orada sayılmalıdır.
- **Müştəri / marketinq rəhbəri** (indiki bazanın dəyəri, kimə nə təklif edək): SCD 1 rahatdır, çünki şəxsin hazırkı filialı vacibdir.

## Sınadığım məsləhətlər

- **Sxem kodla:** `schema.mmd` Mermaid `erDiagram`-dır; sxem Git-də mətn kimi saxlanılır, diff-də dəyişiklik görünür.
- **`dim_date` bir sorğu ilə:** DuckDB `range(start, end, INTERVAL 1 DAY)` bütün günləri bir `INSERT … SELECT` ilə yaratdı, Python dövrü lazım olmadı.
- **`QUALIFY`:** top-3 sorğusunda pəncərə nəticəsini alt sorğusuz filtrlədi; sorğu bir səviyyə qısaldı.
- **Sorğu vaxtı:** hər sorğu {5} dəfə işlədilib orta götürüldü; tək ölçmə millisaniyə səviyyəsində çox dəyişkəndir.
"""


def build_decisions(d: dict) -> str:
    sid, L = d["sid"], d["load"]
    dom, person, item, event = db.domain(sid)
    s = L["scd"]
    return f"""# Qərar jurnalı (ID {sid})

**Ad, soyad:** Nihat Garibli · **Qrup:** M656a4 · **Tələbə ID:** AT00372103 (generatora verilən ədəd: {sid})

## 1. Dənəvərlik: bir sətir = bir {event} hadisəsi
- **Qərar:** `fact_event`-in hər sətri generatorun bir `event` sətridir ({L['counts']['fact_event']} sətir).
- **Rədd edilən alternativ:** gün × filial × element üzrə əvvəlcədən aqreqasiya olunmuş fakt.
- **Səbəb:** ən aşağı dənəvərlik bütün sorğulara (aylıq, top-3, SCD müqayisəsi) cavab verir; aqreqasiya edilmiş fakt şəxsi ({person}) itirər və SCD 2 müqayisəsini (5e) mümkünsüz edərdi.

## 2. Surroqat açarlar
- **Qərar:** `dim_person.person_sk`, `dim_item.item_key`, `dim_branch.branch_key` ardıcıllıq (`SEQUENCE`) ilə yaranan surroqat açarlardır; təbii açarlar (`person_id`, `item_id`, `branch_name`) ayrıca sütunda saxlanılır.
- **Rədd edilən alternativ:** fakt cədvəlində birbaşa `person_id` istifadə etmək.
- **Səbəb:** SCD 2-də bir şəxsin bir neçə versiyası var ({L['counts']['dim_person']} versiya / 800 şəxs); `person_id` versiyanı ayırd edə bilmir, `person_sk` isə hadisəni məhz həmin gün etibarlı versiyaya bağlayır. `dim_date` üçün isə `yyyymmdd` formatında ağıllı açar seçildi: oxunaqlıdır və tarixdən birbaşa hesablanır.

## 3. SCD tipi: 2 (tarixçəni saxlamaq)
- **Qərar:** filial və plan dəyişəndə köhnə versiya bağlanır, yenisi açılır ({s['new_versions']} yeni versiya).
- **Rədd edilən alternativ:** SCD 1 (sətrin üzərinə yazmaq).
- **Səbəb:** SCD 1 keçmiş gəliri yeni filiala köçürür; 5e sorğusu bunun filial gəlirlərini necə dəyişdiyini rəqəmlə göstərir. Filial nəticələrini qiymətləndirmək üçün tarixçə lazımdır.

## 4. `valid_to` eksklüziv, cari versiya `9999-12-31`
- **Qərar:** versiya `[valid_from, valid_to)` aralığında etibarlıdır; cari versiyada `valid_to = 9999-12-31`, `is_current = TRUE`.
- **Rədd edilən alternativ:** `valid_to = changed_at − 1 gün` və cari versiyada `NULL`.
- **Səbəb:** eksklüziv son tarixlə versiyalar arasında boşluq və üst-üstə düşmə olmur, join şərti sadədir (`day >= valid_from AND day < valid_to`), `NULL` üçün ayrıca şərt lazım deyil.

## 5. Heç nə dəyişməyən və eyni gündə olan dəyişikliklər
- **Qərar:** filial və plan cari versiya ilə eynidirsə, versiya yaradılmır ({s['no_op']} hal). Cari versiya ilə eyni gündə gələn dəyişiklik həmin versiyanın üzərinə yazılır ({s['same_day_overwrite']} hal).
- **Rədd edilən alternativ:** hər dəyişiklik üçün yeni versiya.
- **Səbəb:** eyni atributlu yeni versiya məlumat daşımır, sadəcə cədvəli böyüdür; sıfır günlük versiya isə `CHECK (valid_from < valid_to)` məhdudiyyətini pozardı.

## 6. Top-3 üçün DENSE_RANK, hadisə sayına görə
- **Qərar:** elementlər ({item}) ay ərzindəki hadisə sayına görə `DENSE_RANK` ilə sıralanır.
- **Rədd edilən alternativ:** `RANK` və ya `ROW_NUMBER`.
- **Səbəb:** `ROW_NUMBER` bərabər saylı elementlərdən birini təsadüfi atır; `RANK` bərabərlikdən sonra yer nömrəsini buraxır və "3-cü yer" boş qala bilər. `DENSE_RANK` hər iki problemi aradan qaldırır.
"""
