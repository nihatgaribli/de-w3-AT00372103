# Süni intellektdən istifadə

Bu işdə **Claude** (Anthropic, Claude Code) köməkçi kimi istifadə olunub.

**Harada və necə:**
- `schema.sql`, `schema.mmd`, `src/` (yükləmə, SCD 2, sorğuların icrası, injection nümayişi) və `queries/` qovluğundakı SQL sorğularının ilkin variantı Claude ilə yazılıb.
- `REPORT.md` və `DECISIONS.md` `src/report.py` ilə avtomatik yaranır; şablon Claude ilə hazırlanıb, rəqəmlər skript tərəfindən mənim bazamdan hesablanır.
- Dizayn qərarları (dənəvərlik, surroqat açar, SCD tipi, DENSE_RANK seçimi) Claude ilə müzakirə olunub və `DECISIONS.md`-də əsaslandırılıb.

**Mən nə etdim:**
- Datanı öz ID-mlə yaratdım, bazanı öz kompüterimdə qurdum və nəticələri yoxladım.
- Ulduz sxemini kağızda əl ilə çəkdim (`schema_hand_drawn.jpg`).
- Hər sorğunu oxudum və izah edə bilirəm: CTE, `DENSE_RANK` + `QUALIFY`, `LAG`, `NOT EXISTS` ilə anti-join, SCD 2-nin necə işlədiyi və SQL injection-un niyə parametrli sorğu ilə işləmədiyi.
- Ekran görüntüləri mənim kompüterimdə, mənim terminalımda skriptlər işə salınarkən çəkilib (Claude-un köməyi ilə).
