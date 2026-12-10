-- SmartSales veritabanı tabloları

CREATE TABLE IF NOT EXISTS stores (
    store_id INTEGER PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS products (
    item_id INTEGER PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS sales (
    sale_id SERIAL PRIMARY KEY,
    sale_date DATE NOT NULL,
    store_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    sales INTEGER NOT NULL,

    CONSTRAINT fk_sales_store
        FOREIGN KEY (store_id)
        REFERENCES stores(store_id),

    CONSTRAINT fk_sales_product
        FOREIGN KEY (item_id)
        REFERENCES products(item_id)
);

CREATE TABLE IF NOT EXISTS predictions (
    prediction_id SERIAL PRIMARY KEY,
    prediction_date DATE NOT NULL,
    store_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    predicted_sales DECIMAL(10,2) NOT NULL,
    actual_sales INTEGER,

    CONSTRAINT fk_predictions_store
        FOREIGN KEY (store_id)
        REFERENCES stores(store_id),

    CONSTRAINT fk_predictions_product
        FOREIGN KEY (item_id)
        REFERENCES products(item_id)
);