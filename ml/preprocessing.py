"""
Phase 1 Data Standardization, Deduplication, and Leakage-Prevention Pipeline
Project: Insta Fake ID Detector

Standardizes genuine, verified raw social media datasets into a unified schema
while preserving missing values (no synthetic fabrication or test-set leakage).
"""

import csv
import json
import re
import tarfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "ml" / "datasets" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "ml" / "datasets" / "processed"
REPORTS_DIR = PROJECT_ROOT / "ml" / "datasets" / "reports"
METADATA_DIR = PROJECT_ROOT / "ml" / "datasets" / "metadata"

STANDARD_COLUMNS = [
    "username",
    "platform",
    "bio",
    "followers_count",
    "following_count",
    "posts_count",
    "account_age_days",
    "has_profile_picture",
    "is_verified",
    "username_length",
    "digit_count",
    "special_character_count",
    "label",
    "original_label",
    "source_dataset",
]

# Label taxonomy:
# 0 = Genuine
# 1 = Suspicious (automated/bot behavior not confirmed as fraud/scam)
# 2 = Fraudulent (confirmed fake/spam/purchased-fake-follower accounts)
VALID_LABELS = {0, 1, 2}


def _clean_str(val) -> Optional[str]:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    s = str(val).strip()
    if s == "" or s.lower() in {"nan", "none", "null"}:
        return None
    return s


def _username_stats(username: Optional[str]) -> Tuple[Optional[int], Optional[int], Optional[int]]:
    if not username:
        return None, None, None
    ulen = len(username)
    digits = sum(1 for ch in username if ch.isdigit())
    specials = sum(1 for ch in username if not ch.isalnum())
    return ulen, digits, specials


def _compute_age_days(created_series: pd.Series, ref_series: pd.Series) -> pd.Series:
    c_dt = pd.to_datetime(created_series, errors="coerce", utc=True)
    r_dt = pd.to_datetime(ref_series, errors="coerce", utc=True)
    diff = (r_dt - c_dt).dt.total_seconds() / 86400.0
    diff = diff.where(diff >= 0)
    return diff.round().astype("Int64")


def _to_nullable_int(series: pd.Series) -> pd.Series:
    num = pd.to_numeric(series, errors="coerce")
    num = num.where(num >= 0)
    return num.round().astype("Int64")


def _to_nullable_bool_int(series: pd.Series) -> pd.Series:
    def _conv(v):
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return pd.NA
        if isinstance(v, bool):
            return 1 if v else 0
        s = str(v).strip().lower()
        if s in {"1", "1.0", "true", "yes"}:
            return 1
        if s in {"0", "0.0", "false", "no"}:
            return 0
        return pd.NA

    return series.map(_conv).astype("Int64")


