import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

file_list = [ "Album.csv", "Artist.csv", "Customer.csv", 
    "Employee.csv", "Genre.csv", "Invoice.csv", "InvoiceLine.csv", 
    "MediaType.csv", "Playlist.csv", "PlaylistTrack.csv", "Track.csv" ]



# postgreSQL connection parameters
url = os.getenv("DATABASE_URL")
if not url:
    raise ValueError("DATABASE_URL not set in .env")

engine = create_engine(url)



print("\n---Uploading CSV files to PostgreSQL........---")
for file in file_list:
    try: 
        temp_df = pd.read_csv(file)
        table_name = file.split('.')[0].lower()
        temp_df.columns = [col.lower() for col in temp_df.columns]
        temp_df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"{table_name} table created successfully.")
    except Exception as e:
        print(f"Error Uploading {file}: {e}")



print("\n---Verifying table 'Artist'---")
with engine.connect() as connection:
    try:
        result = connection.execute(text("SELECT * FROM Artist LIMIT 5;"))
        for row in result:
            print(f"  {row}")
    except Exception as e:
        print(f"Error querying Artist table: {e}")  
print("\n Done!")