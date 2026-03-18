# E-commerce Data Generator

A Python-based synthetic data generator for e-commerce OLTP systems using Faker and Pandas.

## 📁 Project Structure

```
practice-pandas/
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py          # Configuration management
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py            # Data models
│   ├── generators/
│   │   ├── __init__.py
│   │   ├── base.py               # Base generator class
│   │   ├── brand_generator.py
│   │   ├── category_generator.py
│   │   ├── seller_generator.py
│   │   ├── product_generator.py
│   │   └── promotion_generator.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py         # Database connection
│   │   └── loader.py             # Data loading utilities
│   └── utils/
│       ├── __init__.py
│       └── helpers.py            # Helper functions
├── scripts/
│   ├── generate_data.py          # Generate all data
│   └── load_to_db.py             # Load data to database
├── sql/
│   └── schema.sql                # Database schema
├── data/
│   └── output/                   # Generated CSV/JSON files
├── tests/
│   └── __init__.py
├── .env.example
├── .gitignore
├── main.py
├── pyproject.toml
└── README.md
```

## 🚀 Features

- Generate synthetic e-commerce data (brands, categories, sellers, products, promotions)
- Support for PostgreSQL, MySQL, and SQL Server
- Export data to CSV and JSON formats
- Relational consistency with foreign key validations
- Configurable data volumes

## 📊 Data Tables

- **brand** (20 records)
- **category** (10 records with hierarchy)
- **seller** (25 records)
- **product** (2000 records)
- **promotion** (10 records)
- **promotion_product** (100 records)

## 🛠️ Setup

1. Install dependencies:
```bash
pip install -e .
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

3. Generate data:
```bash
python scripts/generate_data.py
```

4. Load to database:
```bash
python scripts/load_to_db.py
```

## 📦 Dependencies

- Python >= 3.11
- Faker >= 40.8.0
- Pandas >= 3.0.1

## 📝 License

MIT
