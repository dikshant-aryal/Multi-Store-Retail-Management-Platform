from flask import Flask, request, render_template_string, redirect, session
import mysql.connector
from datetime import datetime
import os
import threading

app = Flask(__name__)
app.secret_key = 'walmart_retailer_secret_key_2025'  # For session management

# DB connection configuration
# Set environment variable DB_PASSWORD or update the password here
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', 'sql12345'),  # Use environment variable or default
    'database': 'walmart_retailer'
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

# Initialize cart in session
def get_cart():
    if 'cart' not in session:
        session['cart'] = []
    return session['cart']

# Web Interface for Online Customers (Store ID 1 as 'online')
@app.route('/')
def home():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    # Get featured products
    cursor.execute("""
        SELECT p.product_id, p.name, p.size, p.upc, i.price, i.quantity, b.name as brand_name
        FROM Products p
        JOIN Inventory i ON p.product_id = i.product_id
        LEFT JOIN Brands b ON p.brand_id = b.brand_id
        WHERE i.store_id = 1 AND i.quantity > 0
        ORDER BY p.name
        LIMIT 20
    """)
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    
    cart = get_cart()
    cart_count = sum(item['quantity'] for item in cart)
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Walmart Online Shopping</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .header { background: #004c91; color: white; padding: 20px; border-radius: 5px; }
            .header h1 { margin: 0; }
            .nav { margin: 20px 0; }
            .nav a { margin-right: 15px; padding: 10px 15px; background: #0071ce; color: white; 
                     text-decoration: none; border-radius: 3px; }
            .nav a:hover { background: #005a9e; }
            .cart-badge { background: #ffc220; color: #000; padding: 2px 8px; border-radius: 10px; 
                          font-size: 12px; margin-left: 5px; }
            .search-box { margin: 20px 0; }
            .search-box input { padding: 10px; width: 300px; font-size: 16px; }
            .search-box button { padding: 10px 20px; background: #ffc220; border: none; 
                                font-size: 16px; cursor: pointer; }
            .products { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); 
                       gap: 20px; margin-top: 20px; }
            .product-card { background: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .product-card h3 { margin: 0 0 10px 0; color: #004c91; }
            .product-card .price { font-size: 24px; color: #0071ce; font-weight: bold; margin: 10px 0; }
            .product-card .stock { color: #666; font-size: 14px; }
            .product-card button { background: #ffc220; border: none; padding: 10px 20px; 
                                  cursor: pointer; border-radius: 3px; width: 100%; margin-top: 10px; }
            .product-card button:hover { background: #ffb300; }
            .product-card button:disabled { background: #ccc; cursor: not-allowed; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🛒 Walmart Online Shopping</h1>
        </div>
        <div class="nav">
            <a href="/">Home</a>
            <a href="/products">All Products</a>
            <a href="/cart">Shopping Cart <span class="cart-badge">{{ cart_count }}</span></a>
        </div>
        <div class="search-box">
            <form action="/search" method="post">
                <input type="text" name="query" placeholder="Search products..." required>
                <button type="submit">Search</button>
            </form>
        </div>
        <h2>Featured Products</h2>
        <div class="products">
            {% for product in products %}
            <div class="product-card">
                <h3>{{ product.name }}</h3>
                <p><strong>Brand:</strong> {{ product.brand_name or 'N/A' }}</p>
                <p><strong>Size:</strong> {{ product.size }}</p>
                <p class="price">${{ "%.2f"|format(product.price) }}</p>
                <p class="stock">In Stock: {{ product.quantity }}</p>
                <form action="/add_to_cart" method="post" style="margin: 0;">
                    <input type="hidden" name="product_id" value="{{ product.product_id }}">
                    <input type="hidden" name="product_name" value="{{ product.name }}">
                    <input type="hidden" name="price" value="{{ product.price }}">
                    <button type="submit" {% if product.quantity <= 0 %}disabled{% endif %}>
                        Add to Cart
                    </button>
                </form>
            </div>
            {% endfor %}
        </div>
    </body>
    </html>
    """, products=products, cart_count=cart_count)

@app.route('/products')
def products():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.product_id, p.name, p.size, p.upc, i.price, i.quantity, b.name as brand_name
        FROM Products p
        JOIN Inventory i ON p.product_id = i.product_id
        LEFT JOIN Brands b ON p.brand_id = b.brand_id
        WHERE i.store_id = 1 AND i.quantity > 0
        ORDER BY p.name
    """)
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    
    cart = get_cart()
    cart_count = sum(item['quantity'] for item in cart)
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>All Products - Walmart</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .header { background: #004c91; color: white; padding: 20px; border-radius: 5px; }
            .nav { margin: 20px 0; }
            .nav a { margin-right: 15px; padding: 10px 15px; background: #0071ce; color: white; 
                     text-decoration: none; border-radius: 3px; }
            .products { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); 
                       gap: 20px; margin-top: 20px; }
            .product-card { background: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .product-card h3 { margin: 0 0 10px 0; color: #004c91; }
            .product-card .price { font-size: 24px; color: #0071ce; font-weight: bold; margin: 10px 0; }
            .product-card button { background: #ffc220; border: none; padding: 10px 20px; 
                                  cursor: pointer; border-radius: 3px; width: 100%; margin-top: 10px; }
        </style>
    </head>
    <body>
        <div class="header"><h1>All Products</h1></div>
        <div class="nav">
            <a href="/">Home</a>
            <a href="/products">All Products</a>
            <a href="/cart">Cart ({{ cart_count }})</a>
        </div>
        <div class="products">
            {% for product in products %}
            <div class="product-card">
                <h3>{{ product.name }}</h3>
                <p><strong>Brand:</strong> {{ product.brand_name or 'N/A' }}</p>
                <p><strong>Size:</strong> {{ product.size }}</p>
                <p class="price">${{ "%.2f"|format(product.price) }}</p>
                <p>Stock: {{ product.quantity }}</p>
                <form action="/add_to_cart" method="post">
                    <input type="hidden" name="product_id" value="{{ product.product_id }}">
                    <input type="hidden" name="product_name" value="{{ product.name }}">
                    <input type="hidden" name="price" value="{{ product.price }}">
                    <button type="submit" {% if product.quantity <= 0 %}disabled{% endif %}>Add to Cart</button>
                </form>
            </div>
            {% endfor %}
        </div>
    </body>
    </html>
    """, products=products, cart_count=cart_count)

@app.route('/search', methods=['POST'])
def search():
    query = request.form['query']
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.product_id, p.name, p.size, p.upc, i.price, i.quantity, b.name as brand_name
        FROM Products p
        JOIN Inventory i ON p.product_id = i.product_id
        LEFT JOIN Brands b ON p.brand_id = b.brand_id
        WHERE p.name LIKE %s AND i.store_id = 1 AND i.quantity > 0
        ORDER BY p.name
    """, (f'%{query}%',))
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    
    cart = get_cart()
    cart_count = sum(item['quantity'] for item in cart)
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Search Results - Walmart</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .header { background: #004c91; color: white; padding: 20px; border-radius: 5px; }
            .nav { margin: 20px 0; }
            .nav a { margin-right: 15px; padding: 10px 15px; background: #0071ce; color: white; 
                     text-decoration: none; border-radius: 3px; }
            .products { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); 
                       gap: 20px; margin-top: 20px; }
            .product-card { background: white; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .product-card h3 { margin: 0 0 10px 0; color: #004c91; }
            .product-card .price { font-size: 24px; color: #0071ce; font-weight: bold; margin: 10px 0; }
            .product-card button { background: #ffc220; border: none; padding: 10px 20px; 
                                  cursor: pointer; border-radius: 3px; width: 100%; margin-top: 10px; }
        </style>
    </head>
    <body>
        <div class="header"><h1>Search Results for "{{ query }}"</h1></div>
        <div class="nav">
            <a href="/">Home</a>
            <a href="/products">All Products</a>
            <a href="/cart">Cart ({{ cart_count }})</a>
        </div>
        {% if results %}
        <div class="products">
            {% for product in results %}
            <div class="product-card">
                <h3>{{ product.name }}</h3>
                <p><strong>Brand:</strong> {{ product.brand_name or 'N/A' }}</p>
                <p><strong>Size:</strong> {{ product.size }}</p>
                <p class="price">${{ "%.2f"|format(product.price) }}</p>
                <p>Stock: {{ product.quantity }}</p>
                <form action="/add_to_cart" method="post">
                    <input type="hidden" name="product_id" value="{{ product.product_id }}">
                    <input type="hidden" name="product_name" value="{{ product.name }}">
                    <input type="hidden" name="price" value="{{ product.price }}">
                    <button type="submit" {% if product.quantity <= 0 %}disabled{% endif %}>Add to Cart</button>
                </form>
            </div>
            {% endfor %}
        </div>
        {% else %}
        <p>No products found. <a href="/">Return to home</a></p>
        {% endif %}
    </body>
    </html>
    """, query=query, results=results, cart_count=cart_count)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    product_id = int(request.form['product_id'])
    product_name = request.form['product_name']
    price = float(request.form['price'])
    
    cart = get_cart()
    # Check if product already in cart
    found = False
    for item in cart:
        if item['product_id'] == product_id:
            item['quantity'] += 1
            found = True
            break
    if not found:
        cart.append({
            'product_id': product_id,
            'product_name': product_name,
            'price': price,
            'quantity': 1
        })
    session['cart'] = cart
    return redirect('/cart')

@app.route('/remove_from_cart', methods=['POST'])
def remove_from_cart():
    product_id = int(request.form['product_id'])
    cart = get_cart()
    cart = [item for item in cart if item['product_id'] != product_id]
    session['cart'] = cart
    return redirect('/cart')

@app.route('/update_cart', methods=['POST'])
def update_cart():
    product_id = int(request.form['product_id'])
    quantity = int(request.form['quantity'])
    cart = get_cart()
    for item in cart:
        if item['product_id'] == product_id:
            if quantity <= 0:
                cart.remove(item)
            else:
                item['quantity'] = quantity
            break
    session['cart'] = cart
    return redirect('/cart')

@app.route('/cart')
def view_cart():
    cart = get_cart()
    total = sum(item['price'] * item['quantity'] for item in cart)
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Shopping Cart - Walmart</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .header { background: #004c91; color: white; padding: 20px; border-radius: 5px; }
            .nav { margin: 20px 0; }
            .nav a { margin-right: 15px; padding: 10px 15px; background: #0071ce; color: white; 
                     text-decoration: none; border-radius: 3px; }
            .cart-table { background: white; padding: 20px; border-radius: 5px; margin: 20px 0; }
            table { width: 100%; border-collapse: collapse; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background: #f8f8f8; }
            .total { font-size: 24px; font-weight: bold; color: #0071ce; margin: 20px 0; }
            .checkout-btn { background: #ffc220; border: none; padding: 15px 30px; 
                           font-size: 18px; cursor: pointer; border-radius: 5px; }
            .checkout-btn:hover { background: #ffb300; }
            .empty-cart { text-align: center; padding: 40px; }
        </style>
    </head>
    <body>
        <div class="header"><h1>Shopping Cart</h1></div>
        <div class="nav">
            <a href="/">Continue Shopping</a>
            <a href="/products">All Products</a>
        </div>
        {% if cart %}
        <div class="cart-table">
            <table>
                <tr>
                    <th>Product</th>
                    <th>Price</th>
                    <th>Quantity</th>
                    <th>Subtotal</th>
                    <th>Action</th>
                </tr>
                {% for item in cart %}
                <tr>
                    <td>{{ item.product_name }}</td>
                    <td>${{ "%.2f"|format(item.price) }}</td>
                    <td>
                        <form action="/update_cart" method="post" style="display: inline;">
                            <input type="hidden" name="product_id" value="{{ item.product_id }}">
                            <input type="number" name="quantity" value="{{ item.quantity }}" min="1" 
                                   style="width: 60px;" onchange="this.form.submit()">
                        </form>
                    </td>
                    <td>${{ "%.2f"|format(item.price * item.quantity) }}</td>
                    <td>
                        <form action="/remove_from_cart" method="post" style="display: inline;">
                            <input type="hidden" name="product_id" value="{{ item.product_id }}">
                            <button type="submit" style="background: #dc3545; color: white; border: none; 
                                    padding: 5px 10px; border-radius: 3px; cursor: pointer;">Remove</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>
            <div class="total">Total: ${{ "%.2f"|format(total) }}</div>
            <form action="/checkout" method="post">
                <button type="submit" class="checkout-btn">Proceed to Checkout</button>
            </form>
        </div>
        {% else %}
        <div class="empty-cart">
            <h2>Your cart is empty</h2>
            <a href="/" style="padding: 10px 20px; background: #0071ce; color: white; 
              text-decoration: none; border-radius: 3px;">Start Shopping</a>
        </div>
        {% endif %}
    </body>
    </html>
    """, cart=cart, total=total)

@app.route('/checkout', methods=['POST', 'GET'])
def checkout():
    cart = get_cart()
    if not cart:
        return redirect('/cart')
    
    if request.method == 'GET':
        total = sum(item['price'] * item['quantity'] for item in cart)
        return render_template_string("""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Checkout - Walmart</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
                .checkout-form { background: white; padding: 30px; border-radius: 5px; max-width: 500px; margin: 0 auto; }
                .form-group { margin: 15px 0; }
                label { display: block; margin-bottom: 5px; font-weight: bold; }
                input { width: 100%; padding: 10px; font-size: 16px; border: 1px solid #ddd; border-radius: 3px; }
                .total { font-size: 24px; font-weight: bold; color: #0071ce; margin: 20px 0; }
                button { background: #ffc220; border: none; padding: 15px 30px; 
                        font-size: 18px; cursor: pointer; border-radius: 5px; width: 100%; }
            </style>
        </head>
        <body>
            <div class="checkout-form">
                <h1>Checkout</h1>
                <p><strong>Total: ${{ "%.2f"|format(total) }}</strong></p>
                <p>For anonymous checkout, leave customer ID blank.</p>
                <form action="/checkout" method="post">
                    <div class="form-group">
                        <label>Customer ID (optional):</label>
                        <input type="number" name="customer_id" placeholder="Leave blank for anonymous">
                    </div>
                    <button type="submit">Complete Purchase</button>
                </form>
            </div>
        </body>
        </html>
        """, total=total)
    
    # POST - Process checkout
    customer_id = request.form.get('customer_id')
    if customer_id:
        try:
            customer_id = int(customer_id)
        except:
            customer_id = None
    else:
        customer_id = None
    
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("START TRANSACTION")
        
        # Check stock availability and calculate total
        total = 0
        purchase_items = []
        for item in cart:
            product_id = item['product_id']
            quantity = item['quantity']
            
            # Check current stock with lock
            cursor.execute("""
                SELECT quantity, price FROM Inventory 
                WHERE store_id = 1 AND product_id = %s 
                FOR UPDATE
            """, (product_id,))
            stock = cursor.fetchone()
            
            if not stock:
                raise Exception(f"Product {item['product_name']} not available in online store")
            if stock['quantity'] < quantity:
                raise Exception(f"Insufficient stock for {item['product_name']}. Available: {stock['quantity']}, Requested: {quantity}")
            
            price = stock['price']
            total += price * quantity
            purchase_items.append({
                'product_id': product_id,
                'quantity': quantity,
                'price': price
            })
        
        # Insert purchase
        cursor.execute("""
            INSERT INTO Purchases (customer_id, store_id, purchase_date, total) 
            VALUES (%s, 1, %s, %s)
        """, (customer_id, datetime.now(), total))
        purchase_id = cursor.lastrowid
        
        # Insert purchase items and update inventory
        for item in purchase_items:
            cursor.execute("""
                INSERT INTO PurchaseItems (purchase_id, product_id, quantity, price) 
                VALUES (%s, %s, %s, %s)
            """, (purchase_id, item['product_id'], item['quantity'], item['price']))
            
            cursor.execute("""
                UPDATE Inventory 
                SET quantity = quantity - %s 
                WHERE store_id = 1 AND product_id = %s
            """, (item['quantity'], item['product_id']))
        
        conn.commit()
        session['cart'] = []  # Clear cart
        
        return render_template_string("""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Order Complete - Walmart</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; text-align: center; }
                .success { background: white; padding: 40px; border-radius: 5px; max-width: 500px; margin: 50px auto; }
                .success h1 { color: #28a745; }
                a { display: inline-block; margin-top: 20px; padding: 10px 20px; background: #0071ce; 
                    color: white; text-decoration: none; border-radius: 3px; }
            </style>
        </head>
        <body>
            <div class="success">
                <h1>✓ Order Complete!</h1>
                <p>Thank you for your purchase!</p>
                <p><strong>Purchase ID:</strong> {{ purchase_id }}</p>
                <p><strong>Total:</strong> ${{ "%.2f"|format(total) }}</p>
                <a href="/">Continue Shopping</a>
            </div>
        </body>
        </html>
        """, purchase_id=purchase_id, total=total)
        
    except Exception as e:
        conn.rollback()
        return render_template_string("""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Checkout Error</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; text-align: center; }
                .error { background: white; padding: 40px; border-radius: 5px; max-width: 500px; margin: 50px auto; }
                .error h1 { color: #dc3545; }
                a { display: inline-block; margin-top: 20px; padding: 10px 20px; background: #0071ce; 
                    color: white; text-decoration: none; border-radius: 3px; }
            </style>
        </head>
        <body>
            <div class="error">
                <h1>Checkout Error</h1>
                <p>{{ error }}</p>
                <a href="/cart">Return to Cart</a>
            </div>
        </body>
        </html>
        """, error=str(e))
    finally:
        cursor.close()
        conn.close()

# Command-line interfaces for other users
def admin_interface():
    print("\n=== Admin SQL Interface ===")
    print("Enter SQL queries. Type 'exit' to return to menu.")
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    
    while True:
        query = input("\nSQL> ").strip()
        if query.lower() in ['exit', 'quit', 'q']:
            break
        if not query:
            continue
        
        try:
            cursor.execute(query)
            if query.strip().upper().startswith('SELECT'):
                results = cursor.fetchall()
                if results:
                    print(f"\n{len(results)} row(s) returned:")
                    print("-" * 80)
                    for row in results:
                        print(row)
                else:
                    print("No results.")
            else:
                conn.commit()
                print(f"Query executed successfully. Rows affected: {cursor.rowcount}")
        except Exception as e:
            print(f"Error: {e}")
            conn.rollback()
    
    cursor.close()
    conn.close()

def vendor_interface():
    print("\n=== Vendor Interface ===")
    vendor_id = int(input("Your Vendor ID: "))
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT r.reorder_id, r.store_id, s.name as store_name, r.product_id, 
                   p.name as product_name, r.quantity, r.order_date
            FROM Reorders r
            JOIN Stores s ON r.store_id = s.store_id
            JOIN Products p ON r.product_id = p.product_id
            WHERE r.vendor_id = %s AND r.status = 'Pending'
            ORDER BY r.order_date
        """, (vendor_id,))
        reorders = cursor.fetchall()
        
        if not reorders:
            print("No pending reorders for this vendor.")
            cursor.close()
            conn.close()
            return
        
        print(f"\nPending Reorders ({len(reorders)}):")
        print("-" * 80)
        for r in reorders:
            print(f"ID: {r['reorder_id']} | Store: {r['store_name']} | "
                  f"Product: {r['product_name']} | Qty: {r['quantity']} | "
                  f"Date: {r['order_date']}")
        
        reorder_id = int(input("\nEnter Reorder ID to fill: "))
        delivery_date = input("Delivery Date (YYYY-MM-DD): ")
        
        # Get store_id from the selected reorder
        cursor.execute("SELECT store_id FROM Reorders WHERE reorder_id = %s AND vendor_id = %s", 
                      (reorder_id, vendor_id))
        reorder_info = cursor.fetchone()
        if not reorder_info:
            print("Error: Reorder not found or doesn't belong to this vendor.")
            cursor.close()
            conn.close()
            return
        
        store_id = reorder_info['store_id']
        
        cursor.execute("INSERT INTO Shipments (vendor_id, store_id, delivery_date) VALUES (%s, %s, %s)", 
                      (vendor_id, store_id, delivery_date))
        shipment_id = cursor.lastrowid
        cursor.execute("INSERT INTO ShipmentReorders (shipment_id, reorder_id) VALUES (%s, %s)", 
                      (shipment_id, reorder_id))
        cursor.execute("UPDATE Reorders SET status = 'Filled' WHERE reorder_id = %s", (reorder_id,))
        conn.commit()
        print(f"\n✓ Shipment created (ID: {shipment_id}) and reorder marked as 'Filled'")
    except Exception as e:
        conn.rollback()
        print(f"\n✗ Error: {e}")
    finally:
        cursor.close()
        conn.close()

def shipment_arrival():
    print("\n=== Shipment Arrival ===")
    shipment_id = int(input("Shipment ID: "))
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("START TRANSACTION")
        
        cursor.execute("""
            SELECT sr.reorder_id, r.product_id, p.name as product_name, 
                   r.quantity, r.store_id, s.name as store_name
            FROM ShipmentReorders sr 
            JOIN Reorders r ON sr.reorder_id = r.reorder_id
            JOIN Products p ON r.product_id = p.product_id
            JOIN Stores s ON r.store_id = s.store_id
            WHERE sr.shipment_id = %s
        """, (shipment_id,))
        items = cursor.fetchall()
        
        if not items:
            print("No items found for this shipment.")
            conn.rollback()
            cursor.close()
            conn.close()
            return
        
        print(f"\nProcessing {len(items)} item(s) in shipment:")
        for item in items:
            print(f"  - {item['product_name']} | Qty: {item['quantity']} | Store: {item['store_name']}")
            cursor.execute("""
                UPDATE Inventory 
                SET quantity = quantity + %s 
                WHERE store_id = %s AND product_id = %s
            """, (item['quantity'], item['store_id'], item['product_id']))
        
        cursor.execute("""
            UPDATE Reorders 
            SET status = 'Delivered' 
            WHERE reorder_id IN (SELECT reorder_id FROM ShipmentReorders WHERE shipment_id = %s)
        """, (shipment_id,))
        
        conn.commit()
        print(f"\n✓ Shipment processed. Inventory updated and reorders marked as 'Delivered'")
    except Exception as e:
        conn.rollback()
        print(f"\n✗ Error: {e}")
    finally:
        cursor.close()
        conn.close()

def checkout_interface():
    print("\n=== Checkout Register ===")
    store_id = int(input("Store ID: "))
    customer_id = input("Customer ID (or blank for anonymous): ") or None
    if customer_id:
        customer_id = int(customer_id)
    
    items = []
    while True:
        product_upc = input("Scan UPC (or 'done'): ")
        if product_upc == 'done': break
        quantity = int(input("Quantity: "))
        items.append((product_upc, quantity))
    
    if not items:
        print("No items to purchase.")
        return
    
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("START TRANSACTION")
        total = 0
        purchase_items = []
        
        # First pass: validate all items and check stock
        for upc, qty in items:
            cursor.execute("""
                SELECT p.product_id, p.name, i.price, i.quantity 
                FROM Products p 
                JOIN Inventory i ON p.product_id = i.product_id 
                WHERE p.upc = %s AND i.store_id = %s
                FOR UPDATE
            """, (upc, store_id))
            res = cursor.fetchone()
            if not res:
                raise Exception(f"Product with UPC {upc} not found in store {store_id}")
            if res['quantity'] < qty:
                raise Exception(f"Insufficient stock for {res['name']}. Available: {res['quantity']}, Requested: {qty}")
            
            total += res['price'] * qty
            purchase_items.append({
                'product_id': res['product_id'],
                'quantity': qty,
                'price': res['price']
            })
        
        # Insert purchase
        cursor.execute("INSERT INTO Purchases (customer_id, store_id, purchase_date, total) VALUES (%s, %s, %s, %s)", 
                      (customer_id, store_id, datetime.now(), total))
        purchase_id = cursor.lastrowid
        
        # Insert items and update inventory
        for item in purchase_items:
            cursor.execute("INSERT INTO PurchaseItems (purchase_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)", 
                          (purchase_id, item['product_id'], item['quantity'], item['price']))
            cursor.execute("UPDATE Inventory SET quantity = quantity - %s WHERE store_id = %s AND product_id = %s", 
                          (item['quantity'], store_id, item['product_id']))
        
        conn.commit()
        print(f"\n✓ Purchase complete!")
        print(f"Purchase ID: {purchase_id}")
        print(f"Total: ${total:.2f}")
    except Exception as e:
        conn.rollback()
        print(f"\n✗ Error: {e}")
    finally:
        cursor.close()
        conn.close()

def reorder_app():
    print("\n=== Periodic Reorder Scan ===")
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        # Find items below minimum quantity
        cursor.execute("""
            SELECT i.store_id, s.name as store_name, i.product_id, p.name as product_name, 
                   i.quantity, i.min_quantity, 
                   (i.min_quantity * 2) as reorder_qty
            FROM Inventory i
            JOIN Stores s ON i.store_id = s.store_id
            JOIN Products p ON i.product_id = p.product_id
            WHERE i.quantity < i.min_quantity
            ORDER BY i.store_id, i.product_id
        """)
        low_stock = cursor.fetchall()
        
        if low_stock:
            print(f"\nFound {len(low_stock)} items below minimum quantity:")
            print("-" * 80)
            for item in low_stock:
                print(f"Store: {item['store_name']} | Product: {item['product_name']} | "
                      f"Current: {item['quantity']} | Min: {item['min_quantity']} | "
                      f"Suggested Reorder: {item['reorder_qty']}")
            print("\nNote: Auto-reorder trigger will create reorders when inventory is updated.")
        else:
            print("No items below minimum quantity.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

def olap_queries():
    print("\n=== Market OLAP Queries ===")
    print("1. Top 20 products per store")
    print("2. Top 20 products per state")
    print("3. Top 5 stores by sales this year")
    print("4. Stores where Coke outsells Pepsi")
    print("5. Top 3 product types bought with milk")
    print("6. Custom query")
    
    choice = input("\nSelect query (1-6): ")
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    
    try:
        if choice == '1':
            store_id = input("Enter Store ID (or press Enter for all stores): ")
            if store_id:
                cursor.execute("""
                    SELECT s.name AS store, p.name AS product, SUM(pi.quantity) AS total_sold
                    FROM PurchaseItems pi
                    JOIN Purchases pu ON pi.purchase_id = pu.purchase_id
                    JOIN Products p ON pi.product_id = p.product_id
                    JOIN Stores s ON pu.store_id = s.store_id
                    WHERE pu.store_id = %s
                    GROUP BY pu.store_id, pi.product_id
                    ORDER BY total_sold DESC
                    LIMIT 20
                """, (int(store_id),))
            else:
                cursor.execute("""
                    SELECT s.name AS store, p.name AS product, SUM(pi.quantity) AS total_sold
                    FROM PurchaseItems pi
                    JOIN Purchases pu ON pi.purchase_id = pu.purchase_id
                    JOIN Products p ON pi.product_id = p.product_id
                    JOIN Stores s ON pu.store_id = s.store_id
                    GROUP BY pu.store_id, pi.product_id
                    ORDER BY pu.store_id, total_sold DESC
                    LIMIT 100
                """)
            results = cursor.fetchall()
            print("\nResults:")
            for r in results:
                print(f"{r['store']} | {r['product']} | Sold: {r['total_sold']}")
        
        elif choice == '2':
            cursor.execute("""
                SELECT s.state, p.name AS product, SUM(pi.quantity) AS total_sold
                FROM PurchaseItems pi
                JOIN Purchases pu ON pi.purchase_id = pu.purchase_id
                JOIN Products p ON pi.product_id = p.product_id
                JOIN Stores s ON pu.store_id = s.store_id
                GROUP BY s.state, pi.product_id
                ORDER BY s.state, total_sold DESC
            """)
            results = cursor.fetchall()
            print("\nResults (Top 20 per state):")
            current_state = None
            count = 0
            for r in results:
                if r['state'] != current_state:
                    current_state = r['state']
                    count = 0
                    print(f"\n--- {current_state} ---")
                if count < 20:
                    print(f"{r['product']} | Sold: {r['total_sold']}")
                    count += 1
        
        elif choice == '3':
            cursor.execute("""
                SELECT s.name AS store, s.state, SUM(pu.total) AS total_sales
                FROM Purchases pu
                JOIN Stores s ON pu.store_id = s.store_id
                WHERE YEAR(pu.purchase_date) = YEAR(CURDATE())
                GROUP BY pu.store_id
                ORDER BY total_sales DESC
                LIMIT 5
            """)
            results = cursor.fetchall()
            print("\nTop 5 Stores by Sales This Year:")
            for r in results:
                print(f"{r['store']} ({r['state']}) | Sales: ${r['total_sales']:.2f}")
        
        elif choice == '4':
            cursor.execute("""
                SELECT s.store_id, s.name AS store, s.state,
                       COALESCE(SUM(CASE WHEN p.name LIKE '%Coca-Cola%' OR p.name LIKE '%Coke%' THEN pi.quantity ELSE 0 END), 0) AS coke_sales,
                       COALESCE(SUM(CASE WHEN p.name LIKE '%Pepsi%' THEN pi.quantity ELSE 0 END), 0) AS pepsi_sales
                FROM Stores s
                LEFT JOIN Purchases pu ON s.store_id = pu.store_id
                LEFT JOIN PurchaseItems pi ON pu.purchase_id = pi.purchase_id
                LEFT JOIN Products p ON pi.product_id = p.product_id
                GROUP BY s.store_id
                HAVING coke_sales > pepsi_sales
                ORDER BY (coke_sales - pepsi_sales) DESC
            """)
            results = cursor.fetchall()
            print(f"\nStores where Coke outsells Pepsi: {len(results)}")
            for r in results:
                print(f"{r['store']} ({r['state']}) | Coke: {r['coke_sales']} | Pepsi: {r['pepsi_sales']}")
        
        elif choice == '5':
            cursor.execute("""
                SELECT pt.name AS product_type, COUNT(DISTINCT pu.purchase_id) AS co_purchases
                FROM Purchases pu
                JOIN PurchaseItems pi_milk ON pu.purchase_id = pi_milk.purchase_id
                JOIN Products p_milk ON pi_milk.product_id = p_milk.product_id
                JOIN PurchaseItems pi_other ON pu.purchase_id = pi_other.purchase_id
                JOIN Products p_other ON pi_other.product_id = p_other.product_id
                JOIN ProductTypeAssignments pta ON p_other.product_id = pta.product_id
                JOIN ProductTypes pt ON pta.type_id = pt.type_id
                WHERE p_milk.name LIKE '%Milk%' 
                  AND p_other.product_id != p_milk.product_id
                GROUP BY pt.type_id
                ORDER BY co_purchases DESC
                LIMIT 3
            """)
            results = cursor.fetchall()
            print("\nTop 3 Product Types Bought with Milk:")
            for r in results:
                print(f"{r['product_type']} | Co-purchases: {r['co_purchases']}")
        
        elif choice == '6':
            query = input("Enter SQL query: ")
            cursor.execute(query)
            results = cursor.fetchall()
            if results:
                print("\nResults:")
                for r in results:
                    print(r)
            else:
                print("No results.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

# Main menu for command-line interfaces
def run_cli_menu():
    while True:
        print("\n" + "="*60)
        print("WALMART RETAILER - ADMIN INTERFACES")
        print("="*60)
        print("1. Admin (SQL Queries)")
        print("2. Vendor (Check Reorders)")
        print("3. Shipment Arrival")
        print("4. Checkout Register")
        print("5. Reorder App (Low Stock Scan)")
        print("6. OLAP Queries")
        print("7. Exit CLI (Web interface will continue)")
        print("="*60)
        choice = input("Choose: ")
        if choice == '1': admin_interface()
        elif choice == '2': vendor_interface()
        elif choice == '3': shipment_arrival()
        elif choice == '4': checkout_interface()
        elif choice == '5': reorder_app()
        elif choice == '6': olap_queries()
        elif choice == '7': break
        else:
            print("Invalid choice. Please try again.")

if __name__ == '__main__':
    import threading
    print("\n" + "="*60)
    print("Starting Walmart Retailer System...")
    print("="*60)
    print("Web Interface: http://127.0.0.1:5000")
    print("CLI Menu: Running in this terminal")
    print("="*60)
    
    # Run CLI menu in a separate thread
    cli_thread = threading.Thread(target=run_cli_menu, daemon=True)
    cli_thread.start()
    
    # Run Flask web server
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)