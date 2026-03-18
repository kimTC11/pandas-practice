
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS promotion_products CASCADE;
DROP TABLE IF EXISTS promotions CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS brands CASCADE;
DROP TABLE IF EXISTS sellers CASCADE;

-- TABLE 1: brands
-- Purpose: Store brand information

CREATE TABLE brands (
    brand_id SERIAL PRIMARY KEY,
    brand_name VARCHAR(100) NOT NULL,
    country VARCHAR(50) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uk_brand_name UNIQUE (brand_name)
);

COMMENT ON TABLE brands IS 'Product brands with country of origin';
COMMENT ON COLUMN brands.brand_id IS 'Unique identifier for brand';
COMMENT ON COLUMN brands.brand_name IS 'Brand name (e.g., Samsung, Adidas)';
COMMENT ON COLUMN brands.country IS 'Country of origin';

-- ===========
-- TABLE 2: categories  
-- Purpose: Hierarchical product categories
-- =====================
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL,
    parent_category_id INTEGER,
    level SMALLINT NOT NULL CHECK (level IN (1, 2)),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_parent_category FOREIGN KEY (parent_category_id) 
        REFERENCES categories(category_id) ON DELETE SET NULL,
    CONSTRAINT uk_category_name UNIQUE (category_name)
);

COMMENT ON TABLE categories IS 'Product categories with parent-child hierarchy';
COMMENT ON COLUMN categories.level IS 'Category depth: 1=main category, 2=subcategory';
COMMENT ON COLUMN categories.parent_category_id IS 'NULL for main categories, references parent for subcategories';

-- ============
-- TABLE 3: sellers
-- Purpose: Marketplace sellers information
-- ===========
CREATE TABLE sellers (
    seller_id SERIAL PRIMARY KEY,
    seller_name VARCHAR(150) NOT NULL,
    join_date DATE NOT NULL,
    seller_type VARCHAR(50) NOT NULL CHECK (seller_type IN ('Official', 'Marketplace')),
    rating DECIMAL(2,1) CHECK (rating BETWEEN 0 AND 5),
    country VARCHAR(50) NOT NULL DEFAULT 'Vietnam',
    CONSTRAINT uk_seller_name UNIQUE (seller_name)
);

COMMENT ON TABLE sellers IS 'E-commerce marketplace sellers';
COMMENT ON COLUMN sellers.seller_type IS 'Official = brand store, Marketplace = individual seller';
COMMENT ON COLUMN sellers.rating IS 'Average seller rating (0-5 scale)';

-- =======================
-- TABLE 4: products
-- Purpose: Product catalog with pricing and inventory
-- ==========================
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    category_id INTEGER NOT NULL,
    brand_id INTEGER NOT NULL,
    seller_id INTEGER NOT NULL,
    price DECIMAL(12,2) NOT NULL CHECK (price >= 0),
    discount_price DECIMAL(12,2) NOT NULL CHECK (discount_price >= 0),
    stock_qty INTEGER NOT NULL DEFAULT 0 CHECK (stock_qty >= 0),
    rating FLOAT CHECK (rating BETWEEN 0 AND 5),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT fk_product_category FOREIGN KEY (category_id) 
        REFERENCES categories(category_id) ON DELETE RESTRICT,
    CONSTRAINT fk_product_brand FOREIGN KEY (brand_id) 
        REFERENCES brands(brand_id) ON DELETE RESTRICT,
    CONSTRAINT fk_product_seller FOREIGN KEY (seller_id) 
        REFERENCES sellers(seller_id) ON DELETE RESTRICT,
    CONSTRAINT chk_discount_price CHECK (discount_price <= price)
);

COMMENT ON TABLE products IS 'Product catalog with pricing, inventory, and ratings';
COMMENT ON COLUMN products.price IS 'Original price before discount';
COMMENT ON COLUMN products.discount_price IS 'Current selling price (after discount)';
COMMENT ON COLUMN products.stock_qty IS 'Available inventory quantity';
COMMENT ON COLUMN products.is_active IS 'TRUE if product is available for sale';

