import csv
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import BASE_DIR
from app.models.categories import Categories
from app.models.etl_run import EtlRun
from app.models.games import Games
from app.models.publishers import Publishers

DATA_DIR = BASE_DIR / "app" / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_CSV = DATA_DIR / "sample" / "games_upload.csv"


def extract_csv(path: Path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def parse_int(v, min_val: int, max_val: int):
    s = str(v).strip() if v is not None else ""
    if not s.isdigit():
        return None
    val = int(s)
    if min_val <= val <= max_val:
        return val
    return None


def parse_rating(v):
    s = str(v).strip().replace(",", ".") if v is not None else ""
    try:
        val = float(s)
    except ValueError:
        return None
    if 0.0 <= val <= 10.0:
        return round(val, 2)
    return None


def transform_dataframe(raw: pd.DataFrame):
    df = raw.copy()

    df["name"] = df["name"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip()
    df["publisher"] = df["publisher"].astype(str).str.strip()
    df["min_players"] = pd.Series([parse_int(v, 1, 20) for v in df["min_players"]])
    df["max_players"] = pd.Series([parse_int(v, 1, 20) for v in df["max_players"]])
    df["play_time"] = pd.Series([parse_int(v, 5, 1000) for v in df["play_time"]])
    df["rating"] = pd.Series([parse_rating(v) for v in df["rating"]])

    valid = df["name"].ne("") & df["category"].ne("") & df["publisher"].ne("")
    for col in ["min_players", "max_players", "play_time", "rating"]:
        valid &= df[col].notna()
    valid &= df["min_players"] <= df["max_players"]

    rejected = df[~valid]
    ok = df[valid]
    clean = ok.drop_duplicates(subset=["name"], keep="last")
    return clean, rejected


def load_games(db: Session, games_df: pd.DataFrame, user_id: int):
    existing = {n.strip().lower() for n in db.scalars(select(Games.name))}
    cat_map = {c.name.lower(): c.id for c in db.scalars(select(Categories)).all()}
    pub_map = {p.name.lower(): p.id for p in db.scalars(select(Publishers)).all()}

    added = 0
    for row in games_df.itertuples(index=False):
        if row.name.lower() in existing:
            continue

        cat_key = row.category.lower()
        if cat_key not in cat_map:
            new_cat = Categories(name=row.category)
            db.add(new_cat)
            db.flush()
            cat_map[cat_key] = new_cat.id

        pub_key = row.publisher.lower()
        if pub_key not in pub_map:
            new_pub = Publishers(name=row.publisher)
            db.add(new_pub)
            db.flush()
            pub_map[pub_key] = new_pub.id

        db.add(
            Games(
                name=row.name,
                category_id=cat_map[cat_key],
                publisher_id=pub_map[pub_key],
                min_players=int(row.min_players),
                max_players=int(row.max_players),
                play_time=int(row.play_time),
                rating=float(row.rating),
                updated_by_id=user_id,
            )
        )
        added += 1

    db.commit()
    return added


def create_run(db: Session, mode: str, path: str, user_id: int):
    run = EtlRun(source_filename=path, started_by_id=user_id, mode=mode)
    db.add(run)
    db.commit()
    return run


def fail_run(db: Session, run: EtlRun, error: Exception):
    db.rollback()
    run.error = str(error)
    run.status = "failed"
    run.finished_at = datetime.now()
    db.commit()


def finish_run(db: Session, run: EtlRun, extracted: int, rejected: int):
    run.finished_at = datetime.now()
    run.status = "finished"
    run.rows_extracted = extracted
    run.rows_rejected = rejected
    db.commit()


def run_etl(db: Session, path: Path, user_id: int):
    run = create_run(db, "etl", path.name, user_id)
    try:
        rows = extract_csv(path)
        clean, rejected = transform_dataframe(
            pd.DataFrame(
                rows,
                columns=[
                    "name",
                    "category",
                    "publisher",
                    "min_players",
                    "max_players",
                    "play_time",
                    "rating",
                ],
            )
        )
        load_games(db, clean, user_id)
        finish_run(db, run, len(rows), len(rejected))
    except Exception as e:
        fail_run(db, run, e)
    return run


def list_sources():
    sources = ["sample"]
    if UPLOAD_DIR.exists():
        sources += sorted(p.name for p in UPLOAD_DIR.iterdir() if p.is_file())
    return sources


def resolve_source(name: str):
    if name:
        candidate = UPLOAD_DIR / Path(name).name
        if candidate.exists():
            return candidate
    return SAMPLE_CSV
