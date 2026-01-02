from pymongo import MongoClient
import gridfs
import certifi
import pandas as pd
from io import BytesIO
from urllib.parse import quote_plus
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta

# current time (UTC, same as MongoDB)
now = datetime.now(timezone.utc)

# start of current month
start_of_current_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

# start of previous month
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
total_files = db.uploads.files.count_documents({})
print("Total GridFS files:", total_files)
uploads = gridfs.GridFS(db, collection="uploads")

# --- Skip first 508 files ---
# cursor = (
#     db.uploads.files
#     .find()
#     .sort("uploadDate", 1)   # mandatory for skip
#     .skip(508)
# )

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
    print("File ID:", file_doc["_id"])
    print(f"{file_doc['filename']} → {row_count} rows")
    total_rows += row_count
print("Previous month files:", count)

print(f"Total rows in previous month files from {start_of_previous_month.date()} to {start_of_current_month.date()}: {total_rows}")
