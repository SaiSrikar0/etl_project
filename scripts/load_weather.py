#import necessary libraries
import os
import time
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv

#initialize supabase
load_dotenv()
supabase = create_client(os.getenv("supabase_url"), os.getenv("supabase_key"))

#function to load weather data into supabase
def load_to_supabase():

    #load cleaned csv
    csv_path = "../data/staged/_weather_cleaned.csv"
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"{csv_path} does not exist.")
    
    df = pd.read_csv(csv_path)  

    #convert timestamps to strings
    df["time"] = pd.to_datetime(df["time"]).dt.strftime('%Y-%m-%d %H:%M:%S')
    df["extracted_at"] = pd.to_datetime(df["extracted_at"]).dt.strftime('%Y-%m-%d %H:%M:%S')

    batch_size = 20
    for i in range(0, len(df), batch_size):
        batch_df = df.iloc[i:i + batch_size]
        batch = batch_df.where(pd.notnull(batch_df), None).to_dict("records")
        values = [
            (
                f"('{r['time']}', "
                f"{r.get('temperature_C', 'NULL')}, "
                f"{r.get('humidity_percent', 'NULL')}, "
                f"{r.get('wind_speed_kmph', 'NULL')}, "
                f"'{r.get('city', 'Hyderabad')}', "
                f"'{r['extracted_at']}')"
            )
            for r in batch
        ]
        
        insert_sql = f"""
        INSERT INTO weather_data (time, temperature_C, humidity_percent, wind_speed_kmph, city, extracted_at) VALUES {', '.join(values)};
        """

        # REMOTE PROCEDURE CALL = to run SQL code inside the database from the python Script
        supabase.rpc("execute_sql", {"query": insert_sql}).execute()
        print(f"Inserted rows {i+1} to {min(i + batch_size, len(df))}")
        time.sleep(0.5)

    print("Data loading complete.")

if __name__ == "__main__":
    load_to_supabase()