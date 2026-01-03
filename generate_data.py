import mysql.connector
from random import randint, choice, uniform
from datetime import datetime, timedelta
import random

# Connect to DB (update credentials)
# Set environment variable DB_PASSWORD or update the password here
import os
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password=os.getenv('DB_PASSWORD', 'sql12345'),  # Use environment variable or default
    database='walmart_retailer'
)
cursor = conn.cursor()

# Sample realistic data lists
brands = ['PepsiCo', 'Coca-Cola', 'Procter & Gamble', 'Kellogg', 'General Mills', 'Nestle', 'Unilever', 'Mars', 'Colgate-Palmolive', 'Johnson & Johnson', 'Kraft Heinz', 'Mondelez', 'Campbell', 'Clorox', 'Kimberly-Clark', 'Reckitt Benckiser', 'SC Johnson', 'Henkel', 'Church & Dwight', 'Edgewell']
product_names = ['Pepsi Cola', 'Diet Pepsi', 'Coca-Cola', 'Diet Coke', 'Mountain Dew', 'Sprite', 'Fanta', 'Dr Pepper', 'Gatorade', 'Aquafina Water', 'Tropicana Juice', 'Lays Chips', 'Doritos', 'Cheetos', 'Ruffles', 'Quaker Oats', 'Capn Crunch', 'Life Cereal', 'Cheerios', 'Honey Nut Cheerios', 'Frosted Flakes', 'Special K', 'Rice Krispies', 'Lucky Charms', 'Cinnamon Toast Crunch', 'Nesquik Chocolate Milk', 'KitKat', 'Snickers', 'Twix', 'M&Ms', 'Milky Way', 'Dove Soap', 'Ivory Soap', 'Colgate Toothpaste', 'Crest Toothpaste', 'Listerine Mouthwash', 'Tylenol', 'Motrin', 'Benadryl', 'Heinz Ketchup', 'Kraft Mac & Cheese', 'Oreo Cookies', 'Ritz Crackers', 'Campbell Soup', 'Progresso Soup', 'Clorox Bleach', 'Pine-Sol Cleaner', 'Windex', 'Scott Toilet Paper', 'Kleenex Tissues', 'Lysol Disinfectant', 'Febreze Air Freshener', 'Glade Air Freshener', 'Arm & Hammer Baking Soda', 'Tide Detergent', 'Downy Softener', 'Bounce Sheets', 'Schick Razors', 'Edge Shave Gel']
sizes = ['12 oz', '16 oz', '20 oz', '1 liter', '2 liter', '12 pack', '24 pack', '5 lb', '10 oz box', '16 oz bag']
states = ['CA', 'TX', 'NY']
cities = ['Los Angeles', 'San Francisco', 'Dallas', 'Houston', 'New York', 'Buffalo']
vendors = ['PepsiCo Inc', 'Coca-Cola Company', 'P&G Distributors', 'Kellogg Suppliers', 'General Mills Wholesale']

# Insert Brands
for name in brands[:20]:  # 20 brands
    cursor.execute("INSERT INTO Brands (name) VALUES (%s)", (name,))

# Insert ProductTypes (hierarchy: e.g., Beverage > Soda > Cola)
types = [
    ('Food', None), ('Beverage', 1), ('Soda', 2), ('Cola', 3), ('Juice', 2), ('Water', 2),
    ('Snack', 1), ('Cereal', 1), ('Cleaner', None), ('Drug', None), ('Personal Care', None)
]
for name, parent in types:
    cursor.execute("INSERT INTO ProductTypes (name, parent_type_id) VALUES (%s, %s)", (name, parent))

# Insert Products (100 products)
for i in range(100):
    name = choice(product_names)
    upc = f'UPC{randint(100000,999999)}'
    size = choice(sizes)
    brand_id = randint(1, 20)
    cursor.execute("INSERT INTO Products (upc, name, size, brand_id) VALUES (%s, %s, %s, %s)", (upc, name, size, brand_id))
    # Assign types (1-3 per product)
    for _ in range(randint(1,3)):
        type_id = randint(1, len(types))
        cursor.execute("INSERT INTO ProductTypeAssignments (product_id, type_id) VALUES (%s, %s)", (i+1, type_id))

# Insert Vendors (5)
for name in vendors:
    cursor.execute("INSERT INTO Vendors (name) VALUES (%s)", (name,))
# Assign brands to vendors (random)
for vendor_id in range(1,6):
    for _ in range(randint(3,8)):
        brand_id = randint(1,20)
        cursor.execute("INSERT IGNORE INTO VendorBrands (vendor_id, brand_id) VALUES (%s, %s)", (vendor_id, brand_id))

# Insert Stores (10 in 3 states)
for i in range(10):
    name = f'Walmart Store {i+1}'
    address = f'{randint(100,9999)} Main St'
    city = choice(cities)
    state = choice(states)
    zip_code = f'{randint(10000,99999)}'
    hours = '8AM-10PM'
    cursor.execute("INSERT INTO Stores (name, address, city, state, zip, hours) VALUES (%s, %s, %s, %s, %s, %s)", (name, address, city, state, zip_code, hours))

# Insert Inventory (for each store, 50-80 products)
for store_id in range(1,11):
    for product_id in random.sample(range(1,101), randint(50,80)):
        quantity = randint(5,100)
        price = uniform(1.0, 20.0)
        min_quantity = randint(5,15)
        cursor.execute("INSERT INTO Inventory (store_id, product_id, quantity, price, min_quantity) VALUES (%s, %s, %s, %s, %s)", (store_id, product_id, quantity, price, min_quantity))

# Insert Customers (50)
customer_names = ['John Doe', 'Jane Smith', 'Alice Johnson', 'Bob Brown', 'Charlie Davis'] * 10  # Repeat for variety
for i in range(50):
    name = customer_names[i]
    email = f'customer{i+1}@example.com' if randint(0,1) else None
    phone = f'555-{randint(1000,9999)}' if randint(0,1) else None
    cursor.execute("INSERT INTO Customers (name, email, phone) VALUES (%s, %s, %s)", (name, email, phone))

# Insert Purchases and Items (200 purchases, some anonymous, over past year)
start_date = datetime.now() - timedelta(days=365)
for i in range(200):
    customer_id = choice([None] + list(range(1,51)))  # 50% anonymous
    store_id = randint(1,10)
    purchase_date = start_date + timedelta(days=randint(0,365))
    num_items = randint(1,10)
    total = 0
    cursor.execute("INSERT INTO Purchases (customer_id, store_id, purchase_date, total) VALUES (%s, %s, %s, %s)", (customer_id, store_id, purchase_date, 0))
    purchase_id = cursor.lastrowid
    for _ in range(num_items):
        product_id = randint(1,100)
        quantity = randint(1,5)
        price = uniform(1.0,20.0)  # Fetch from inventory ideally, but random for sim
        total += price * quantity
        cursor.execute("INSERT INTO PurchaseItems (purchase_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)", (purchase_id, product_id, quantity, price))
        # Update inventory (simulate sale)
        cursor.execute("UPDATE Inventory SET quantity = quantity - %s WHERE store_id = %s AND product_id = %s", (quantity, store_id, product_id))
    cursor.execute("UPDATE Purchases SET total = %s WHERE purchase_id = %s", (total, purchase_id))

# Commit and close
conn.commit()
cursor.close()
conn.close()
print("Data generated successfully.")