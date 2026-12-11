# Dataset Quality & Leakage Audit Report — Phase 1
**Project:** Insta Fake ID Detector  
**Generated (UTC):** 2026-12-11  
**Pipeline Script:** [preprocessing.py](file:///c:/for_backup/insta-fake-id-detector/ml/preprocessing.py)  
**Unified Output:** [unified_dataset.csv](file:///c:/for_backup/insta-fake-id-detector/ml/datasets/processed/unified_dataset.csv)

---

## 1. Unified Dataset Summary

- **Total raw rows loaded (from 12 genuine sources):** `118,109`
- **Total rows after deduplication:** `95,484`
- **Duplicates removed:** `22,625`
  - Dropped by `(platform, account_id)` collision: `22,572`
  - Dropped by `(platform, normalized_username)` collision: `9`
  - Dropped by anonymized Instagram feature-signature collision: `44`
- **Invalid labels:** `0`
- **Negative count/age violations:** `0`

### 1.1 Class Distribution (Overall & By Platform)

| Label | Meaning | Total | % of Total | Twitter / X | Instagram | Facebook |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `0` | Genuine | 33,023 | 34.58% | 31,016 | 2,007 | 0 |
| `1` | Suspicious | 54,834 | 57.43% | 54,135 | 699 | 0 |
| `2` | Fraudulent | 7,627 | 7.99% | 7,087 | 540 | 0 |
| **Total** | | **95,484** | **100.00%** | **92,238** | **3,246** | **0** |

---

## 2. Missing-Value Report (Unified Schema)

Missing values were **explicitly preserved as missing (`NaN` / empty)**—no fabricated defaults or global imputations were applied in Phase 1.

| Column | Missing Count | Missing % | Root Cause / Provenance Explanation |
| :--- | ---: | ---: | :--- |
| `username` | 3,246 | 3.40% | All 3,246 Instagram rows (`fcakyon`, `durgesh`) are anonymized and omit handle strings. |
| `platform` | 0 | 0.00% | Always assigned from verified source platform. |
| `bio` | 39,817 | 41.70% | Empty/absent bios on Twitter profiles + anonymized Instagram datasets only expose bio length. |
| `followers_count` | 0 | 0.00% | Present across all 12 genuine sources. |
| `following_count` | 0 | 0.00% | Present across all 12 genuine sources. |
| `posts_count` | 0 | 0.00% | Present across all 12 genuine sources. |
| `account_age_days` | 6,344 | 6.64% | Unavailable in Instagram datasets (3,246) and missing/invalid timestamps in `bharti_twitter_fake` (~3,098). |
| `has_profile_picture` | 51,886 | 54.34% | Absent in `osome_midterm_2018` (50,492) and `fcakyon_instafake_automated_v1` (1,394). |
| `is_verified` | 11,541 | 12.09% | Mostly `NULL` in MIB/Cresci CSV exports (`leadingindiaai`, `adityasharma`, `bharti`) + absent on Instagram (3,246). |
| `username_length` | 687 | 0.72% | Absent in `durgesh_insta_fake` (which only provides `nums/length username` ratio). |
| `digit_count` | 687 | 0.72% | Absent in `durgesh_insta_fake`. |
| `special_character_count` | 3,246 | 3.40% | Cannot be computed when raw `username` string is anonymized (`fcakyon`, `durgesh`). |
| `label` | 0 | 0.00% | Validated in `{0, 1, 2}`. |
| `original_label` | 0 | 0.00% | Retained for full provenance. |
| `source_dataset` | 0 | 0.00% | Retained for full provenance. |

---

## 3. Data Quality Issues Identified in Raw Sources

### 3.1 Synthetic / Artificial Datasets Detected and Quarantined
1. **`soham_twitter_bot` (`bot_detection_data.csv`, 50,000 rows):** Inspection showed synthetic Faker-generated text (e.g., `"Station activity person against natural majority none few size expect six marriage."`), Faker city names (`Adkinston`, `Sanderston`), and random 50/50 bot labels. **Excluded.**
2. **`hf_psk_fake_social_account` (5,000 rows):** Continuous floating-point values on integer/boolean Twitter fields (e.g., `id = 1664073018.6798573`, `statuses_count = 13.0937...`, `default_profile = 2.8749...`, `followers_count = -0.0`), proving SMOTE/synthetic interpolation. **Excluded.**
3. **`hf_instagram_bot_detection` (5,000 rows):** Contains `574` rows from the real 696-row Kaggle Instagram dataset plus `~4,304` synthetic interpolated rows with 16-decimal float ratios (`0.2581354716545618`) and `66` exact duplicates. **Excluded** (genuine 687 deduplicated rows kept via `durgesh_insta_fake`).
4. **`hf_psk_fake_sm_detection` (3,000 rows):** Extreme `2,993 : 7` class imbalance (`99.77%` fake), tight synthetic follower/following clusters (`~385–431` / `~679–729`), and contradictory `verified=1` + `is_fake=1` records. **Excluded.**

### 3.2 Misattributed Platform Labels
- `LeadingIndiaAI/Detecting-Fake-Profiles-On-Social-Media`, `Purnima2004/Fake-Profile-Detection`, and `adityasharmact/fake-profile-detection` describe their datasets as "Facebook" or generic "Social Media" profiles. Inspection proved **100% of `users.csv` and `fusers.csv` rows have `twimg.com` profile image URLs, `screen_name`, `statuses_count`, and MIB/Cresci dataset codes (`E13`, `INT`)**. All of these records were corrected to `platform = "twitter"`.

### 3.3 Malformed CSV Records (`bharti_twitter_fake`)
- Standard C-parser `pd.read_csv` raised a buffer overflow due to unescaped quotes/multiline descriptions. Parsing with Python's `csv.reader` (`latin-1`) and validating exact column count (`37`) cleanly recovered `2,649` of `2,651` fake records and `5,040` of `5,055` genuine records while discarding 17 malformed fragments.

### 3.4 Cross-Dataset Overlap & Provenance Priority
- Cross-audit proved `airt-ml/twitter-human-bots` (`37,438` rows) shares `16,634` account IDs with OSoMe datasets (`1,974/1,987` of `verified-2019`, `5,766/5,918` of `celebrity-2019`, `729/1,087` of `vendor-purchased-2019`, `446/519` of `botometer-feedback-2019`, and `7,719/50,538` of `midterm-2018`).
- `adityasharmact` `fusers.csv` (`1,337` rows) was 100% contained inside `LeadingIndiaAI` `fusers.csv`, whereas `adityasharmact` `users.csv` (`1,481` `E13` rows) was disjoint from `LeadingIndiaAI` `users.csv`.
- Priority-ordered deduplication retained the highest-specificity label (e.g., `osome_vendor_purchased_2019` `2=Fraudulent` over generic `hf_twitter_human_bots` `1=Suspicious`).

---

## 4. Leakage Prevention Verification

1. **No test data used in preprocessing:** `preprocessing.py` performs zero global imputation, scaling, TF-IDF fitting, or feature selection on the combined dataset.
2. **Group-aware split verification:** `verify_leakage_free_split` in [preprocessing.py](file:///c:/for_backup/insta-fake-id-detector/ml/preprocessing.py) ran a 5-fold `StratifiedGroupKFold` grouped by normalized handle core (stripping trailing digits/underscores to catch near-duplicate handles) and anonymized Instagram feature signature:
   - **Train fold rows:** `76,568` (`0`: `26,522`, `1`: `44,008`, `2`: `6,038`)
   - **Test fold rows:** `18,916` (`0`: `6,501`, `1`: `10,826`, `2`: `1,589`)
   - **Exact username overlap between train & test:** `0`
   - **Near-duplicate handle group overlap between train & test:** `0`

---

## 5. Sensitive / PII Assessment

- **Private credentials / emails / phone numbers:** None present.
- **Public handles (`username`) and bios (`bio`):** Present for historical public Twitter accounts (`2007–2019` crawls). Because OSoMe/MIB/Twitter datasets carry redistribution terms, raw files remain local under `ml/datasets/raw/` and should not be exposed publicly or redistributed outside research/internal model training.

