-- Table matching data/cleaned_superstore.csv (output of notebook/analysis.ipynb)
DROP TABLE IF EXISTS sales;

CREATE TABLE sales (
    row_id        INT PRIMARY KEY,
    order_id      VARCHAR(20)   NOT NULL,   -- e.g. CA-2017-152156 (one order = several rows)
    order_date    DATE          NOT NULL,
    ship_date     DATE          NOT NULL,
    ship_mode     VARCHAR(20),
    customer_id   VARCHAR(10)   NOT NULL,
    customer_name VARCHAR(50),
    segment       VARCHAR(20),
    country       VARCHAR(50),
    city          VARCHAR(50),
    state         VARCHAR(50),
    postal_code   VARCHAR(5),               -- kept as text: US ZIP codes can start with 0
    region        VARCHAR(20),
    product_id    VARCHAR(20)   NOT NULL,
    category      VARCHAR(30),
    sub_category  VARCHAR(30),
    product_name  VARCHAR(255),
    sales         NUMERIC(12, 2) NOT NULL,
    year          INT,
    month         INT,
    month_name    VARCHAR(10),
    profit        NUMERIC(12, 2)            -- SIMULATED: not in the source data, see README
);

CREATE INDEX idx_sales_order_date ON sales (order_date);
CREATE INDEX idx_sales_customer   ON sales (customer_id);