def _make_frame(
    n: int,
    platform: str,
    source_dataset: str,
    label: int,
    original_label,
    account_id=None,
    username=None,
    bio=None,
    followers_count=None,
    following_count=None,
    posts_count=None,
    account_age_days=None,
    has_profile_picture=None,
    is_verified=None,
    username_length=None,
    digit_count=None,
    special_character_count=None,
) -> pd.DataFrame:
    df = pd.DataFrame(index=range(n))
    df["_account_id"] = pd.Series(account_id, index=df.index, dtype="object") if account_id is not None else pd.Series([None] * n, dtype="object")
    df["username"] = pd.Series(username, index=df.index, dtype="object") if username is not None else pd.Series([None] * n, dtype="object")
    df["username"] = df["username"].map(_clean_str)
    df["platform"] = platform
    df["bio"] = pd.Series(bio, index=df.index, dtype="object") if bio is not None else pd.Series([None] * n, dtype="object")
    df["bio"] = df["bio"].map(_clean_str)

    df["followers_count"] = _to_nullable_int(pd.Series(followers_count, index=df.index)) if followers_count is not None else pd.Series([pd.NA] * n, dtype="Int64")
    df["following_count"] = _to_nullable_int(pd.Series(following_count, index=df.index)) if following_count is not None else pd.Series([pd.NA] * n, dtype="Int64")
    df["posts_count"] = _to_nullable_int(pd.Series(posts_count, index=df.index)) if posts_count is not None else pd.Series([pd.NA] * n, dtype="Int64")
    df["account_age_days"] = _to_nullable_int(pd.Series(account_age_days, index=df.index)) if account_age_days is not None else pd.Series([pd.NA] * n, dtype="Int64")
    df["has_profile_picture"] = _to_nullable_bool_int(pd.Series(has_profile_picture, index=df.index)) if has_profile_picture is not None else pd.Series([pd.NA] * n, dtype="Int64")
    df["is_verified"] = _to_nullable_bool_int(pd.Series(is_verified, index=df.index)) if is_verified is not None else pd.Series([pd.NA] * n, dtype="Int64")

    if username_length is not None:
        df["username_length"] = _to_nullable_int(pd.Series(username_length, index=df.index))
    else:
        df["username_length"] = df["username"].map(lambda u: _username_stats(u)[0]).astype("Int64")

    if digit_count is not None:
        df["digit_count"] = _to_nullable_int(pd.Series(digit_count, index=df.index))
    else:
        df["digit_count"] = df["username"].map(lambda u: _username_stats(u)[1]).astype("Int64")

    if special_character_count is not None:
        df["special_character_count"] = _to_nullable_int(pd.Series(special_character_count, index=df.index))
    else:
        df["special_character_count"] = df["username"].map(lambda u: _username_stats(u)[2]).astype("Int64")

    df["label"] = pd.Series(label, index=df.index).astype("int64")
    df["original_label"] = pd.Series(original_label, index=df.index, dtype="object")
    df["source_dataset"] = source_dataset
    return df


def load_fcakyon_instafake_fake_v1() -> pd.DataFrame:
    base = RAW_DIR / "fcakyon_instafake" / "data" / "fake-v1.0"
    fake_data = json.loads((base / "fakeAccountData.json").read_text(encoding="utf-8"))
    real_data = json.loads((base / "realAccountData.json").read_text(encoding="utf-8"))
    raw = pd.DataFrame(fake_data + real_data)
    labels = raw["isFake"].map({0: 0, 1: 2})
    orig = raw["isFake"].map({0: "real", 1: "fake"})
    return _make_frame(
        n=len(raw),
        platform="instagram",
        source_dataset="fcakyon_instafake_fake_v1",
        label=labels,
        original_label=orig,
        followers_count=raw["userFollowerCount"],
        following_count=raw["userFollowingCount"],
        posts_count=raw["userMediaCount"],
        has_profile_picture=raw["userHasProfilPic"],
        username_length=raw["usernameLength"],
        digit_count=raw["usernameDigitCount"],
    )


def load_fcakyon_instafake_automated_v1() -> pd.DataFrame:
    base = RAW_DIR / "fcakyon_instafake" / "data" / "automated-v1.0"
    auto_data = json.loads((base / "automatedAccountData.json").read_text(encoding="utf-8"))
    non_data = json.loads((base / "nonautomatedAccountData.json").read_text(encoding="utf-8"))
    raw = pd.DataFrame(auto_data + non_data)
    # Automated behavior is mapped to 1 (Suspicious) rather than 2 (Fraudulent)
    # because automated accounts are not guaranteed to be fraudulent.
    labels = raw["automatedBehaviour"].map({0: 0, 1: 1})
    orig = raw["automatedBehaviour"].map({0: "non_automated", 1: "automated"})
    return _make_frame(
        n=len(raw),
        platform="instagram",
        source_dataset="fcakyon_instafake_automated_v1",
        label=labels,
        original_label=orig,
        followers_count=raw["userFollowerCount"],
        following_count=raw["userFollowingCount"],
        posts_count=raw["userMediaCount"],
        username_length=raw["usernameLength"],
        digit_count=raw["usernameDigitCount"],
    )


