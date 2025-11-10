import sqlite3
import json
# Create a connection to an SQLite database (it will create a file named 'test.db')
conn = sqlite3.connect("test.db")

# Create a cursor object to execute SQL commands
cursor = conn.cursor()

cursor.execute("""DROP TABLE IF EXISTS product_table""")

# Create a table to simulate the Hive table
cursor.execute("""
CREATE TABLE IF NOT EXISTS product_table (
product_name TEXT,
product_description TEXT
)
""")

# Insert some test data into the table
cursor.executemany("""INSERT INTO product_table (product_name, product_description)
VALUES (?, ?)
""", [
("Product A", "Description for Product A"),
("Product B", "Description for Product B"),
("Product C", "Description for Product C")
])

# Commit the changes and close the connection
conn.commit()
conn.close()


# Connect to the SQLite database
conn = sqlite3.connect("test.db")

# Query to fetch data from the SQLite table
query = "SELECT product_name, product_description FROM product_table"

# Execute the query and fetch results
cursor = conn.cursor()
cursor.execute(query)
rows = cursor.fetchall()

# Convert the results to JSON format
products = [{"product_name": row[0], "product_description": row[1]} for row in rows]

# Save the JSON data to a file
output_file = "products.json"
with open(output_file, "w") as json_file:
    json.dump(products, json_file, indent=4)

print(f"Data has been written to {output_file}")

# Close the connection
cursor.close()
conn.close()
