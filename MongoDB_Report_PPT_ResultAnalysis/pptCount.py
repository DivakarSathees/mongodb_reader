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
DB_NAME = "ppt_database"

# --- MongoDB Atlas connection ---
MONGO_URI = (
    # f"mongodb+srv://Divakar:HIGHjump@cluster0.grfzp.mongodb.net/ppt_database?retryWrites=true&w=majority&appName=Cluster0"
    "mongodb+srv://divakar:HIGHjump308@pptgenerator.alvk6tl.mongodb.net/?retryWrites=true&w=majority&appName=PptGenerator"
    )
print("Connecting to MongoDB Atlas...")

client = MongoClient(MONGO_URI,
                     tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=5000
)

db = client[DB_NAME]
total_files = db.fs.files.count_documents({})
print("Total GridFS files:", total_files)
fs = gridfs.GridFS(db, collection="fs")

# cursor = (
#     db.fs.files
#     .find({
#         "uploadDate": {
#             "$gte": start_of_previous_month,
#             "$lt": start_of_current_month
#         }
#     })
# )
count = db.fs.files.count_documents({
    "uploadDate": {
        "$gte": start_of_previous_month,
        "$lt": start_of_current_month
    }
})

print(f"Previous month files ({start_of_previous_month.date()} to {start_of_current_month.date()}):", count)
