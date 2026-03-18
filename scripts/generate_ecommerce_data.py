"""
E-commerce Data Generator
Generates synthetic data for an e-commerce OLTP system with proper relationships
"""

from faker import Faker
from faker.providers import DynamicProvider
import random
from datetime import timedelta
import pandas as pd
from pathlib import Path

# Initialize Faker
fake = Faker()

# Add custom provider for famous companies
list_of_company = [
    'Google', 'Apple', 'Microsoft', 'Amazon', 'Facebook', 
    'Tesla', 'Netflix', 'Airbnb', 'Uber', 'Spotify', 'Salesforce', 
    'Adobe', 'Intel', 'IBM', 'Oracle', 'Cisco', 'NVIDIA', 'PayPal', 'Square', 'Twitter'
]
company_famous_provider = DynamicProvider(
    provider_name="company_famous",
    elements=list_of_company
)
fake.add_provider(company_famous_provider)


def generate_categories():
    """Generate category data with parent-child hierarchy"""
    CATEGORIES = {
        "Electronics": ["Mobile Phones", "Laptops", "Tablets", "Headphones", "Cameras"],
        "Fashion": ["Men's Clothing", "Women's Clothing", "Shoes", "Accessories", "Bags"],
        "Home & Living": ["Furniture", "Kitchen", "Decor", "Bedding", "Storage"],
        "Sports": ["Fitness", "Outdoor", "Sports Wear", "Equipment", "Supplements"],
        "Beauty": ["Skincare", "Makeup", "Hair Care", "Fragrances", "Tools"],
        "Books": ["Fiction", "Non-Fiction", "Educational", "Comics", "Magazines"],
        "Toys": ["Action Figures", "Educational Toys", "Board Games", "Dolls", "Remote Control"]
    }
    
    categories_data = []
    category_id = 1
    
    # Create main categories (level 1)
    main_category_ids = {}
    for main_cat in CATEGORIES.keys():
        categories_data.append({
            'category_id': category_id,
            'category_name': main_cat,
            'parent_category_id': None,
            'level': 1,
            'created_at': str(fake.date_this_decade())
        })
        main_category_ids[main_cat] = category_id
        category_id += 1
    
    # Create subcategories (level 2)
    for main_cat, subcats in CATEGORIES.items():
        parent_id = main_category_ids[main_cat]
        for subcat in subcats:
            categories_data.append({
                'category_id': category_id,
                'category_name': subcat,
                'parent_category_id': parent_id,
                'level': 2,
                'created_at': str(fake.date_this_decade())
            })
            category_id += 1
    
    return categories_data


def generate_sellers(count=25):
    """Generate seller data"""
    seller_types = ["Official", "Marketplace"]
    seller_data = []
    used_seller_names = set()
    
    for i in range(count):
        # Ensure seller_name is unique to satisfy DB constraint uk_seller_name
        seller_name = fake.company()
        while seller_name in used_seller_names:
            seller_name = fake.company()
        used_seller_names.add(seller_name)

        seller = {
            'seller_id': i + 1,
            'seller_name': seller_name,
            'join_date': str(fake.date_between(start_date='-5y', end_date='today')),
            'seller_type': random.choice(seller_types),
            'rating': round(random.uniform(3.0, 5.0), 1),
            'country': 'Vietnam'  # Fixed value as per requirements
        }
        seller_data.append(seller)
    
    return seller_data


def generate_brands(count=20):
    """Generate brand data"""
    brand_data = []
    used_brand_names = set()
    
    for i in range(count):
        # Ensure brand_name is unique to satisfy DB constraint uk_brand_name
        if i < len(list_of_company):
            remaining = list(set(list_of_company) - used_brand_names)
            brand_name = random.choice(remaining)
        else:
            # Fallback if requested count exceeds predefined famous-company list
            brand_name = fake.company()
            while brand_name in used_brand_names:
                brand_name = fake.company()
        used_brand_names.add(brand_name)

        brand = {
            'brand_id': i + 1,
            'brand_name': brand_name,
            'country': fake.country(),
            'created_at': str(fake.date_this_decade())
        }
        brand_data.append(brand)
    
    return brand_data


