"""
ingest.py -- daily MTG sealed price ingest
Run directly (python ingest.py) or via Windows Task Scheduler.

Environment variables (optional):
  MTG_DATA_DIR   path to folder containing <set_code>_prices.json files
                 default: data/Prices   (relative to this file)
  MTG_DB_PATH    path to the SQLite database
                 default: data/price_history.db  (relative to this file)

Workflow:
  1. For every set in SET_ARCHETYPES, check if a JSON file exists in DATA_DIR.
  2. Load it and upsert rows into the SQLite database (INSERT OR IGNORE -- keeps
     existing rows, only adds dates not yet stored).
  3. Print a summary of new rows added.

To schedule (Windows Task Scheduler):
  Action: python  Arguments: "C:\\...\\ingest.py"
  Trigger: Daily at whatever time you like.
"""
import json, os, pathlib, sqlite3
import pandas as pd
from datetime import datetime

HERE = pathlib.Path(__file__).parent

DATA_DIR = pathlib.Path(os.getenv("MTG_DATA_DIR", HERE / "data" / "Prices"))
DB_PATH  = pathlib.Path(os.getenv("MTG_DB_PATH",  HERE / "data" / "price_history.db"))

DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Keep in sync with SET_ARCHETYPES in the notebook
SET_ARCHETYPES = {
    # Out of Print
    "cn2": ("Conspiracy: Take the Crown",                   "Out of Print"),
    "emn": ("Eldritch Moon",                                "Out of Print"),
    "kld": ("Kaladesh",                                     "Out of Print"),
    "aer": ("Aether Revolt",                                "Out of Print"),
    "mm3": ("Modern Masters 2017",                          "Out of Print"),
    "akh": ("Amonkhet",                                     "Out of Print"),
    "hou": ("Hour of Devastation",                          "Out of Print"),
    "xln": ("Ixalan",                                       "Out of Print"),
    "ima": ("Iconic Masters",                               "Out of Print"),
    "rix": ("Rivals of Ixalan",                             "Out of Print"),
    "a25": ("Masters 25",                                   "Out of Print"),
    "dom": ("Dominaria",                                    "Out of Print"),
    "bbd": ("Battlebond",                                   "Out of Print"),
    "m19": ("Core Set 2019",                                "Out of Print"),
    "grn": ("Guilds of Ravnica",                            "Out of Print"),
    "uma": ("Ultimate Masters",                             "Out of Print"),
    "rna": ("Ravnica Allegiance",                           "Out of Print"),
    "war": ("War of the Spark",                             "Out of Print"),
    "mh1": ("Modern Horizons",                              "Out of Print"),
    "m20": ("Core Set 2020",                                "Out of Print"),
    "eld": ("Throne of Eldraine",                           "Out of Print"),
    "thb": ("Theros Beyond Death",                          "Out of Print"),
    "iko": ("Ikoria: Lair of Behemoths",                    "Out of Print"),
    "m21": ("Core Set 2021",                                "Out of Print"),
    "jmp": ("Jumpstart",                                    "Out of Print"),
    "znr": ("Zendikar Rising",                              "Out of Print"),
    "khm": ("Kaldheim",                                     "Out of Print"),
    "stx": ("Strixhaven: School of Mages",                  "Out of Print"),
    "mh2": ("Modern Horizons 2",                            "Volatile Chase"),
    "afr": ("Adventures in the Forgotten Realms",           "IP Branding"),
    "mid": ("Innistrad: Midnight Hunt",                     "Out of Print"),
    "vow": ("Innistrad: Crimson Vow",                       "Out of Print"),
    "neo": ("Kamigawa: Neon Dynasty",                       "Out of Print"),
    "snc": ("Streets of New Capenna",                       "Out of Print"),
    "2x2": ("Double Masters 2022",                          "Volatile Chase"),
    "clb": ("Commander Legends: Battle for Baldur's Gate",  "IP Branding"),
    "dmu": ("Dominaria United",                             "Out of Print"),
    "bro": ("The Brothers War",                             "Out of Print"),
    "j22": ("Jumpstart 2022",                               "Out of Print"),
    "one": ("Phyrexia: All Will Be One",                    "Out of Print"),
    "mom": ("March of the Machine",                         "Out of Print"),
    # Volatile Chase
    "ema": ("Eternal Masters",                              "Volatile Chase"),
    "mm2": ("Modern Masters 2015",                          "Volatile Chase"),
    "mm1": ("Modern Masters",                               "Volatile Chase"),
    "2xm": ("Double Masters",                               "Volatile Chase"),
    "mh3": ("Modern Horizons 3",                            "Volatile Chase"),
    # Standard
    "mat": ("March of the Machine: The Aftermath",          "Standard"),
    "woe": ("Wilds of Eldraine",                            "Standard"),
    "lci": ("The Lost Caverns of Ixalan",                   "Standard"),
    "mkm": ("Murders at Karlov Manor",                      "Standard"),
    "otj": ("Outlaws of Thunder Junction",                  "Standard"),
    "blb": ("Bloomburrow",                                  "Standard"),
    "dsk": ("Duskmourn: House of Horror",                   "Standard"),
    # IP Branding
    "ltr": ("The Lord of the Rings: Tales of Middle-earth",  "IP Branding"),
    "fin": ("Final Fantasy",                                "IP Branding"),
    "spg": ("Marvel's Spider-Man",                          "IP Branding"),
}


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS price_snapshots ("
        " set_code TEXT, set_name TEXT, archetype TEXT,"
        " date TEXT, price REAL, PRIMARY KEY (set_code, date))"
    )
    conn.commit()
    return conn


def upsert_df(conn, df, set_code, set_name, archetype):
    rows = df.copy()
    rows["date"]  = pd.to_datetime(rows["Timestamp"], unit="ms").dt.strftime("%Y-%m-%d")
    rows["price"] = rows["Price"]
    new = 0
    for _, r in rows.iterrows():
        cur = conn.execute(
            "INSERT OR IGNORE INTO price_snapshots"
            " (set_code, set_name, archetype, date, price) VALUES (?,?,?,?,?)",
            (set_code, set_name, archetype, r["date"], r["price"]),
        )
        new += cur.rowcount
    conn.commit()
    return new


def ingest():
    conn = get_conn()
    total_new = 0
    run_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{run_at}] Ingesting from {DATA_DIR}")
    for set_code, (set_name, archetype) in SET_ARCHETYPES.items():
        fp = DATA_DIR / f"{set_code}_prices.json"
        if not fp.exists():
            continue
        try:
            with open(fp, encoding="utf-8") as f:
                data = json.load(f)
            market = data.get("market", [])
            if not market:
                continue
            df = pd.DataFrame(market, columns=["Timestamp", "Price"])
            new = upsert_df(conn, df, set_code, set_name, archetype)
            if new:
                print(f"  {set_name:<45}  +{new:>5} rows")
            total_new += new
        except Exception as e:
            print(f"  ERROR {fp.name}: {e}")
    conn.close()

    conn2 = sqlite3.connect(DB_PATH)
    total_rows = conn2.execute("SELECT COUNT(*) FROM price_snapshots").fetchone()[0]
    total_sets = conn2.execute("SELECT COUNT(DISTINCT set_code) FROM price_snapshots").fetchone()[0]
    conn2.close()
    print(f"\nDone. +{total_new:,} new rows | DB: {total_rows:,} rows across {total_sets} sets")


if __name__ == "__main__":
    ingest()
