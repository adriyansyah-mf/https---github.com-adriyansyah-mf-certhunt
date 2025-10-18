#!/usr/bin/env python
"""Initialize database - create tables if they don't exist"""

import logging
import sys
from sqlalchemy import inspect, text
from app.database import engine, Base
from app.models import User, Certificate, SearchHistory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def add_enrichment_columns():
    """Add enrichment columns to certificates table if they don't exist"""
    try:
        inspector = inspect(engine)

        # Check if certificates table exists
        if 'certificates' not in inspector.get_table_names():
            logger.info("Certificates table doesn't exist. Will be created with all columns.")
            return

        # Get existing columns
        existing_columns = [col['name'] for col in inspector.get_columns('certificates')]
        logger.info(f"Checking for enrichment columns...")

        # Define new enrichment columns
        enrichment_columns = {
            'ip_address': 'VARCHAR(45)',
            'reverse_dns': 'JSON',
            'domain_info': 'JSON',
            'enrichment_status': "VARCHAR(50) DEFAULT 'pending'",
            'enriched_at': 'TIMESTAMP WITH TIME ZONE'
        }

        with engine.connect() as conn:
            columns_added = []
            for column_name, column_type in enrichment_columns.items():
                if column_name not in existing_columns:
                    try:
                        sql = f'ALTER TABLE certificates ADD COLUMN {column_name} {column_type}'
                        logger.info(f"Adding column: {column_name}")
                        conn.execute(text(sql))
                        conn.commit()
                        columns_added.append(column_name)
                        logger.info(f"✓ Added column: {column_name}")
                    except Exception as e:
                        logger.error(f"✗ Failed to add column {column_name}: {e}")
                        conn.rollback()
                else:
                    logger.debug(f"Column {column_name} already exists")

            # Add index on ip_address if it doesn't exist
            if 'ip_address' in columns_added or 'ip_address' in existing_columns:
                try:
                    existing_indexes = [idx['name'] for idx in inspector.get_indexes('certificates')]
                    if 'idx_certificates_ip_address' not in existing_indexes:
                        sql = 'CREATE INDEX idx_certificates_ip_address ON certificates (ip_address)'
                        logger.info(f"Creating index on ip_address")
                        conn.execute(text(sql))
                        conn.commit()
                        logger.info("✓ Created index on ip_address")
                except Exception as e:
                    logger.warning(f"Failed to create index: {e}")
                    conn.rollback()

        if columns_added:
            logger.info(f"✓ Successfully added {len(columns_added)} enrichment columns")
        else:
            logger.info("✓ All enrichment columns already exist")

    except Exception as e:
        logger.error(f"Error adding enrichment columns: {e}")
        raise


def init_db():
    """Create all tables"""
    logger.info("Creating database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✓ Database tables created successfully!")

        # Add enrichment columns if needed
        add_enrichment_columns()

    except Exception as e:
        logger.error(f"Error creating tables: {e}")
        raise


if __name__ == "__main__":
    try:
        init_db()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        sys.exit(1)
