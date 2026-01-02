from pymongo import MongoClient
import gridfs
import certifi
import pandas as pd
from io import BytesIO
from urllib.parse import quote_plus
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta


def analyze_row_counts(db=None, start_of_previous_month=None, start_of_current_month=None, dry_run=False):
    """Analyze Excel files stored in GridFS collection 'uploads' of the provided `db`.

    If `dry_run=True`, simulate results without accessing the database.
    Reads each file for the given date range and prints per-file row counts and total rows.
    Returns a dict with previous month file count and total rows.
    """
    if dry_run:
        print("Dry run: Row count analysis (no DB).")
        total_files = 1
        print("Total GridFS files:", total_files)

        print("Processing files...")
        # Simulate one file
        print(f"File ID: DRY1 → test.xlsx → 10 rows")
        total_rows = 10
        previous_count = 1
        print("Previous month files:", previous_count)
        print(f"Total rows in previous month files from {start_of_previous_month.date() if start_of_previous_month else 'N/A'} to {start_of_current_month.date() if start_of_current_month else 'N/A'}: {total_rows}")
        return {"previous_month_count": previous_count, "total_rows": total_rows}

    total_files = db.uploads.files.count_documents({})
    # print("Total GridFS files:", total_files)

    uploads = gridfs.GridFS(db, collection="uploads")

    cursor = (
        db.uploads.files
        .find({
            "uploadDate": {
                "$gte": start_of_previous_month,
                "$lt": start_of_current_month
            }
        })
        .sort("uploadDate", 1)
    )

    count = db.uploads.files.count_documents({
        "uploadDate": {
            "$gte": start_of_previous_month,
            "$lt": start_of_current_month
        }
    })

    print("Processing files...")
    total_rows = 0

    for file_doc in cursor:
        grid_out = uploads.get(file_doc["_id"])
        excel_bytes = grid_out.read()

        df = pd.read_excel(BytesIO(excel_bytes))
        row_count = len(df)
        # print id
        print(f"File ID: {file_doc['_id']} → {file_doc['filename']} → {row_count} rows")
        total_rows += row_count

    print("Previous month AI Analysis files:", count)
    print(f"Total rows in previous month files from {start_of_previous_month.date()} to {start_of_current_month.date()}: {total_rows}")

    return {"previous_month_count": count, "total_rows": total_rows}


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
    DB_NAME = "AnalysisReport"

    # --- MongoDB Atlas connection ---
    MONGO_URI = (
        f"mongodb+srv://Divakar:HIGHjump@cluster0.grfzp.mongodb.net/AnalysisReport?retryWrites=true&w=majority&appName=Cluster0"
    )
    print("Connecting to MongoDB Atlas...")

    client = MongoClient(MONGO_URI,
                         tls=True,
                         tlsCAFile=certifi.where(),
                         serverSelectionTimeoutMS=5000
                         )

    db = client[DB_NAME]

    analyze_row_counts(db, start_of_previous_month, start_of_current_month)
