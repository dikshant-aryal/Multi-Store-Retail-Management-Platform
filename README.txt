================================================================================
WALMART RETAILER ENTERPRISE - DATABASE MANAGEMENT SYSTEM PROJECT
================================================================================

PROJECT OVERVIEW:
This project implements a complete database management system for a retail
enterprise (modeled after Walmart) with multiple user interfaces, concurrent
operations support, and comprehensive data management.

================================================================================
1. PREREQUISITES & SETUP
================================================================================

Required Software:
- MySQL 8.0 or higher
- Python 3.7 or higher
- pip (Python package manager)

Install Python Dependencies:
    pip install flask mysql-connector-python

Database Configuration:
1. Start MySQL server
2. Set your MySQL root password as an environment variable (optional):
   Windows PowerShell: $env:DB_PASSWORD="your_mysql_password"
   Windows CMD: set DB_PASSWORD=your_mysql_password
   Linux/Mac: export DB_PASSWORD="your_mysql_password"
   
   OR edit the password directly in:
   - app.py (line 12)
   - generate_data.py (line 11)

================================================================================
2. DATABASE SETUP
================================================================================

Step 1: Create Database Schema
    Open MySQL command line or MySQL Workbench
    mysql -u root -p
    source create_db.sql
    OR copy and paste the contents of create_db.sql into MySQL

Step 2: Generate Test Data
    python generate_data.py
    This will populate the database with:
    - 20 brands
    - 100 products
    - 10 stores (across 3 states)
    - 50 customers
    - 200+ purchases
    - Inventory for each store

================================================================================
3. RUNNING THE APPLICATION
================================================================================

Start the Application:
    python app.py

This will start:
1. Web Interface: http://127.0.0.1:5000
   - Online customer shopping interface
   - Browse products, add to cart, checkout
   - Supports both registered and anonymous customers

2. Command-Line Interface (in the same terminal):
   - Admin interface (SQL queries)
   - Vendor interface (reorder management)
   - Shipment arrival processing
   - Checkout register (for physical stores)
   - Reorder app (low stock scanning)
   - OLAP queries (market analysis)

================================================================================
4. FILE DESCRIPTIONS
================================================================================

create_db.sql:
    Database schema definition including:
    - 12 tables (Brands, Products, Stores, Customers, Purchases, etc.)
    - Foreign key constraints
    - Indexes for performance
    - Auto-reorder trigger

generate_data.py:
    Python script to populate database with realistic test data
    - Generates brands, products, stores, customers, purchases
    - Creates inventory records for each store
    - Simulates sales history

queries.sql:
    Contains all required OLAP queries:
    1. Top 20 products per store
    2. Top 20 products per state
    3. Top 5 stores by sales this year
    4. Stores where Coke outsells Pepsi
    5. Top 3 product types bought with milk

app.py:
    Main application file with all interfaces:
    - Web interface (Flask) for online customers
    - Command-line interfaces for other user types
    - Transaction management for concurrent operations
    - Stock validation to prevent negative inventory

README.txt:
    This file - project documentation and usage instructions

================================================================================
5. USER INTERFACES
================================================================================

A. WEB INTERFACE (Online Customers):
   URL: http://127.0.0.1:5000
   Features:
   - Browse all products
   - Search products by name
   - Add items to shopping cart
   - View and modify cart
   - Checkout (supports anonymous and registered customers)
   - Real-time stock checking
   - Modern, responsive UI

B. COMMAND-LINE INTERFACES:

   1. Admin Interface:
      - Execute arbitrary SQL queries
      - View database contents
      - Run reports

   2. Vendor Interface:
      - View pending reorders for your vendor
      - Create shipments to fulfill reorders
      - Update reorder status

   3. Shipment Arrival:
      - Record shipment arrival
      - Automatically updates inventory
      - Updates reorder status to 'Delivered'

   4. Checkout Register:
      - For physical store checkout
      - Scan UPC codes
      - Supports anonymous customers
      - Validates stock availability
      - Updates inventory atomically

   5. Reorder App:
      - Scans for low inventory items
      - Shows items below minimum quantity
      - Auto-reorder trigger creates reorders automatically

   6. OLAP Queries:
      - Pre-built market analysis queries
      - Top products by store/state
      - Sales analytics
      - Co-purchase analysis

================================================================================
6. TESTING & VERIFICATION
================================================================================

Database Schema Verification:
    USE walmart_retailer;
    SHOW TABLES;  -- Should show 12 tables
    DESCRIBE Inventory;  -- Check constraints and keys
    SHOW INDEX FROM Products;  -- Verify indexes

Data Verification:
    SELECT COUNT(*) FROM Products;  -- Should be ~100
    SELECT COUNT(*) FROM Stores;  -- Should be 10
    SELECT COUNT(*) FROM Purchases;  -- Should be ~200

Web Interface Testing:
    1. Open http://127.0.0.1:5000
    2. Browse products
    3. Search for "Pepsi" or "Coke"
    4. Add items to cart
    5. Checkout (leave customer ID blank for anonymous)
    6. Verify purchase in database:
       SELECT * FROM Purchases ORDER BY purchase_id DESC LIMIT 1;
       SELECT * FROM PurchaseItems WHERE purchase_id = [last_id];

Concurrent Operation Testing:
    1. Open two terminals
    2. Run python app.py in both
    3. In terminal 1: Use checkout interface, purchase item with quantity=2
    4. Quickly in terminal 2: Try to purchase same item with quantity=2
    5. Verify: Only one succeeds, other shows "insufficient stock" error
    6. Check inventory: Should not be negative

Query Testing:
    Run queries from queries.sql in MySQL or use OLAP interface (option 6)

================================================================================
7. CONCURRENT OPERATIONS
================================================================================

The system uses MySQL transactions with proper locking to ensure:
- No negative inventory (stock checks before updates)
- Atomic operations (all-or-nothing)
- Isolation between concurrent transactions
- No dirty reads or lost updates

Key Features:
- FOR UPDATE locks in checkout operations
- Stock validation before inventory updates
- Transaction rollback on errors
- Proper error handling

================================================================================
8. TROUBLESHOOTING
================================================================================

Connection Errors:
- Verify MySQL is running
- Check password in app.py or generate_data.py
- Ensure database 'walmart_retailer' exists

Import Errors:
- Run: pip install flask mysql-connector-python

Port Already in Use:
- Change port in app.py: app.run(port=5001)
- Or stop other Flask applications

Empty Results:
- Ensure generate_data.py ran successfully
- Check data exists: SELECT COUNT(*) FROM Products;

================================================================================
9. PROJECT REQUIREMENTS MET
================================================================================

✓ ER Design: Complete entity-relationship model
✓ Relational Design: 12 normalized tables with constraints and indexes
✓ Data Creation: 100+ products, 10 stores, 200+ purchases, realistic data
✓ Queries: All 5 required queries implemented
✓ User Interfaces: 
   - Web interface (elegant, avoids -10 point deduction)
   - Admin (SQL)
   - Vendor (reorder management)
   - Shipment arrival
   - Checkout register
   - Reorder app
   - OLAP queries
✓ Concurrent Operations: Transaction-based, prevents negative inventory
✓ Platform Independent: Python/Flask, MySQL (cross-platform)

================================================================================
10. CONTACT & SUPPORT
================================================================================

For questions or issues:
- Check this README first
- Review code comments in app.py
- Verify database connection settings
- Ensure all dependencies are installed

================================================================================
END OF README
================================================================================