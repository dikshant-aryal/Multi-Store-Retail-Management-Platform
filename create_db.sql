-- Create database
CREATE DATABASE walmart_retailer;
USE walmart_retailer;

-- Brands
CREATE TABLE Brands (
    brand_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- ProductTypes (hierarchy via self-ref)
CREATE TABLE ProductTypes (
    type_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    parent_type_id INT,
    FOREIGN KEY (parent_type_id) REFERENCES ProductTypes(type_id)
);

-- Products
CREATE TABLE Products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    upc VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    size VARCHAR(50),
    brand_id INT,
    FOREIGN KEY (brand_id) REFERENCES Brands(brand_id)
);

-- ProductTypeAssignments (many-to-many)
CREATE TABLE ProductTypeAssignments (
    product_id INT,
    type_id INT,
    PRIMARY KEY (product_id, type_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id),
    FOREIGN KEY (type_id) REFERENCES ProductTypes(type_id)
);

-- Vendors
CREATE TABLE Vendors (
    vendor_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- VendorBrands (vendors sell brands)
CREATE TABLE VendorBrands (
    vendor_id INT,
    brand_id INT,
    PRIMARY KEY (vendor_id, brand_id),
    FOREIGN KEY (vendor_id) REFERENCES Vendors(vendor_id),
    FOREIGN KEY (brand_id) REFERENCES Brands(brand_id)
);

-- Stores
CREATE TABLE Stores (
    store_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    zip VARCHAR(20),
    hours VARCHAR(100)
);

-- Inventory (per store per product)
CREATE TABLE Inventory (
    store_id INT,
    product_id INT,
    quantity INT NOT NULL DEFAULT 0,
    price DECIMAL(10,2) NOT NULL,
    min_quantity INT DEFAULT 10,  -- For reorder trigger
    PRIMARY KEY (store_id, product_id),
    FOREIGN KEY (store_id) REFERENCES Stores(store_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
);

-- Customers
CREATE TABLE Customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20)
);

-- Purchases
CREATE TABLE Purchases (
    purchase_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NULL,
    store_id INT,
    purchase_date DATETIME NOT NULL,
    total DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES Customers(customer_id),
    FOREIGN KEY (store_id) REFERENCES Stores(store_id)
);

-- PurchaseItems
CREATE TABLE PurchaseItems (
    purchase_item_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_id INT,
    product_id INT,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (purchase_id) REFERENCES Purchases(purchase_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
);

-- Reorders
CREATE TABLE Reorders (
    reorder_id INT AUTO_INCREMENT PRIMARY KEY,
    store_id INT,
    vendor_id INT,
    product_id INT,
    quantity INT NOT NULL,
    order_date DATETIME NOT NULL,
    status VARCHAR(50) DEFAULT 'Pending',
    FOREIGN KEY (store_id) REFERENCES Stores(store_id),
    FOREIGN KEY (vendor_id) REFERENCES Vendors(vendor_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
);

-- Shipments
CREATE TABLE Shipments (
    shipment_id INT AUTO_INCREMENT PRIMARY KEY,
    vendor_id INT,
    store_id INT,
    delivery_date DATE NOT NULL,
    FOREIGN KEY (vendor_id) REFERENCES Vendors(vendor_id),
    FOREIGN KEY (store_id) REFERENCES Stores(store_id)
);

-- ShipmentReorders (many-to-many for partial fulfills)
CREATE TABLE ShipmentReorders (
    shipment_id INT,
    reorder_id INT,
    PRIMARY KEY (shipment_id, reorder_id),
    FOREIGN KEY (shipment_id) REFERENCES Shipments(shipment_id),
    FOREIGN KEY (reorder_id) REFERENCES Reorders(reorder_id)
);

-- Indices (optional for performance)
CREATE INDEX idx_product_upc ON Products(upc);
CREATE INDEX idx_purchase_date ON Purchases(purchase_date);
CREATE INDEX idx_inventory_quantity ON Inventory(quantity);

-- Trigger for auto-reorder (extension for extra credit)
DELIMITER //
CREATE TRIGGER auto_reorder AFTER UPDATE ON Inventory
FOR EACH ROW
BEGIN
    IF NEW.quantity < NEW.min_quantity THEN
        INSERT INTO Reorders (store_id, product_id, vendor_id, quantity, order_date)
        SELECT NEW.store_id, NEW.product_id, VB.vendor_id, NEW.min_quantity * 2, NOW()
        FROM VendorBrands VB
        JOIN Products P ON VB.brand_id = P.brand_id
        WHERE P.product_id = NEW.product_id
        LIMIT 1;  -- Assume first vendor
    END IF;
END //
DELIMITER ;