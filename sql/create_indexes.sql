-- SmartSales performans indexleri

CREATE INDEX IF NOT EXISTS idx_sales_date
ON sales(sale_date);

CREATE INDEX IF NOT EXISTS idx_sales_store_item_date
ON sales(store_id, item_id, sale_date);

CREATE INDEX IF NOT EXISTS idx_predictions_date
ON predictions(prediction_date);

CREATE INDEX IF NOT EXISTS idx_predictions_store_item
ON predictions(store_id, item_id);