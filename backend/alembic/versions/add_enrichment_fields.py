"""Add enrichment fields to certificates

Revision ID: add_enrichment_fields
Revises:
Create Date: 2025-10-16

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_enrichment_fields'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add enrichment columns to certificates table
    op.add_column('certificates', sa.Column('ip_address', sa.String(length=45), nullable=True))
    op.add_column('certificates', sa.Column('reverse_dns', sa.JSON(), nullable=True))
    op.add_column('certificates', sa.Column('domain_info', sa.JSON(), nullable=True))
    op.add_column('certificates', sa.Column('enrichment_status', sa.String(length=50), nullable=True, server_default='pending'))
    op.add_column('certificates', sa.Column('enriched_at', sa.DateTime(timezone=True), nullable=True))

    # Create index on ip_address for faster lookups
    op.create_index('idx_certificates_ip_address', 'certificates', ['ip_address'])


def downgrade() -> None:
    # Remove index
    op.drop_index('idx_certificates_ip_address', table_name='certificates')

    # Remove columns
    op.drop_column('certificates', 'enriched_at')
    op.drop_column('certificates', 'enrichment_status')
    op.drop_column('certificates', 'domain_info')
    op.drop_column('certificates', 'reverse_dns')
    op.drop_column('certificates', 'ip_address')