-- ============================================
-- TABLE 5: promotions
-- Purpose: Marketing campaigns and discount promotions
-- ============================
CREATE TABLE promotions (
    promotion_id SERIAL PRIMARY KEY,
    promotion_name VARCHAR(100) NOT NULL,
    promotion_type VARCHAR(50) NOT NULL CHECK (
        promotion_type IN ('product', 'category', 'seller', 'flash_sale', 'seasonal', 'clearance')
    ),
    discount_type VARCHAR(20) NOT NULL CHECK (discount_type IN ('percentage', 'fixed_amount')),
    discount_value NUMERIC(10,2) NOT NULL CHECK (discount_value >= 0),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    CONSTRAINT chk_promotion_dates CHECK (end_date >= start_date)
);

COMMENT ON TABLE promotions IS 'Promotional campaigns with discount rules';
COMMENT ON COLUMN promotions.promotion_type IS 'Scope of promotion: product/category/seller/flash_sale/etc';
COMMENT ON COLUMN promotions.discount_type IS 'percentage = % off, fixed_amount = VND off';
COMMENT ON COLUMN promotions.discount_value IS 'Discount amount (percentage or fixed VND)';

-- ================
-- TABLE 6: promotion_products
-- Purpose: Many-to-many link between promotions and products
-- ================
CREATE TABLE promotion_products (
    promo_product_id SERIAL PRIMARY KEY,
    promotion_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_promo_promotion FOREIGN KEY (promotion_id) 
        REFERENCES promotions(promotion_id) ON DELETE CASCADE,
    CONSTRAINT fk_promo_product FOREIGN KEY (product_id) 
        REFERENCES products(product_id) ON DELETE CASCADE,
    CONSTRAINT uk_promotion_product UNIQUE (promotion_id, product_id)
);

COMMENT ON TABLE promotion_products IS 'Junction table linking promotions to products';
COMMENT ON COLUMN promotion_products.promo_product_id IS 'Unique identifier for promotion-product link';

-- ========
-- TABLE 7: orders
-- Purpose: Customer order headers
-- ============
CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    order_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    seller_id INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (
        status IN ('PLACED', 'PAID', 'SHIPPED', 'DELIVERED', 'CANCELLED', 'RETURNED')
    ),
    total_amount DECIMAL(12,2) NOT NULL CHECK (total_amount >= 0),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_order_seller FOREIGN KEY (seller_id) 
        REFERENCES sellers(seller_id) ON DELETE RESTRICT
);

COMMENT ON TABLE orders IS 'Order header records';
COMMENT ON COLUMN orders.status IS 'Order status: PLACED/PAID/SHIPPED/DELIVERED/CANCELLED/RETURNED';
COMMENT ON COLUMN orders.total_amount IS 'Total order value in VND';

-- ===========
-- TABLE 8: order_items
-- Purpose: Line items for each order
-- ========
CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(12,2) NOT NULL CHECK (unit_price >= 0),
    subtotal DECIMAL(12,2) NOT NULL CHECK (subtotal >= 0),
    CONSTRAINT fk_item_order FOREIGN KEY (order_id) 
        REFERENCES orders(order_id) ON DELETE CASCADE,
    CONSTRAINT fk_item_product FOREIGN KEY (product_id) 
        REFERENCES products(product_id) ON DELETE RESTRICT,
    CONSTRAINT chk_subtotal CHECK (subtotal = quantity * unit_price)
);

COMMENT ON TABLE order_items IS 'Individual items within each order';
COMMENT ON COLUMN order_items.unit_price IS 'Price per unit at time of order';
COMMENT ON COLUMN order_items.subtotal IS 'Line total: quantity × unit_price';

-- ================
-- INDEXES FOR PERFORMANCE
-- ============

-- Product lookups
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_brand ON products(brand_id);
CREATE INDEX idx_products_seller ON products(seller_id);
CREATE INDEX idx_products_active ON products(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_products_created ON products(created_at);

-- Order lookups
CREATE INDEX idx_orders_seller ON orders(seller_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_status ON orders(status);

-- Order items
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);

-- Promotions
CREATE INDEX idx_promotions_dates ON promotions(start_date, end_date);
CREATE INDEX idx_promotion_products_promotion ON promotion_products(promotion_id);
CREATE INDEX idx_promotion_products_product ON promotion_products(product_id);

-- Category hierarchy
CREATE INDEX idx_categories_parent ON categories(parent_category_id);

