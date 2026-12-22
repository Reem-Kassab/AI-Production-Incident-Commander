CREATE TABLE IF NOT EXISTS customers (
  customer_id VARCHAR(32) PRIMARY KEY, name VARCHAR(120) NOT NULL, segment VARCHAR(32) NOT NULL
);
CREATE TABLE IF NOT EXISTS products (
  sku VARCHAR(32) PRIMARY KEY, name VARCHAR(160) NOT NULL,
  unit_price NUMERIC(12,2) NOT NULL CHECK (unit_price > 0),
  stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0)
);
CREATE TABLE IF NOT EXISTS orders (
  order_id VARCHAR(40) PRIMARY KEY,
  customer_id VARCHAR(32) NOT NULL REFERENCES customers(customer_id),
  sku VARCHAR(32) NOT NULL REFERENCES products(sku),
  quantity INTEGER NOT NULL CHECK (quantity > 0),
  amount NUMERIC(12,2) NOT NULL CHECK (amount > 0),
  status VARCHAR(32) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS payments (
  payment_id VARCHAR(40) PRIMARY KEY,
  order_id VARCHAR(40) NOT NULL REFERENCES orders(order_id),
  amount NUMERIC(12,2) NOT NULL,
  status VARCHAR(32) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_payments_created_at ON payments(created_at);
