-- Enterprise Supply Chain Analytics System
-- SQL Schema & Analytical Queries
-- Author: Trivangi

CREATE TABLE products (
    product_id      VARCHAR(10)    PRIMARY KEY,
    product_name    VARCHAR(100)   NOT NULL,
    category        VARCHAR(50),
    unit_cost       DECIMAL(10,2),
    reorder_point   INT,
    max_stock       INT
);

CREATE TABLE suppliers (
    supplier_id         VARCHAR(10)    PRIMARY KEY,
    supplier_name       VARCHAR(100)   NOT NULL,
    region              VARCHAR(50),
    reliability_score   DECIMAL(4,2),
    avg_lead_days       INT,
    contract_value      DECIMAL(12,2)
);

CREATE TABLE sales (
    sale_id      SERIAL         PRIMARY KEY,
    date         DATE           NOT NULL,
    product_id   VARCHAR(10)    REFERENCES products(product_id),
    units_sold   INT,
    revenue      DECIMAL(12,2),
    region       VARCHAR(50)
);

CREATE TABLE inventory (
    record_id       SERIAL         PRIMARY KEY,
    date            DATE           NOT NULL,
    product_id      VARCHAR(10)    REFERENCES products(product_id),
    stock_level     INT,
    reorder_point   INT,
    stockout_flag   SMALLINT       DEFAULT 0,
    overstock_flag  SMALLINT       DEFAULT 0
);

CREATE TABLE supplier_orders (
    order_id             VARCHAR(10)    PRIMARY KEY,
    supplier_id          VARCHAR(10)    REFERENCES suppliers(supplier_id),
    product_id           VARCHAR(10)    REFERENCES products(product_id),
    order_date           DATE,
    delivery_date        DATE,
    promised_lead_days   INT,
    actual_lead_days     INT,
    delayed_flag         SMALLINT       DEFAULT 0,
    quantity_ordered     INT,
    total_cost           DECIMAL(12,2)
);

-- 1. Monthly revenue trend
SELECT DATE_TRUNC('month', date) AS month, SUM(revenue) AS total_revenue, SUM(units_sold) AS total_units
FROM sales GROUP BY 1 ORDER BY 1;

-- 2. Top 10 products by revenue
SELECT s.product_id, p.product_name, p.category, SUM(s.revenue) AS total_revenue, SUM(s.units_sold) AS total_units
FROM sales s JOIN products p ON s.product_id = p.product_id
GROUP BY 1,2,3 ORDER BY total_revenue DESC LIMIT 10;

-- 3. Stockout risk ranking
SELECT i.product_id, p.product_name, SUM(i.stockout_flag) AS stockout_days,
ROUND(AVG(i.stock_level),1) AS avg_stock_level
FROM inventory i JOIN products p ON i.product_id = p.product_id
GROUP BY 1,2 ORDER BY stockout_days DESC LIMIT 15;

-- 4. Supplier reliability
SELECT s.supplier_id, s.supplier_name, COUNT(o.order_id) AS total_orders,
SUM(o.delayed_flag) AS delayed_orders,
ROUND(SUM(o.delayed_flag)::NUMERIC/COUNT(*)*100,2) AS delay_rate_pct
FROM suppliers s LEFT JOIN supplier_orders o ON s.supplier_id = o.supplier_id
GROUP BY 1,2 ORDER BY delay_rate_pct DESC;

-- 5. Inventory risk by category
SELECT p.category, SUM(i.stockout_flag) AS stockout_days, SUM(i.overstock_flag) AS overstock_days
FROM inventory i JOIN products p ON i.product_id = p.product_id
GROUP BY 1 ORDER BY stockout_days DESC;
