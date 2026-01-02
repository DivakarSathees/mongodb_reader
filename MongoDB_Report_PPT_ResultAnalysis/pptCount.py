from pymongo import MongoClient
import gridfs
import certifi
import pandas as pd
from io import BytesIO
from urllib.parse import quote_plus
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta

def analyze_ppt_files(db=None, start_of_previous_month=None, start_of_current_month=None, dry_run=False):
    """Analyze PPT files stored in GridFS collection 'fs' of the provided `db`.

    If `dry_run=True`, simulate results without accessing the database.
    Returns a dict with total files and the count for the given date range.
    """
    if dry_run:
        print("Dry run: PPT analysis (no DB).")
        total_files = 2
        previous_count = 1
        print("Total GridFS files:", total_files)
        start_str = f"{start_of_previous_month.date()}" if start_of_previous_month else "N/A"
        end_str = f"{start_of_current_month.date()}" if start_of_current_month else "N/A"
        print(f"Previous month files ({start_str} to {end_str}):", previous_count)
        return {"total_files": total_files, "previous_month_count": previous_count}

    total_files = db.fs.files.count_documents({})
    # print("Total GridFS files:", total_files)

    fs = gridfs.GridFS(db, collection="fs")

    count = db.fs.files.count_documents({
        "uploadDate": {
            "$gte": start_of_previous_month,
            "$lt": start_of_current_month
        }
    })

    print(f"Previous month PPT files Generated ({start_of_previous_month.date()} to {start_of_current_month.date()}):", count)
    return {"total_files": total_files, "previous_month_count": count}


if __name__ == "__main__":
    # Compute date range
    now = datetime.now(timezone.utc)
    start_of_current_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    start_of_previous_month = start_of_current_month - relativedelta(months=1)

    print("Current time (UTC):", now)
    print("Start of current month (UTC):", start_of_current_month)
    print("Start of previous month (UTC):", start_of_previous_month)

    # --- credentials ---
    USERNAME = quote_plus("Divakar")
    PASSWORD = quote_plus("HIGHjump")
    CLUSTER_URL = "cluster0.grfzp.mongodb.net"
    DB_NAME = "ppt_database"

    # --- MongoDB Atlas connection ---
    MONGO_URI = (
        "mongodb+srv://divakar:HIGHjump308@pptgenerator.alvk6tl.mongodb.net/?retryWrites=true&w=majority&appName=PptGenerator"
    )
    print("Connecting to MongoDB Atlas...")

    client = MongoClient(MONGO_URI,
                         tls=True,
                         tlsCAFile=certifi.where(),
                         serverSelectionTimeoutMS=5000
                         )

    db = client[DB_NAME]

    analyze_ppt_files(db, start_of_previous_month, start_of_current_month)
