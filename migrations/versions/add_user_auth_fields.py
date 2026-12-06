"""add_user_auth_fields

Revision ID: 2f4a8c9d3e1b
Revises: b68706b7f82c
Create Date: 2026-08-03 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '2f4a8c9d3e1b'
down_revision = 'b68706b7f82c'
branch_labels = None
depends_on = None


def upgrade():
    # Add authentication fields to users table
    with op.batch_alter_table('users', schema=None) as batch_op:
        # Add password_hash if it doesn't exist
        batch_op.add_column(sa.Column('password_hash', sa.String(length=255), nullable=True))
        
        # Add authentication flags
        batch_op.add_column(sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'))
        batch_op.add_column(sa.Column('is_admin', sa.Boolean(), nullable=False, server_default='0'))
        batch_op.add_column(sa.Column('must_change_password', sa.Boolean(), nullable=False, server_default='0'))
        
        # Add timestamps
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('last_login', sa.DateTime(), nullable=True))
        
        # Create index on email
        batch_op.create_index(batch_op.f('ix_users_email'), ['email'], unique=False)


def downgrade():
    # Remove authentication fields from users table
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_users_email'))
        batch_op.drop_column('last_login')
        batch_op.drop_column('created_at')
        batch_op.drop_column('must_change_password')
        batch_op.drop_column('is_admin')
        batch_op.drop_column('is_active')
        batch_op.drop_column('password_hash')
