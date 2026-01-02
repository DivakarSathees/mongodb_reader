# Main script for MongoDB Report PPT and Result Analysis, make appropriate imports and call functions from pptCount.py and rowCount.py as needed.
from pptCount import analyze_ppt_files
from rowCount import analyze_row_counts
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta
import gridfs
import certifi
from urllib.parse import quote_plus
from pymongo import MongoClient
import pandas as pd
from io import BytesIO  
def parse_arguments():
    import argparse
    parser = argparse.ArgumentParser(description='MongoDB Report PPT and Result Analysis')
    parser.add_argument('--ppt', type=str, help='Path to the PPT files')
    parser.add_argument('--row', type=str, help='Path to the row count file')
    parser.add_argument('--dry-run', action='store_true', help='Run without connecting to MongoDB; simulate results')
    return parser.parse_args()


def main():
    # Parse command line arguments
    args = parse_arguments()

    # current time (UTC, same as MongoDB)
    now = datetime.now(timezone.utc)

    # start of current month
    start_of_current_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # start of previous month
    start_of_previous_month = start_of_current_month - relativedelta(months=1)

    # print("Current time (UTC):", now)
    # print("Start of current month (UTC):", start_of_current_month)
    # print("Start of previous month (UTC):", start_of_previous_month)

    # If dry-run is requested, skip making DB connections and simulate results
    if args.dry_run:
        print("Dry run: skipping DB connections and simulating results.")
        db_row = None
        db_ppt = None
    else:
        # --- credentials ---
        USERNAME = quote_plus("Divakar")
        PASSWORD = quote_plus("HIGHjump")
        CLUSTER_URL = "cluster0.grfzp.mongodb.net"
        DB_NAME_ROW = "AnalysisReport"
        DB_NAME_PPT = "ppt_database"

        # --- MongoDB Atlas connection for Row Count ---
        MONGO_URI_ROW = (
            f"mongodb+srv://Divakar:{PASSWORD}@{CLUSTER_URL}/{DB_NAME_ROW}?retryWrites=true&w=majority" 
        )
        print("Connecting to MongoDB Atlas for Row Count...")
        client_row = MongoClient(MONGO_URI_ROW,
                             tls=True,
                             tlsCAFile=certifi.where(),
                             serverSelectionTimeoutMS=5000
        )
        db_row = client_row[DB_NAME_ROW]

        # --- MongoDB Atlas connection for PPT Count ---
        MONGO_URI_PPT = (
            "mongodb+srv://divakar:HIGHjump308@pptgenerator.alvk6tl.mongodb.net/?retryWrites=true&w=majority&appName=PptGenerator"
        )
        print("Connecting to MongoDB Atlas for PPT Count...")
        client_ppt = MongoClient(MONGO_URI_PPT,
                             tls=True,
                             tlsCAFile=certifi.where(),
                             serverSelectionTimeoutMS=5000
        )
        db_ppt = client_ppt[DB_NAME_PPT]

    # Analyze Row Counts
    analyze_row_counts(db_row, start_of_previous_month, start_of_current_month, dry_run=args.dry_run)

    # Analyze PPT Files
    analyze_ppt_files(db_ppt, start_of_previous_month, start_of_current_month, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
