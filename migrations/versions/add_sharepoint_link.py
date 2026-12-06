"""add_sharepoint_link

Revision ID: 3f5b9d2e4c8a
Revises: 2f4a8c9d3e1b
Create Date: 2026-12-06 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3f5b9d2e4c8a'
down_revision = '2f4a8c9d3e1b'
branch_labels = None
depends_on = None


def upgrade():
    # Add sharepoint_link field to extractions table
    with op.batch_alter_table('extractions', schema=None) as batch_op:
        batch_op.add_column(sa.Column('sharepoint_link', sa.String(length=500), nullable=True))


def downgrade():
    # Remove sharepoint_link field from extractions table
    with op.batch_alter_table('extractions', schema=None) as batch_op:
        batch_op.drop_column('sharepoint_link')
