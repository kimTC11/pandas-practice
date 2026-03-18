"""
Load Generated E-commerce Data to PostgreSQL Database
Generates fake data and inserts it into the database in the correct order
"""

import sys
from pathlib import Path

# Add parent directory to path to import modules
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import psycopg2
from psycopg2.extras import execute_batch
from generate_ecommerce_data import generate_all_data
from src.database.config import load_config


def insert_data_to_db(data_dict):
    """
    Insert generated data into PostgreSQL database
    Respects foreign key constraints by inserting in correct order
    """
    
    print("\n" + "="*60)
    print("📥 INSERTING DATA TO DATABASE")
    print("="*60)
    
    try:
        # Load database config and connect
        config = load_config()
        conn = psycopg2.connect(**config)
        cur = conn.cursor()

        # Clear existing data so the script can be re-run safely.
        cur.execute("""
            TRUNCATE TABLE
                order_items,
                orders,
                promotion_products,
                promotions,
                products,
                categories,
                brands,
                sellers
            RESTART IDENTITY CASCADE
        """)
        
        # 1. Insert brands (no dependencies)
        print("\n1️⃣  Inserting brands...")
        brands_sql = """
            INSERT INTO brands (brand_id, brand_name, country, created_at)
            VALUES (%(brand_id)s, %(brand_name)s, %(country)s, %(created_at)s)
        """
        execute_batch(cur, brands_sql, data_dict['brands'])
        print(f"   ✅ Inserted {len(data_dict['brands'])} brands")
        
        # 2. Insert categories (self-referencing, but parent inserted before children)
        print("\n2️⃣  Inserting categories...")
        categories_sql = """
            INSERT INTO categories (category_id, category_name, parent_category_id, level, created_at)
            VALUES (%(category_id)s, %(category_name)s, %(parent_category_id)s, %(level)s, %(created_at)s)
        """
        execute_batch(cur, categories_sql, data_dict['categories'])
        print(f"   ✅ Inserted {len(data_dict['categories'])} categories")
        
        # 3. Insert sellers (no dependencies)
        print("\n3️⃣  Inserting sellers...")
        sellers_sql = """
            INSERT INTO sellers (seller_id, seller_name, join_date, seller_type, rating, country)
            VALUES (%(seller_id)s, %(seller_name)s, %(join_date)s, %(seller_type)s, %(rating)s, %(country)s)
        """
        execute_batch(cur, sellers_sql, data_dict['sellers'])
        print(f"   ✅ Inserted {len(data_dict['sellers'])} sellers")
        
        # 4. Insert products (depends on brands, categories, sellers)
        print("\n4️⃣  Inserting products...")
        products_sql = """
            INSERT INTO products (product_id, product_name, category_id, brand_id, seller_id, 
                                price, discount_price, stock_qty, rating, created_at, is_active)
            VALUES (%(product_id)s, %(product_name)s, %(category_id)s, %(brand_id)s, %(seller_id)s,
                    %(price)s, %(discount_price)s, %(stock_qty)s, %(rating)s, %(created_at)s, %(is_active)s)
        """
        execute_batch(cur, products_sql, data_dict['products'])
        print(f"   ✅ Inserted {len(data_dict['products'])} products")
        
        # 5. Insert promotions (no dependencies)
        print("\n5️⃣  Inserting promotions...")
        promotions_sql = """
            INSERT INTO promotions (promotion_id, promotion_name, promotion_type, 
                                  discount_type, discount_value, start_date, end_date)
            VALUES (%(promotion_id)s, %(promotion_name)s, %(promotion_type)s,
                    %(discount_type)s, %(discount_value)s, %(start_date)s, %(end_date)s)
        """
        execute_batch(cur, promotions_sql, data_dict['promotions'])
        print(f"   ✅ Inserted {len(data_dict['promotions'])} promotions")
        
        # 6. Insert promotion_products (depends on promotions, products)
        print("\n6️⃣  Inserting promotion-product links...")
        promo_products_sql = """
            INSERT INTO promotion_products (promo_product_id, promotion_id, product_id, created_at)
            VALUES (%(promo_product_id)s, %(promotion_id)s, %(product_id)s, %(created_at)s)
        """
        execute_batch(cur, promo_products_sql, data_dict['promotion_products'])
        print(f"   ✅ Inserted {len(data_dict['promotion_products'])} promotion-product links")
        
        # 7. Insert orders (depends on sellers)
        print("\n7️⃣  Inserting orders...")
        orders_sql = """
            INSERT INTO orders (order_id, order_date, seller_id, status, total_amount, created_at)
            VALUES (%(order_id)s, %(order_date)s, %(seller_id)s, %(status)s, %(total_amount)s, %(created_at)s)
        """
        execute_batch(cur, orders_sql, data_dict['orders'])
        print(f"   ✅ Inserted {len(data_dict['orders'])} orders")
        
        # 8. Insert order_items (depends on orders, products)
        print("\n8️⃣  Inserting order items...")
        order_items_sql = """
            INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price, subtotal)
            VALUES (%(order_item_id)s, %(order_id)s, %(product_id)s, %(quantity)s, %(unit_price)s, %(subtotal)s)
        """
        execute_batch(cur, order_items_sql, data_dict['order_items'])
        print(f"   ✅ Inserted {len(data_dict['order_items'])} order items")
        
        # Commit all changes
        conn.commit()
        
        print("\n" + "="*60)
        print("✅ ALL DATA SUCCESSFULLY INSERTED TO DATABASE!")
        print("="*60)
        
        # Show summary
        print("\n📊 DATABASE SUMMARY:")
        cur.execute("SELECT COUNT(*) FROM brands")
        print(f"   Brands: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM categories")
        print(f"   Categories: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM sellers")
        print(f"   Sellers: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM products")
        print(f"   Products: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM promotions")
        print(f"   Promotions: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM promotion_products")
        print(f"   Promotion-Product Links: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM orders")
        print(f"   Orders: {cur.fetchone()[0]}")
        
        cur.execute("SELECT COUNT(*) FROM order_items")
        print(f"   Order Items: {cur.fetchone()[0]}")
        
        print("="*60)
        
    except psycopg2.Error as e:
        print(f"\n❌ Database error: {e}")
        if conn:
            conn.rollback()
        raise
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def main():
    """Main function to generate data and load to database"""
    
    print("\n" + "="*60)
    print("🚀 E-COMMERCE DATA GENERATION & LOADING PIPELINE")
    print("="*60)
    
    # Step 1: Generate all fake data
    print("\n📦 STEP 1: Generating fake e-commerce data...")
    ecommerce_data = generate_all_data(
        num_sellers=25,
        num_brands=20,
        num_products=2000,
        num_promotions=10,
        num_orders=1000
    )
    
    # Step 2: Insert data to database
    print("\n📦 STEP 2: Loading data to PostgreSQL database...")
    insert_data_to_db(ecommerce_data)
    
    print("\n" + "="*60)
    print("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\n💡 Next steps:")
    print("   - Connect to your database to verify the data")
    print("   - Run queries to analyze the e-commerce data")
    print("   - Use pandas to load and analyze CSV files from data/output/")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