def generate_products(count, categories_data, brands_data, sellers_data):
    """Generate product data with foreign keys to categories, brands, and sellers"""
    product_data = []
    
    for i in range(count):
        # Calculate price first, then discount price based on it
        price = round(random.uniform(100000, 50000000), 2)
        discount_price = round(price * random.uniform(0.7, 1.0), 2)
        
        product = {
            'product_id': i + 1,
            'product_name': fake.catch_phrase(),
            'category_id': random.randint(1, len(categories_data)),  # FK to category
            'brand_id': random.randint(1, len(brands_data)),  # FK to brand
            'seller_id': random.randint(1, len(sellers_data)),  # FK to seller
            'price': price,
            'discount_price': discount_price,
            'stock_qty': random.randint(0, 500),
            'rating': round(random.uniform(3, 5), 1),
            'created_at': str(fake.date_between(start_date='-3y', end_date='today')),
            'is_active': random.choice([True, False])
        }
        product_data.append(product)
    
    return product_data


def generate_promotions(count=10):
    """Generate promotion data"""
    promotion_types = ['product', 'category', 'seller', 'flash_sale', 'seasonal', 'clearance']
    discount_types = ['percentage', 'fixed_amount']
    promotion_names = [
        "9.9 Mega Sale", "Shock Sale", "Flash Deal", "Weekend Special", 
        "Summer Sale", "Black Friday", "Cyber Monday", "Year End Sale",
        "New Year Promotion", "Mid-Year Sale", "Super Sale", "Hot Deals"
    ]
    
    promotion_data = []
    
    for i in range(count):
        start_date = fake.date_between(start_date='-1y', end_date='today')
        days_to_add = random.randint(30, 50)
        end_date = start_date + timedelta(days=days_to_add)
        
        discount_type = random.choice(discount_types)
        if discount_type == 'percentage':
            discount_value = round(random.uniform(5, 50), 2)
        else:
            discount_value = round(random.uniform(10000, 500000), 2)
        
        promotion = {
            'promotion_id': i + 1,
            'promotion_name': random.choice(promotion_names),
            'promotion_type': random.choice(promotion_types),
            'discount_type': discount_type,
            'discount_value': discount_value,
            'start_date': str(start_date),
            'end_date': str(end_date)
        }
        promotion_data.append(promotion)
    
    return promotion_data


def generate_promotion_products(promotions_data, products_data):
    """Generate promotion-product links (many-to-many relationship)"""
    promotion_product_data = []
    promo_product_id = 1
    
    for promo in promotions_data:
        # Each promotion applies to 3-10 random products
        num_products = random.randint(3, min(10, len(products_data)))
        selected_products = random.sample(range(1, len(products_data) + 1), num_products)
        
        for prod_id in selected_products:
            promotion_product = {
                'promo_product_id': promo_product_id,
                'promotion_id': promo['promotion_id'],  # FK to promotion
                'product_id': prod_id,  # FK to product
                'created_at': str(fake.date_time_this_year())
            }
            promotion_product_data.append(promotion_product)
            promo_product_id += 1
    
    return promotion_product_data


def generate_orders(count, sellers_data):
    """Generate order data with foreign keys to sellers"""
    order_statuses = ['PLACED', 'PAID', 'SHIPPED', 'DELIVERED', 'CANCELLED', 'RETURNED']
    order_data = []
    
    for i in range(count):
        order_date = fake.date_time_between(start_date='-1y', end_date='now')
        
        order = {
            'order_id': i + 1,
            'order_date': str(order_date),
            'seller_id': random.randint(1, len(sellers_data)),  # FK to seller
            'status': random.choice(order_statuses),
            'total_amount': 0,  # Will be calculated from order_items
            'created_at': str(order_date)
        }
        order_data.append(order)
    
    return order_data


def generate_order_items(orders_data, products_data):
    """Generate order items with foreign keys to orders and products"""
    order_item_data = []
    order_item_id = 1
    
    for order in orders_data:
        # Each order has 2-5 items
        num_items = random.randint(2, 5)
        selected_products = random.sample(
            range(1, len(products_data) + 1), 
            min(num_items, len(products_data))
        )
        
        order_total = 0
        for prod_id in selected_products:
            # Get the product to use its discount_price as unit_price
            product = products_data[prod_id - 1]  # product_id starts from 1
            unit_price = product['discount_price']
            quantity = random.randint(1, 3)
            subtotal = round(unit_price * quantity, 2)
            order_total += subtotal
            
            order_item = {
                'order_item_id': order_item_id,
                'order_id': order['order_id'],  # FK to order
                'product_id': prod_id,  # FK to product
                'quantity': quantity,
                'unit_price': unit_price,
                'subtotal': subtotal
            }
            order_item_data.append(order_item)
            order_item_id += 1
        
        # Update the order's total_amount
        order['total_amount'] = round(order_total, 2)
    
    return order_item_data


