import sqlite3
import json
from pathlib import Path
import pandas as pd


def clean_text(value: str) -> str:
    """Strip spaces and drop non-ASCII characters (e.g., ®) from text values."""
    if value is None:
        return ""
    return str(value).strip().encode("ascii", "ignore").decode("ascii")

# Load data from the Excel file using pandas
excel_file = Path(__file__).with_name("Product_Names.xlsx")
# Pull only the worksheet columns that hold the product name and rewards
data = pd.read_excel(
    excel_file,
    usecols=["Statement_Title", "Portfolio_Desc"],
    engine="openpyxl",
)
data = data.rename(
    columns={"Statement_Title": "product_name", "Portfolio_Desc": "eligible_rewards"}
)

# Filter out rows where product_name or eligible_rewards is missing, then clean/dedupe
data = data.dropna(subset=["product_name", "eligible_rewards"])
data["product_name"] = data["product_name"].apply(clean_text)
data["eligible_rewards"] = data["eligible_rewards"].apply(clean_text)
data = data.drop_duplicates(subset=["product_name", "eligible_rewards"])

# Create a connection to an SQLite database (it will create a file named 'test.db')
conn = sqlite3.connect("test.db")

# Create a cursor object to execute SQL commands
cursor = conn.cursor()

cursor.execute("""DROP TABLE IF EXISTS product_table""")

# Create a table to simulate the Hive table
cursor.execute("""
CREATE TABLE IF NOT EXISTS product_table (
product_name TEXT,
eligible_rewards TEXT
)
""")

# Insert data from the pandas DataFrame into the table
data.to_sql("product_table", conn, if_exists="append", index=False)

# Commit the changes and close the connection
conn.commit()
conn.close()
# Connect to the SQLite database
conn = sqlite3.connect("test.db")

# Query to fetch data from the SQLite table
query = "SELECT DISTINCT product_name, eligible_rewards FROM product_table"

# Execute the query and fetch results
cursor = conn.cursor()
cursor.execute(query)
rows = cursor.fetchall()

# Convert the results to JSON format while stripping garbage characters and duplicates
products = []
seen_pairs = set()
for row in rows:
    product_name = clean_text(row[0])
    eligible_rewards = clean_text(row[1])
    key = (product_name, eligible_rewards)
    if key in seen_pairs:
        continue
    seen_pairs.add(key)
    products.append({"product_name": product_name, "eligible_rewards": eligible_rewards})

# Save the JSON data to a file
output_file = Path(__file__).with_name("products.json")
with output_file.open("w", encoding="utf-8") as json_file:
    json.dump(products, json_file, indent=4)

print(f"Data has been written to {output_file}")

# Close the connection
cursor.close()
conn.close()
