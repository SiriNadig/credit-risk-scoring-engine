#!/usr/bin/env python3
"""
Database Setup Script for Credit Risk Scoring Engine
===================================================

This script sets up the PostgreSQL database and creates necessary tables
for the batch credit risk scoring pipeline.

Author: Credit Risk Scoring Engine
Date: 2024
"""

import os
import sys
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

def get_db_url():
    """Get database URL from environment variables"""
    host = os.getenv('DB_HOST', 'localhost')
    port = os.getenv('DB_PORT', '5432')
    database = os.getenv('DB_NAME', 'credit_risk_db')
    username = os.getenv('DB_USER', 'postgres')
    password = os.getenv('DB_PASSWORD', '')
    
    return f"postgresql://{username}:{password}@{host}:{port}/{database}"

def create_database():
    """Create the database if it doesn't exist"""
    host = os.getenv('DB_HOST', 'localhost')
    port = os.getenv('DB_PORT', '5432')
    database = os.getenv('DB_NAME', 'credit_risk_db')
    username = os.getenv('DB_USER', 'postgres')
    password = os.getenv('DB_PASSWORD', '')
    
    # Connect to default postgres database
    default_url = f"postgresql://{username}:{password}@{host}:{port}/postgres"
    
    try:
        engine = create_engine(default_url)
        with engine.connect() as conn:
            # Check if database exists
            result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{database}'"))
            if not result.fetchone():
                # Create database
                conn.execute(text(f"CREATE DATABASE {database}"))
                logger.info(f"✅ Database '{database}' created successfully")
            else:
                logger.info(f"✅ Database '{database}' already exists")
    except SQLAlchemyError as e:
        logger.error(f"❌ Error creating database: {str(e)}")
        raise

def create_tables():
    """Create the loan_predictions table"""
    from batch_score_to_postgres import Base, LoanPrediction
    
    db_url = get_db_url()
    
    try:
        engine = create_engine(db_url)
        
        # Create tables
        Base.metadata.create_all(engine)
        logger.info("✅ Tables created successfully")
        
        # Verify table structure
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT column_name, data_type, is_nullable 
                FROM information_schema.columns 
                WHERE table_name = 'loan_predictions'
                ORDER BY ordinal_position
            """))
            
            columns = result.fetchall()
            logger.info("📋 Table structure:")
            for col in columns:
                logger.info(f"   - {col[0]}: {col[1]} ({'NULL' if col[2] == 'YES' else 'NOT NULL'})")
                
    except SQLAlchemyError as e:
        logger.error(f"❌ Error creating tables: {str(e)}")
        raise

def create_indexes():
    """Create indexes for better query performance"""
    db_url = get_db_url()
    
    try:
        engine = create_engine(db_url)
        
        with engine.connect() as conn:
            # Create indexes
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_loan_predictions_timestamp ON loan_predictions(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_loan_predictions_decision ON loan_predictions(decision)",
                "CREATE INDEX IF NOT EXISTS idx_loan_predictions_purpose ON loan_predictions(purpose)",
                "CREATE INDEX IF NOT EXISTS idx_loan_predictions_risk ON loan_predictions(predicted_risk)",
                "CREATE INDEX IF NOT EXISTS idx_loan_predictions_fico ON loan_predictions(fico_range_high)"
            ]
            
            for index_sql in indexes:
                conn.execute(text(index_sql))
            
            logger.info("✅ Indexes created successfully")
            
    except SQLAlchemyError as e:
        logger.error(f"❌ Error creating indexes: {str(e)}")
        raise

def test_connection():
    """Test database connection"""
    db_url = get_db_url()
    
    try:
        engine = create_engine(db_url)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            logger.info(f"✅ Database connection successful")
            logger.info(f"📊 PostgreSQL version: {version}")
            
    except SQLAlchemyError as e:
        logger.error(f"❌ Database connection failed: {str(e)}")
        raise

def main():
    """Main setup function"""
    logger.info("🚀 Starting database setup...")
    
    try:
        # Test connection to default database
        logger.info("Testing database connection...")
        test_connection()
        
        # Create database if needed
        logger.info("Creating database...")
        create_database()
        
        # Create tables
        logger.info("Creating tables...")
        create_tables()
        
        # Create indexes
        logger.info("Creating indexes...")
        create_indexes()
        
        # Final connection test
        logger.info("Final connection test...")
        test_connection()
        
        print("\n" + "="*60)
        print("✅ DATABASE SETUP COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("📊 Database: " + os.getenv('DB_NAME', 'credit_risk_db'))
        print("🏠 Host: " + os.getenv('DB_HOST', 'localhost'))
        print("🚪 Port: " + os.getenv('DB_PORT', '5432'))
        print("👤 User: " + os.getenv('DB_USER', 'postgres'))
        print("="*60)
        print("💡 You can now run batch scoring and connect Power BI!")
        print("="*60)
        
    except Exception as e:
        logger.error(f"❌ Database setup failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