def load_durgesh_insta_fake() -> pd.DataFrame:
    base = RAW_DIR / "durgesh_insta_fake"
    tr = pd.read_csv(base / "insta_train.csv")
    te = pd.read_csv(base / "insta_test.csv")
    raw = pd.concat([tr, te], ignore_index=True)
    labels = raw["fake"].map({0: 0, 1: 2})
    orig = raw["fake"].map({0: "genuine", 1: "fake"})
    return _make_frame(
        n=len(raw),
        platform="instagram",
        source_dataset="durgesh_insta_fake",
        label=labels,
        original_label=orig,
        followers_count=raw["#followers"],
        following_count=raw["#follows"],
        posts_count=raw["#posts"],
        has_profile_picture=raw["profile pic"],
    )


def _extract_cresci_has_pic(df: pd.DataFrame) -> pd.Series:
    has_pic = []
    for _, row in df.iterrows():
        dpi = row.get("default_profile_image")
        url = _clean_str(row.get("profile_image_url"))
        if dpi in (1, 1.0, True) or (url and "default_profile" in url.lower()):
            has_pic.append(0)
        elif url is not None:
            has_pic.append(1)
        else:
            has_pic.append(pd.NA)
    return pd.Series(has_pic)


def load_cresci_csv_pair(
    users_path: Path,
    fusers_path: Path,
    source_name: str,
    use_python_latin1: bool = False,
) -> pd.DataFrame:
    frames = []
    for path, label_val, orig_prefix in [
        (users_path, 0, "cresci_genuine"),
        (fusers_path, 2, "cresci_fake_or_spambot"),
    ]:
        if use_python_latin1:
            with open(path, "r", encoding="latin-1", errors="replace") as f:
                rows = list(csv.reader(f))
            header = rows[0]
            valid_rows = [r for r in rows[1:] if len(r) == len(header)]
            raw = pd.DataFrame(valid_rows, columns=header)
        else:
            raw = pd.read_csv(path, low_memory=False)

        ref_col = "crawled_at" if "crawled_at" in raw.columns else "updated"
        age = _compute_age_days(raw["created_at"], raw[ref_col]) if ref_col in raw.columns else None
        has_pic = _extract_cresci_has_pic(raw)
        if "dataset" in raw.columns:
            orig = raw["dataset"].fillna(orig_prefix).map(lambda d: f"{orig_prefix}:{d}")
        else:
            orig = orig_prefix

        frames.append(
            _make_frame(
                n=len(raw),
                platform="twitter",
                source_dataset=source_name,
                label=label_val,
                original_label=orig,
                account_id=raw["id"].astype(str),
                username=raw["screen_name"],
                bio=raw["description"],
                followers_count=raw["followers_count"],
                following_count=raw["friends_count"],
                posts_count=raw["statuses_count"],
                account_age_days=age,
                has_profile_picture=has_pic,
                is_verified=raw["verified"] if "verified" in raw.columns else None,
            )
        )
    return pd.concat(frames, ignore_index=True)


def load_osome_tweet_archive(slug: str, tar_name: str, source_name: str, label_map: Dict[str, Tuple[int, str]]) -> pd.DataFrame:
    archive_path = RAW_DIR / slug / tar_name
    with tarfile.open(archive_path, "r:gz") as tf:
        members = {m.name: m for m in tf.getmembers() if m.isfile()}
        tsv_name = [n for n in members if n.endswith(".tsv")][0]
        json_name = [n for n in members if n.endswith(".json")][0]
        tsv_df = pd.read_csv(tf.extractfile(members[tsv_name]), sep="\t", header=None, names=["user_id", "raw_label"])
        tweets = json.load(tf.extractfile(members[json_name]))

    # Keep latest tweet observation per user_id for most up-to-date metadata & age
    latest_user = {}
    for tw in tweets:
        u = tw.get("user")
        if not u or u.get("id") is None:
            continue
        uid = int(u["id"])
        tw_dt = pd.to_datetime(tw.get("created_at"), errors="coerce", utc=True)
        prev = latest_user.get(uid)
        if prev is None or (pd.notna(tw_dt) and (pd.isna(prev[0]) or tw_dt > prev[0])):
            latest_user[uid] = (tw_dt, tw.get("created_at"), u)

    records = []
    for _, row in tsv_df.iterrows():
        uid = int(row["user_id"])
        raw_lbl = str(row["raw_label"]).strip().lower()
        if uid not in latest_user or raw_lbl not in label_map:
            continue
        _, tw_created_str, u = latest_user[uid]
        mapped_lbl, orig_lbl = label_map[raw_lbl]
        records.append({
            "id": str(uid),
            "screen_name": u.get("screen_name"),
            "description": u.get("description"),
            "followers_count": u.get("followers_count"),
            "friends_count": u.get("friends_count"),
            "statuses_count": u.get("statuses_count"),
            "user_created_at": u.get("created_at"),
            "tw_created_at": tw_created_str,
            "default_profile_image": u.get("default_profile_image"),
            "verified": u.get("verified"),
            "label": mapped_lbl,
            "original_label": orig_lbl,
        })
    raw = pd.DataFrame(records)
    age = _compute_age_days(raw["user_created_at"], raw["tw_created_at"])
    has_pic = raw["default_profile_image"].map(lambda x: 0 if x is True else (1 if x is False else pd.NA))
    return _make_frame(
        n=len(raw),
        platform="twitter",
        source_dataset=source_name,
        label=raw["label"],
        original_label=raw["original_label"],
        account_id=raw["id"],
        username=raw["screen_name"],
        bio=raw["description"],
        followers_count=raw["followers_count"],
        following_count=raw["friends_count"],
        posts_count=raw["statuses_count"],
        account_age_days=age,
        has_profile_picture=has_pic,
        is_verified=raw["verified"],
    )