def generate_all_data(
    num_sellers=25,
    num_brands=20,
    num_products=2000,
    num_promotions=10,
    num_orders=1000
):
    """
    Generate all e-commerce data with proper relationships
    
    Returns a dictionary containing all generated datasets
    """
    print("🔄 Generating e-commerce data...")
    
    # Generate data in order of dependencies
    print("  → Generating categories...")
    categories = generate_categories()
    
    print("  → Generating sellers...")
    sellers = generate_sellers(num_sellers)
    
    print("  → Generating brands...")
    brands = generate_brands(num_brands)
    
    print("  → Generating products (with FK to categories, brands, sellers)...")
    products = generate_products(num_products, categories, brands, sellers)
    
    print("  → Generating promotions...")
    promotions = generate_promotions(num_promotions)
    
    print("  → Generating promotion-product links (with FK to promotions, products)...")
    promotion_products = generate_promotion_products(promotions, products)
    
    print("  → Generating orders (with FK to sellers)...")
    orders = generate_orders(num_orders, sellers)
    
    print("  → Generating order items (with FK to orders, products)...")
    order_items = generate_order_items(orders, products)
    
    # Return all data
    data = {
        'categories': categories,
        'sellers': sellers,
        'brands': brands,
        'products': products,
        'promotions': promotions,
        'promotion_products': promotion_products,
        'orders': orders,
        'order_items': order_items
    }
    
    print("\n✅ Data generation complete!")
    print("="*60)
    print("📊 SUMMARY OF GENERATED DATA")
    print("="*60)
    print(f"  Categories: {len(categories)} records")
    print(f"  Sellers: {len(sellers)} records")
    print(f"  Brands: {len(brands)} records")
    print(f"  Products: {len(products)} records")
    print(f"  Promotions: {len(promotions)} records")
    print(f"  Promotion-Product Links: {len(promotion_products)} records")
    print(f"  Orders: {len(orders)} records")
    print(f"  Order Items: {len(order_items)} records")
    print("="*60)
    
    return data


if __name__ == "__main__":
    # Generate all data
    ecommerce_data = generate_all_data(
        num_sellers=25,
        num_brands=20,
        num_products=2000,
        num_promotions=10,
        num_orders=1000
    )
    
    # Example: Access specific data
    print("\n📦 Sample product with relationships:")
    sample_product = ecommerce_data['products'][0]
    print(f"  Product ID: {sample_product['product_id']}")
    print(f"  Product Name: {sample_product['product_name']}")
    print(f"  Category ID: {sample_product['category_id']} (FK)")
    print(f"  Brand ID: {sample_product['brand_id']} (FK)")
    print(f"  Seller ID: {sample_product['seller_id']} (FK)")
    print(f"  Price: {sample_product['price']}")
    
    print("\n📦 Sample order with relationships:")
    sample_order = ecommerce_data['orders'][0]
    print(f"  Order ID: {sample_order['order_id']}")
    print(f"  Seller ID: {sample_order['seller_id']} (FK)")
    print(f"  Total Amount: {sample_order['total_amount']}")
    print(f"  Status: {sample_order['status']}")
    
    # Convert to pandas DataFrames and save to CSV
    print("\n💾 Converting to pandas DataFrames and saving to CSV...")
    print("="*60)
    
    # Create output directory if it doesn't exist
    output_dir = Path(__file__).parent.parent / 'data' / 'output'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Convert each dataset to DataFrame and save
    for table_name, data_list in ecommerce_data.items():
        df = pd.DataFrame(data_list)
        csv_path = output_dir / f"{table_name}.csv"
        df.to_csv(csv_path, index=False)
        print(f"  ✅ Saved {table_name}.csv ({len(df)} rows, {len(df.columns)} columns)")
    
    print("="*60)
    print(f"\nAll CSV files saved to: {output_dir}")
    print("\n📁 Files created:")
    for table_name in ecommerce_data.keys():
        print(f"  - {table_name}.csv")
