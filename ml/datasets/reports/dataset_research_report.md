# Dataset Research Report — Phase 1
**Project:** Insta Fake ID Detector  
**Date (UTC):** 2026-12-11  
**Target Platforms:** Instagram, Twitter / X, Facebook  
**Target Taxonomy:** `0 = Genuine`, `1 = Suspicious`, `2 = Fraudulent`

---

## 1. Executive Summary

An independent multi-source dataset search was conducted across **GitHub**, **Hugging Face Datasets**, **OSoMe Bot Repository (Indiana University)**, **Zenodo**, and **Kaggle** to replace the existing zero-shot `facebook/bart-large-mnli` classifier and heuristic fallback in [backend/server.js](file:///c:/for_backup/insta-fake-id-detector/backend/server.js) with trained ML models.

- **Total datasets/sources evaluated:** 26 distinct dataset entries (spanning 35 downloaded/probed raw directories and multiple auth-gated/code-only endpoints).
- **Genuine, non-synthetic tabular datasets integrated:** 12 source subsets (9 Twitter / X, 3 Instagram).
- **Final unified dataset size:** **95,484 unique account records** in [unified_dataset.csv](file:///c:/for_backup/insta-fake-id-detector/ml/datasets/processed/unified_dataset.csv) after removing **22,625** cross-dataset and within-dataset duplicate accounts.
- **Critical discoveries:**
  1. Several popular GitHub/Hugging Face datasets claiming real social media profiles were **synthetically generated or SMOTE-interpolated** (`soham_twitter_bot`, `hf_psk_fake_social_account`, `hf_psk_fake_sm_detection`, and 4,304 synthetic rows inside `nahiar/instagram_bot_detection`) and were **excluded**.
  2. GitHub repositories claiming "Facebook" or generic "Social Media" fake profile datasets (`LeadingIndiaAI`, `Purnima2004`, `adityasharmact`) actually contain **Twitter accounts** from the MIB/Cresci benchmark (`twimg.com` URLs, `statuses_count`, `screen_name`).
  3. **No genuine, open-access Facebook profile-metadata dataset** was found across public repositories; Facebook coverage remains a verified Phase 1 data gap.

---

## 2. Discovered Datasets & Evaluation

### 2.1 Integrated Genuine Datasets (12 Sources)

| ID | Dataset Name | Platform | Source URL | Raw Rows | Unified Rows Kept | Labels & Mapping | Annotation / Methodology | License |
| :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- | :--- |
| `osome_midterm_2018` | OSoMe Midterm-2018 | Twitter / X | https://botometer.osome.iu.edu/bot-repository/datasets/midterm-2018/midterm-2018.tar.gz | 50,538 | 50,492 | `human` → `0`, `bot` → `1` | Manual human annotation (Yang et al., AAAI 2020) | CC BY-NC-ND 4.0 |
| `hf_twitter_human_bots` | `airt-ml/twitter-human-bots` | Twitter / X | https://huggingface.co/datasets/airt-ml/twitter-human-bots | 37,438 | 20,878 | `human` → `0`, `bot` → `1` | Aggregated from OSoMe/Botometer benchmarks | CC BY-SA 3.0 |
| `leadingindiaai_cresci_twitter` | MIB / Cresci Twitter (LeadingIndiaAI) | Twitter / X | https://github.com/LeadingIndiaAI/Detecting-Fake-Profiles-On-Social-Media | 6,825 | 6,825 | `users.csv` → `0`, `fusers.csv` → `2` | Human-verified / CrowdFlower & honeypot (Cresci et al., 2015/2017) | Academic (MIB origin) |
| `osome_celebrity_2019` | OSoMe Celebrity-2019 | Twitter / X | https://botometer.osome.iu.edu/bot-repository/datasets/celebrity-2019/celebrity-2019.tar.gz | 5,918 | 5,876 | `human` → `0` | Curated authentic celebrity accounts | CC BY-NC-ND 4.0 |
| `bharti_twitter_fake` | Twitter Fake Account Dataset | Twitter / X | https://github.com/Bharti-Goyal/Twitter-Fake-account-dataset | 7,689 | 3,098 | `genuine` → `0`, `fake_users` → `2` | Derived from `tongkewu` / MIB Twitter data | CC0 1.0 |
| `osome_verified_2019` | OSoMe Verified-2019 | Twitter / X | https://botometer.osome.iu.edu/bot-repository/datasets/verified-2019/verified-2019.tar.gz | 1,987 | 1,984 | `human` → `0` | Verified human Twitter accounts | CC BY-NC-ND 4.0 |
| `adityasharma_cresci_e13_int` | Cresci-2015 E13 & INT | Twitter / X | https://github.com/adityasharmact/fake-profile-detection | 2,818 | 1,481 | `E13` → `0`, `INT` → `2` | MIB Cresci-2015 subsets | Unspecified (MIB origin) |
| `fcakyon_instafake_automated_v1` | InstaFake `automated-v1.0` | Instagram | https://github.com/fcakyon/instafake-dataset | 1,400 | 1,394 | `non_automated` → `0`, `automated` → `1` | Researcher-curated (Akyon & Kalfaoglu, 2019) | CC BY-NC 4.0 |
| `fcakyon_instafake_fake_v1` | InstaFake `fake-v1.0` | Instagram | https://github.com/fcakyon/instafake-dataset | 1,194 | 1,165 | `real` → `0`, `fake` → `2` | Researcher-curated (Akyon & Kalfaoglu, 2019) | CC BY-NC 4.0 |
| `osome_vendor_purchased_2019` | OSoMe Vendor-Purchased-2019 | Twitter / X | https://botometer.osome.iu.edu/bot-repository/datasets/vendor-purchased-2019/vendor-purchased-2019.tar.gz | 1,087 | 1,087 | `vendor_purchased_bot` → `2` | Purchased fake-follower accounts | CC BY-NC-ND 4.0 |
| `durgesh_insta_fake` | Fake Instagram Profile Detection | Instagram | https://github.com/DURGESH716/Fake-Instagram-Profile-Detection | 696 | 687 | `genuine` → `0`, `fake` → `2` | Curated Kaggle benchmark (`insta_train` + `insta_test`) | MIT |
| `osome_botometer_feedback_2019` | OSoMe Botometer-Feedback-2019 | Twitter / X | https://botometer.osome.iu.edu/bot-repository/datasets/botometer-feedback-2019/botometer-feedback-2019.tar.gz | 519 | 517 | `human` → `0`, `bot` → `1` | Manual annotation by K.C. Yang | CC BY-NC-ND 4.0 |

---

### 2.2 Excluded, Non-Tabular, Mirror, or Inaccessible Datasets

| Dataset / Source | URL | Status | Reason for Exclusion / Non-Download |
| :--- | :--- | :--- | :--- |
| `soham_twitter_bot` (`bot_detection_data.csv`, 50,000 rows) | https://github.com/Soham-Niungare/Twitter-Bot-Predictor | Downloaded | **Synthetic Faker data** (random English word sentences, Faker city names, random 50/50 labels). |
| `nahiar/instagram_bot_detection` (5,000 rows) | https://huggingface.co/datasets/nahiar/instagram_bot_detection | Downloaded | **SMOTE-expanded** from the 696-row Kaggle Instagram dataset (contains 66 exact duplicates and ~4,304 synthetic float-ratio rows). |
| `PSK07/fake_social_account` (5,000 rows) | https://huggingface.co/datasets/PSK07/fake_social_account | Downloaded | **SMOTE-perturbed** Cresci Twitter schema (continuous floats on IDs/counts/booleans, `-0.0` values). |
| `PSK07/fake_social_media_account_detection` (3,000 rows) | https://huggingface.co/datasets/PSK07/fake_social_media_account_detection | Downloaded | **Synthetic & 99.77% imbalanced** (`2,993` fake vs `7` real; contradictory `verified=1` on fake accounts). |
| `FakeProfileDetection/social-network-fake-profile-detection` | https://github.com/FakeProfileDetection/social-network-fake-profile-detection | Downloaded | Keystroke timing dynamics (`press_time`, `release_time`), not profile metadata or authenticity labels. |
| TwitterGAN Dataset (Zenodo `12639645`) | https://zenodo.org/records/12639645 | Downloaded | Contains `user_id`, GAN face scores (`254,275`), and profile image `.jpg`s (`1,420` mapping rows); lacks username/bio/follower metadata. |
| Twitter Scientific Bots (Zenodo `14370898`) | https://zenodo.org/records/14370898 | Downloaded | Contains `user_id` and Botometer scores only (`Twitter_botscores.tsv`, ~4.9M rows); lacks profile metadata. |
| OSoMe `varol-2017` | https://botometer.osome.iu.edu/bot-repository/datasets/varol-2017/varol-2017.dat.gz | Downloaded | User IDs + binary labels (`2,573` rows); requires Twitter API hydration. |
| OSoMe `twibot-20` sample | https://botometer.osome.iu.edu/bot-repository/datasets/twibot-20/twibot20.json | Downloaded | 100-user sample has `label: null` for all records; full dataset requires creator request (`shangbin@cs.washington.edu`). |
| OSoMe `twibot-22` sample | https://botometer.osome.iu.edu/bot-repository/datasets/twibot-22/twibot-22.csv.gz | Failed (EOF) | Remote `.csv.gz` truncated at 196,608 bytes; full dataset requires creator request. |
| `drveronika/x_fake_profile_detection` | https://huggingface.co/datasets/drveronika/x_fake_profile_detection | Metadata only | Image-only dataset (15,000 profile images, ~2.35 GB zip files); no tabular profile metadata. |
| Exact mirrors (`purnima_fake_profile`, `hf_nahiar_fake_profile_sm`, `bharti_insta_fake`, `deepd_insta_fake`, `vimal_fake_profile`, `gmsandhya_fake_sm`, `hf_nahiar_twitter_bot`) | See [dataset_download_log.md](file:///c:/for_backup/insta-fake-id-detector/ml/datasets/reports/dataset_download_log.md) | Downloaded | Exact SHA-256 or row-level mirrors of primary sources already included. |
| Kaggle datasets (LIMFADD IMFAD, Instagram Fake Spammer, Twitter Human-Bots, Twitter Fake Profile) | https://www.kaggle.com/datasets/manumathewjiss/instagram-multi-class-fake-account-dataset-imfad | HTTP 403 | Requires Kaggle API authentication (`~/.kaggle/kaggle.json`). Not bypassed. |
| `MudasirAhmadWani/Facebook-Dataset-Mudasir` | https://github.com/MudasirAhmadWani/Facebook-Dataset-Mudasir | Failed (404) | Repository not found on GitHub. |
| `thegeeklife/Detection-of-Fake-Profiles-Using-Facebook-Dataset` | https://github.com/thegeeklife/Detection-of-Fake-Profiles-Using-Facebook-Dataset | Cloned (No CSV) | Contains Jupyter notebooks only; no dataset files included. |

---

## 3. Label Standardization Decisions & Limitations

Our target label space is `0 = Genuine`, `1 = Suspicious`, `2 = Fraudulent`:

1. **Confirmed Authentic / Human (`0 = Genuine`)**:
   - Human-labeled accounts (`human` in `osome_midterm_2018`, `osome_botometer_feedback_2019`, `hf_twitter_human_bots`), curated authentic celebrities/verified users (`osome_celebrity_2019`, `osome_verified_2019`), `users.csv` / `genuine account.csv` from MIB/Cresci (`E13`, `TFP`), and non-fake/non-automated Instagram profiles (`fcakyon` `fake-v1.0` `real`, `fcakyon` `automated-v1.0` `non_automated`, `durgesh` `genuine`).
2. **Automated / Bot Accounts without Confirmed Fraud (`1 = Suspicious`)**:
   - Generic `bot` labels (`osome_midterm_2018`, `osome_botometer_feedback_2019`, remaining non-vendor `hf_twitter_human_bots`) and `automatedBehaviour=1` (`fcakyon_instafake_automated_v1`) are mapped to `1 = Suspicious`, **not** `2 = Fraudulent`. Many bots are benign (news, creative, scheduling bots), so equating automation with fraud would violate domain validity.
3. **Confirmed Fake / Spammer / Purchased Fake Followers (`2 = Fraudulent`)**:
   - Purchased fake-follower accounts (`osome_vendor_purchased_2019`), MIB/Cresci fake followers & spambots (`fusers.csv` / `fake_users.csv`), and binary fake/spam Instagram datasets (`fcakyon_instafake_fake_v1` `isFake=1`, `durgesh_insta_fake` `fake=1`).
4. **Mapping Limitations**:
   - Binary real-vs-fake datasets (`fcakyon_instafake_fake_v1`, `durgesh_insta_fake`, Cresci Twitter) do not distinguish nuanced "suspicious" vs "fraudulent" grades internally; therefore, `original_label` is retained in `unified_dataset.csv` so Phase 2 can train both 3-class and hierarchical/binary heads or re-weight classes cleanly.
   - No synthetic "suspicious" rows were fabricated.

---

## 4. License & Commercial-Use Note

While all integrated datasets are legally downloadable for research/evaluation, **license compatibility varies**:
- **Permissive / Commercial-compatible:** `hf_twitter_human_bots` (`CC BY-SA 3.0`), `bharti_twitter_fake` (`CC0 1.0`), `durgesh_insta_fake` (`MIT`).
- **Non-Commercial / Academic-only restrictions:** `fcakyon_instafake` (`CC BY-NC 4.0`), `osome_*` (`CC BY-NC-ND 4.0`).

Because `source_dataset` is preserved on every row in [unified_dataset.csv](file:///c:/for_backup/insta-fake-id-detector/ml/datasets/processed/unified_dataset.csv), Phase 2 training can easily filter to permissive-only subsets (`24,663` records) if commercial deployment is required, or use the full `95,484` records for research/academic modeling.