def load_osome_midterm_2018() -> pd.DataFrame:
    archive_path = RAW_DIR / "osome_midterm_2018" / "midterm-2018.tar.gz"
    with tarfile.open(archive_path, "r:gz") as tf:
        tsv_df = pd.read_csv(tf.extractfile("midterm-2018.tsv"), sep="\t", header=None, names=["user_id", "raw_label"])
        objs = json.load(tf.extractfile("midterm-2018_processed_user_objects.json"))
    raw = pd.DataFrame(objs).merge(tsv_df, on="user_id", how="inner")
    labels = raw["raw_label"].map({"human": 0, "bot": 1})
    orig = raw["raw_label"].map({"human": "human", "bot": "bot"})
    age = _compute_age_days(raw["user_created_at"], raw["probe_timestamp"])
    return _make_frame(
        n=len(raw),
        platform="twitter",
        source_dataset="osome_midterm_2018",
        label=labels,
        original_label=orig,
        account_id=raw["user_id"].astype(str),
        username=raw["screen_name"],
        bio=raw["description"],
        followers_count=raw["followers_count"],
        following_count=raw["friends_count"],
        posts_count=raw["statuses_count"],
        account_age_days=age,
        has_profile_picture=None,  # Not included in processed midterm-2018 objects
        is_verified=raw["verified"],
    )


def load_hf_twitter_human_bots() -> pd.DataFrame:
    raw = pd.read_csv(RAW_DIR / "hf_twitter_human_bots" / "twitter_human_bots_dataset.csv", low_memory=False)
    labels = raw["account_type"].map({"human": 0, "bot": 1})
    orig = raw["account_type"]
    has_pic = raw["default_profile_image"].map(lambda x: 0 if x is True else (1 if x is False else pd.NA))
    return _make_frame(
        n=len(raw),
        platform="twitter",
        source_dataset="hf_twitter_human_bots",
        label=labels,
        original_label=orig,
        account_id=raw["id"].astype(str),
        username=raw["screen_name"],
        bio=raw["description"],
        followers_count=raw["followers_count"],
        following_count=raw["friends_count"],
        posts_count=raw["statuses_count"],
        account_age_days=raw["account_age_days"],
        has_profile_picture=has_pic,
        is_verified=raw["verified"],
    )


