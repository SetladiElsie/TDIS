#!/usr/bin/env python3
"""Test Supabase pooler connection with proper username handling"""
import psycopg2
from urllib.parse import quote_plus

# Connection parameters
host = "aws-1-eu-west-1.pooler.supabase.com"
port = 5432
database = "postgres"
user = "postgres.vdwlaedhkvtdrurscoyk"
password = "Kgotlelelo96"

print(f"Testing connection to Supabase...")
print(f"Host: {host}")
print(f"Port: {port}")
print(f"User: {user}")
print(f"Database: {database}")
print()

try:
    # Try connection with parameters (not URL)
    conn = psycopg2.connect(
        host=host,
        port=port,
        database=database,
        user=user,
        password=password,
        connect_timeout=10
    )
    
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()[0]
    
    print("✅ Connection successful!")
    print(f"PostgreSQL version: {version[:60]}...")
    print()
    
    # Build the working connection string
    encoded_user = quote_plus(user)
    encoded_password = quote_plus(password)
    connection_string = f"postgresql://{encoded_user}:{encoded_password}@{host}:{port}/{database}"
    
    print("✅ Working connection string for Render:")
    print(connection_string)
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
