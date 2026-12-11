# Dataset Download & Provenance Log — Phase 1
**Project:** Insta Fake ID Detector  
**Download Date (UTC):** 2026-12-11  
**Storage Root:** `ml/datasets/raw/` (original files preserved untouched)

---

## 1. Successfully Downloaded Datasets

### 1.1 Hugging Face Datasets (via `huggingface_hub`)

| Local Folder (`ml/datasets/raw/`) | Repo ID & URL | Files Downloaded | Size (Bytes) | SHA-256 | License |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `hf_twitter_human_bots/` | [`airt-ml/twitter-human-bots`](https://huggingface.co/datasets/airt-ml/twitter-human-bots) | `twitter_human_bots_dataset.csv` | 11,848,228 | `b9d97efe538751d8d990cd61cec1661c7cc75bb0a4b1f13dc9ff88115f900a94` | CC BY-SA 3.0 |
| `hf_nahiar_twitter_bot/` | [`nahiar/twitter_bot_detection`](https://huggingface.co/datasets/nahiar/twitter_bot_detection) | `twitter_human_bots_dataset.csv` (mirror) | 11,848,228 | `b9d97efe538751d8d990cd61cec1661c7cc75bb0a4b1f13dc9ff88115f900a94` | MIT |
| `hf_instagram_bot_detection/` | [`nahiar/instagram_bot_detection`](https://huggingface.co/datasets/nahiar/instagram_bot_detection) | `Instagram_fake_profile_dataset.csv` | 220,606 | `560203b0c11552bd8ee867fc0eba646517c141e0e032e9cb0205958543e3d164` | MIT |
| `hf_nahiar_fake_profile_sm/` | [`nahiar/fake_profile_social_media`](https://huggingface.co/datasets/nahiar/fake_profile_social_media) | `fusers.csv` | 1,885,585 | `94a5cc39fc23842d6ad16896223bf20db276df9bf9e9262e591c9f90e0a81622` | MIT |
| `hf_psk_fake_sm_detection/` | [`PSK07/fake_social_media_account_detection`](https://huggingface.co/datasets/PSK07/fake_social_media_account_detection) | `fake_social_media.csv`, `fake_social_media_global_2.0_with_missing.xlsx` | 295,265 / 409,444 | `c6c9cd07...` / `e04fc60f...` | MIT |
| `hf_psk_fake_social_account/` | [`PSK07/fake_social_account`](https://huggingface.co/datasets/PSK07/fake_social_account) | `fake_users.csv`, `real_users.csv` | 1,065,314 / 1,252,443 | `6bd02ece...` / `e9383356...` | MIT |
| `hf_x_fake_profile_detection/` | [`drveronika/x_fake_profile_detection`](https://huggingface.co/datasets/drveronika/x_fake_profile_detection) | `README.md` only (2.35 GB image zips skipped) | 3,173 | `60970cce18b3773324229b626f4a73f8e45a4f65100918fbba6766ea97ede489` | MIT |

### 1.2 GitHub Repositories (via `git clone --depth 1`)

| Local Folder (`ml/datasets/raw/`) | Repository URL | Key Data Files | Size (Bytes) | Notes |
| :--- | :--- | :--- | ---: | :--- |
| `fcakyon_instafake/` | https://github.com/fcakyon/instafake-dataset | `automatedAccountData.json`, `nonautomatedAccountData.json`, `fakeAccountData.json`, `realAccountData.json` | 5,612,976 / 1,910,139 / 40,874 / 204,941 | Primary Instagram source (CC BY-NC 4.0). |
| `leadingindiaai_fake_profiles/` | https://github.com/LeadingIndiaAI/Detecting-Fake-Profiles-On-Social-Media | `dataset/fusers.csv`, `dataset/users.csv` | 1,888,937 / 2,457,662 | Primary MIB/Cresci Twitter CSVs. |
| `adityasharma_fake_profile/` | https://github.com/adityasharmact/fake-profile-detection | `data/fusers.csv`, `data/users.csv` | 699,728 / 915,385 | `users.csv` adds 1,481 `E13` accounts. |
| `bharti_twitter_fake/` | https://github.com/Bharti-Goyal/Twitter-Fake-account-dataset | `fake_users.csv`, `genuine account.csv` | 1,550,155 / 2,938,006 | CC0 1.0; adds 3,098 unique Twitter accounts. |
| `durgesh_insta_fake/` | https://github.com/DURGESH716/Fake-Instagram-Profile-Detection | `insta_train.csv`, `insta_test.csv` | 18,733 / 4,052 | Primary 696-row Kaggle Instagram source (MIT). |
| `soham_twitter_bot/` | https://github.com/Soham-Niungare/Twitter-Bot-Predictor | `bot_detection_data.csv` | 7,464,611 | Excluded (synthetic Faker dataset). |
| `fakeprofiledetection_sn/` | https://github.com/FakeProfileDetection/social-network-fake-profile-detection | `dataset/cleaned2.csv`, `dataset/cleansed_50.csv` | 8,135,936 / 10,108,482 | Excluded (keystroke timing biometrics). |
| `purnima_fake_profile/` | https://github.com/Purnima2004/Fake-Profile-Detection | `fakeusers.csv`, `users.csv` | 1,888,937 / 2,457,662 | Exact SHA-256 mirror of `leadingindiaai`. |
| `bharti_insta_fake/` | https://github.com/Bharti-Goyal/Instagram-fake-account-dataset | `fakeAccountData.json`, `realAccountData.json` | 40,874 / 204,941 | Exact SHA-256 mirror of `fcakyon` `fake-v1.0`. |
| `deepd_insta_fake/` | https://github.com/deepd1534/instagram-fake-account-detection | `train.csv`, `test.csv` | 18,733 / 4,052 | Exact SHA-256 mirror of `durgesh_insta_fake`. |
| `vimal_fake_profile/` | https://github.com/vimalveeramani/fake_profile_detection | `insta_train.csv`, `insta_test.csv` | 18,733 / 4,052 | Exact SHA-256 mirror of `durgesh_insta_fake`. |
| `gmsandhya_fake_sm/` | https://github.com/gmsandhya19-cyber/Fake-Social-Media-Account-Detection | `data.csv`, `dataset.csv` | 21,942 / 21,927 | Merged copy of `durgesh_insta_fake`. |

### 1.3 OSoMe Bot Repository & Zenodo (via HTTPS)

| Local Folder (`ml/datasets/raw/`) | Source URL | Files Downloaded | Size (Bytes) | SHA-256 |
| :--- | :--- | :--- | ---: | :--- |
| `osome_midterm_2018/` | https://botometer.osome.iu.edu/bot-repository/datasets/midterm-2018/midterm-2018.tar.gz | `midterm-2018.tar.gz` | 5,031,233 | Verified tar.gz |
| `osome_celebrity_2019/` | https://botometer.osome.iu.edu/bot-repository/datasets/celebrity-2019/celebrity-2019.tar.gz | `celebrity-2019.tar.gz` | 6,249,968 | Verified tar.gz |
| `osome_verified_2019/` | https://botometer.osome.iu.edu/bot-repository/datasets/verified-2019/verified-2019.tar.gz | `verified-2019.tar.gz` | 548,859 | Verified tar.gz |
| `osome_vendor_purchased_2019/` | https://botometer.osome.iu.edu/bot-repository/datasets/vendor-purchased-2019/vendor-purchased-2019.tar.gz | `vendor-purchased-2019.tar.gz` | 232,554 | Verified tar.gz |
| `osome_botometer_feedback_2019/` | https://botometer.osome.iu.edu/bot-repository/datasets/botometer-feedback-2019/botometer-feedback-2019.tar.gz | `botometer-feedback-2019.tar.gz` | 132,899 | Verified tar.gz |
| `osome_twibot_20/` | https://botometer.osome.iu.edu/bot-repository/datasets/twibot-20/twibot20.json | `twibot20.json` | 3,224,679 | Sample JSON (null labels) |
| `osome_varol_2017/` | https://botometer.osome.iu.edu/bot-repository/datasets/varol-2017/varol-2017.dat.gz | `varol-2017.dat.gz` | 15,142 | IDs + labels only |
| `zenodo_twittergan/` | https://zenodo.org/records/12639645 | `TwitterGAN_id_label_mapping.csv`, `RandomTwitter_id_ganed.csv.gz`, `TwitterGAN_profiles.tar.gz` | 119,011 / 7,939,299 / 35,678,666 | `4e066bb7...` / `6a3cc8f8...` / `6b0182fb...` |
| `zenodo_scibots_14370898/` | https://zenodo.org/records/14370898 | `Twitter_bots_list.txt`, `Twitter_botscores.tsv` | 186,235 / 96,209,886 | `ec4dafa7...` / `b6b807fa...` |

---

## 2. Failed, Skipped, or Authentication-Gated Sources

| Source | URL | Outcome | Reason |
| :--- | :--- | :--- | :--- |
| Kaggle Datasets (`freefirefield/instagram-fake-spammer-genuine-accounts`, `manumathewjiss/instagram-multi-class-fake-account-dataset-imfad`, `danieltreiman/twitter-human-bots-dataset`, `louismaxsteren/twitter-fake-profile-dataset`, `faizunisa/genuine-fake-user-profile-dataset`) | https://www.kaggle.com/datasets/freefirefield/instagram-fake-spammer-genuine-accounts | **HTTP 403** | Kaggle API requires authentication (`~/.kaggle/kaggle.json`). Not bypassed. (Note: `airt-ml/twitter-human-bots` on HF and `durgesh_insta_fake` on GitHub provide open copies of two of these benchmarks.) |
| `manumathewjiss/LIMFADD` | https://github.com/manumathewjiss/LIMFADD | **Cloned (No CSV)** | Repo hosts paper PDF (`Instagram_Dataset_Project.pdf`) and README; actual CSV is hosted on auth-gated Kaggle (`imfad`). |
| OSoMe `twibot-22` sample | https://botometer.osome.iu.edu/bot-repository/datasets/twibot-22/twibot-22.csv.gz | **Truncated stream** | Remote file truncated at 196,608 bytes (`Compressed file ended before the end-of-stream marker was reached`); full TwiBot-22 requires creator email request. |
| OSoMe `cresci-2017` (465 MB), `cresci-2015` (231 MB), `caverlee-2011` (263 MB) | https://botometer.osome.iu.edu/bot-repository/datasets.html | **Skipped (>150 MB cap)** | Tweet-heavy archives exceeding 150 MB cap; Cresci user-level CSVs were obtained directly via GitHub (`leadingindiaai`, `adityasharma`, `bharti_twitter_fake`). |
| `MudasirAhmadWani/Facebook-Dataset-Mudasir` | https://github.com/MudasirAhmadWani/Facebook-Dataset-Mudasir | **HTTP 404** | Repository not found. |
| `thegeeklife/Detection-of-Fake-Profiles-Using-Facebook-Dataset` | https://github.com/thegeeklife/Detection-of-Fake-Profiles-Using-Facebook-Dataset | **Cloned (No data)** | Contains `.ipynb` notebooks only; no dataset files. |
| `Oyebamiji-Micheal/Detection-of-Social-Bots-using-Machine-Learning` | https://github.com/Oyebamiji-Micheal/Detection-of-Social-Bots-using-Machine-Learning | **Cloned (No data)** | Contains `.ipynb` notebooks and plots only; no dataset files. |