def deduplicate_accounts(frames: List[pd.DataFrame]) -> Tuple[pd.DataFrame, Dict]:
    """
    Priority-ordered account-level deduplication across datasets.
    1. For records with account_id / username (Twitter), deduplicate by
       (platform, account_id) AND (platform, normalized_username).
    2. For anonymized records without username/id (Instagram tabular),
       deduplicate by exact standardized feature vector + platform.
    """
    combined = pd.concat(frames, ignore_index=True)
    stats = {
        "total_rows_before_dedup": int(len(combined)),
        "dropped_by_account_id": 0,
        "dropped_by_username": 0,
        "dropped_by_feature_signature": 0,
        "per_source_before": combined["source_dataset"].value_counts().to_dict(),
    }

    seen_ids = set()
    seen_usernames = set()
    seen_feature_sigs = set()
    keep_indices = []

    sig_cols = [
        "platform",
        "followers_count",
        "following_count",
        "posts_count",
        "has_profile_picture",
        "is_verified",
        "username_length",
        "digit_count",
        "label",
    ]

    for idx, row in combined.iterrows():
        plat = row["platform"]
        aid = _clean_str(row["_account_id"])
        uname = _clean_str(row["username"])
        uname_key = (plat, uname.lower()) if uname else None
        id_key = (plat, aid) if aid else None

        if id_key is not None:
            if id_key in seen_ids:
                stats["dropped_by_account_id"] += 1
                continue
        if uname_key is not None:
            if uname_key in seen_usernames:
                stats["dropped_by_username"] += 1
                continue

        if id_key is None and uname_key is None:
            sig = tuple(None if pd.isna(row[c]) else row[c] for c in sig_cols)
            if sig in seen_feature_sigs:
                stats["dropped_by_feature_signature"] += 1
                continue
            seen_feature_sigs.add(sig)

        if id_key is not None:
            seen_ids.add(id_key)
        if uname_key is not None:
            seen_usernames.add(uname_key)
        keep_indices.append(idx)

    deduped = combined.loc[keep_indices].reset_index(drop=True)
    stats["total_rows_after_dedup"] = int(len(deduped))
    stats["per_source_after"] = deduped["source_dataset"].value_counts().to_dict()
    return deduped, stats


def validate_unified_dataset(df: pd.DataFrame) -> Dict:
    invalid_labels = int((~df["label"].isin(VALID_LABELS)).sum())
    neg_counts = {}
    for col in ["followers_count", "following_count", "posts_count", "account_age_days", "username_length", "digit_count", "special_character_count"]:
        s = df[col].dropna()
        neg_counts[col] = int((s < 0).sum())

    missing_report = {
        col: {
            "missing_count": int(df[col].isna().sum()),
            "missing_pct": round(float(df[col].isna().mean() * 100.0), 2),
        }
        for col in STANDARD_COLUMNS
    }
    return {
        "row_count": int(len(df)),
        "invalid_labels": invalid_labels,
        "negative_value_violations": neg_counts,
        "label_distribution": {int(k): int(v) for k, v in df["label"].value_counts().sort_index().items()},
        "platform_distribution": df["platform"].value_counts().to_dict(),
        "platform_label_crosstab": {
            str(p): {int(k): int(v) for k, v in grp["label"].value_counts().sort_index().items()}
            for p, grp in df.groupby("platform")
        },
        "missing_report": missing_report,
    }


def _normalize_handle_group(row: pd.Series) -> str:
    uname = _clean_str(row["username"])
    if uname:
        # Group by lowercased handle stripped of trailing digits/underscores to catch near-duplicate handles too
        core = re.sub(r"[_\d]+$", "", uname.lower())
        key = core if len(core) >= 3 else uname.lower()
        return f"{row['platform']}::{key}"
    # Anonymized Instagram rows: group by exact feature signature
    return (
        f"{row['platform']}::anon::{row['followers_count']}::{row['following_count']}::"
        f"{row['posts_count']}::{row['username_length']}::{row['digit_count']}"
    )


