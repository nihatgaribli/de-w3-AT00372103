# Qərar jurnalı (ID 372103)

**Ad, soyad:** Nihat Garibli · **Qrup:** M656a4 · **Tələbə ID:** AT00372103 (generatora verilən ədəd: 372103)

## 1. Dənəvərlik: bir sətir = bir qeydiyyat hadisəsi
- **Qərar:** `fact_event`-in hər sətri generatorun bir `event` sətridir (25000 sətir).
- **Rədd edilən alternativ:** gün × filial × element üzrə əvvəlcədən aqreqasiya olunmuş fakt.
- **Səbəb:** ən aşağı dənəvərlik bütün sorğulara (aylıq, top-3, SCD müqayisəsi) cavab verir; aqreqasiya edilmiş fakt şəxsi (tələbə) itirər və SCD 2 müqayisəsini (5e) mümkünsüz edərdi.

## 2. Surroqat açarlar
- **Qərar:** `dim_person.person_sk`, `dim_item.item_key`, `dim_branch.branch_key` ardıcıllıq (`SEQUENCE`) ilə yaranan surroqat açarlardır; təbii açarlar (`person_id`, `item_id`, `branch_name`) ayrıca sütunda saxlanılır.
- **Rədd edilən alternativ:** fakt cədvəlində birbaşa `person_id` istifadə etmək.
- **Səbəb:** SCD 2-də bir şəxsin bir neçə versiyası var (846 versiya / 800 şəxs); `person_id` versiyanı ayırd edə bilmir, `person_sk` isə hadisəni məhz həmin gün etibarlı versiyaya bağlayır. `dim_date` üçün isə `yyyymmdd` formatında ağıllı açar seçildi: oxunaqlıdır və tarixdən birbaşa hesablanır.

## 3. SCD tipi: 2 (tarixçəni saxlamaq)
- **Qərar:** filial və plan dəyişəndə köhnə versiya bağlanır, yenisi açılır (46 yeni versiya).
- **Rədd edilən alternativ:** SCD 1 (sətrin üzərinə yazmaq).
- **Səbəb:** SCD 1 keçmiş gəliri yeni filiala köçürür; 5e sorğusu bunun filial gəlirlərini necə dəyişdiyini rəqəmlə göstərir. Filial nəticələrini qiymətləndirmək üçün tarixçə lazımdır.

## 4. `valid_to` eksklüziv, cari versiya `9999-12-31`
- **Qərar:** versiya `[valid_from, valid_to)` aralığında etibarlıdır; cari versiyada `valid_to = 9999-12-31`, `is_current = TRUE`.
- **Rədd edilən alternativ:** `valid_to = changed_at − 1 gün` və cari versiyada `NULL`.
- **Səbəb:** eksklüziv son tarixlə versiyalar arasında boşluq və üst-üstə düşmə olmur, join şərti sadədir (`day >= valid_from AND day < valid_to`), `NULL` üçün ayrıca şərt lazım deyil.

## 5. Heç nə dəyişməyən və eyni gündə olan dəyişikliklər
- **Qərar:** filial və plan cari versiya ilə eynidirsə, versiya yaradılmır (7 hal). Cari versiya ilə eyni gündə gələn dəyişiklik həmin versiyanın üzərinə yazılır (0 hal).
- **Rədd edilən alternativ:** hər dəyişiklik üçün yeni versiya.
- **Səbəb:** eyni atributlu yeni versiya məlumat daşımır, sadəcə cədvəli böyüdür; sıfır günlük versiya isə `CHECK (valid_from < valid_to)` məhdudiyyətini pozardı.

## 6. Top-3 üçün DENSE_RANK, hadisə sayına görə
- **Qərar:** elementlər (kurs) ay ərzindəki hadisə sayına görə `DENSE_RANK` ilə sıralanır.
- **Rədd edilən alternativ:** `RANK` və ya `ROW_NUMBER`.
- **Səbəb:** `ROW_NUMBER` bərabər saylı elementlərdən birini təsadüfi atır; `RANK` bərabərlikdən sonra yer nömrəsini buraxır və "3-cü yer" boş qala bilər. `DENSE_RANK` hər iki problemi aradan qaldırır.