def verify_leakage_free_split(df: pd.DataFrame, n_splits: int = 5) -> Dict:
    """
    Demonstrates a leakage-free StratifiedGroupKFold split (fold 0 as test)
    and verifies zero overlap of exact or near-duplicate usernames across splits.
    Does not mutate or fit any preprocessing parameters on the test fold.
    """
    groups = df.apply(_normalize_handle_group, axis=1)
    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)
    train_idx, test_idx = next(sgkf.split(df, df["label"], groups))
    train_df = df.iloc[train_idx]
    test_df = df.iloc[test_idx]

    train_unames = set(train_df["username"].dropna().str.lower())
    test_unames = set(test_df["username"].dropna().str.lower())
    overlap_exact = train_unames & test_unames

    train_groups = set(groups.iloc[train_idx])
    test_groups = set(groups.iloc[test_idx])
    overlap_groups = train_groups & test_groups

    return {
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "exact_username_overlap": len(overlap_exact),
        "near_duplicate_group_overlap": len(overlap_groups),
        "train_label_dist": {int(k): int(v) for k, v in train_df["label"].value_counts().sort_index().items()},
        "test_label_dist": {int(k): int(v) for k, v in test_df["label"].value_counts().sort_index().items()},
    }


def run_pipeline() -> Dict:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)

    # Load in priority order (highest label specificity first for Twitter deduplication)
    loaders = [
        ("osome_vendor_purchased_2019", lambda: load_osome_tweet_archive(
            "osome_vendor_purchased_2019", "vendor-purchased-2019.tar.gz", "osome_vendor_purchased_2019",
            {"bot": (2, "vendor_purchased_bot")}
        )),
        ("leadingindiaai_cresci_twitter", lambda: load_cresci_csv_pair(
            RAW_DIR / "leadingindiaai_fake_profiles" / "dataset" / "users.csv",
            RAW_DIR / "leadingindiaai_fake_profiles" / "dataset" / "fusers.csv",
            "leadingindiaai_cresci_twitter",
        )),
        ("adityasharma_cresci_e13_int", lambda: load_cresci_csv_pair(
            RAW_DIR / "adityasharma_fake_profile" / "data" / "users.csv",
            RAW_DIR / "adityasharma_fake_profile" / "data" / "fusers.csv",
            "adityasharma_cresci_e13_int",
        )),
        ("bharti_twitter_fake", lambda: load_cresci_csv_pair(
            RAW_DIR / "bharti_twitter_fake" / "genuine account.csv",
            RAW_DIR / "bharti_twitter_fake" / "fake_users.csv",
            "bharti_twitter_fake",
            use_python_latin1=True,
        )),
        ("osome_botometer_feedback_2019", lambda: load_osome_tweet_archive(
            "osome_botometer_feedback_2019", "botometer-feedback-2019.tar.gz", "osome_botometer_feedback_2019",
            {"human": (0, "human"), "bot": (1, "bot")}
        )),
        ("osome_verified_2019", lambda: load_osome_tweet_archive(
            "osome_verified_2019", "verified-2019.tar.gz", "osome_verified_2019",
            {"human": (0, "verified_human")}
        )),
        ("osome_celebrity_2019", lambda: load_osome_tweet_archive(
            "osome_celebrity_2019", "celebrity-2019.tar.gz", "osome_celebrity_2019",
            {"human": (0, "celebrity_human")}
        )),
        ("osome_midterm_2018", load_osome_midterm_2018),
        ("hf_twitter_human_bots", load_hf_twitter_human_bots),
        ("fcakyon_instafake_fake_v1", load_fcakyon_instafake_fake_v1),
        ("fcakyon_instafake_automated_v1", load_fcakyon_instafake_automated_v1),
        ("durgesh_insta_fake", load_durgesh_insta_fake),
    ]

    frames = []
    for name, fn in loaders:
        df_part = fn()
        print(f"Loaded {name}: {len(df_part)} rows")
        frames.append(df_part)

    deduped, dedup_stats = deduplicate_accounts(frames)
    unified = deduped[STANDARD_COLUMNS].copy()
    validation = validate_unified_dataset(unified)
    leakage_check = verify_leakage_free_split(unified)

    out_csv = PROCESSED_DIR / "unified_dataset.csv"
    unified.to_csv(out_csv, index=False)
    print(f"Saved {out_csv} ({len(unified)} rows, {len(unified.columns)} cols)")

    summary = {
        "deduplication": dedup_stats,
        "validation": validation,
        "leakage_check": leakage_check,
        "output_path": str(out_csv),
    }
    return summary


if __name__ == "__main__":
    summary = run_pipeline()
    print(json.dumps(summary, indent=2))

