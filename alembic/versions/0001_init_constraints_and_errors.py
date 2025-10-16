"""init constraints and errors

Revision ID: 0001
Revises: 
Create Date: 2025-10-16 00:00:00

"""
from alembic import op
import sqlalchemy as sa

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Unique indexes for upsert keys
    with op.batch_alter_table('suppliers', schema=None) as batch_op:
        batch_op.create_unique_constraint('ux_suppliers_supplier_id', ['supplier_id'])
    with op.batch_alter_table('production', schema=None) as batch_op:
        batch_op.create_unique_constraint('ux_production_batch_id', ['batch_id'])
    with op.batch_alter_table('inventory', schema=None) as batch_op:
        batch_op.create_unique_constraint('ux_inventory_item_warehouse', ['item_id', 'warehouse'])

    # Error capture table
    op.create_table(
        'load_errors',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('source_name', sa.Text, nullable=False),
        sa.Column('error_message', sa.Text, nullable=False),
        sa.Column('row_data', sa.Text, nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now(), nullable=False),
    )


def downgrade():
    op.drop_table('load_errors')
    with op.batch_alter_table('inventory', schema=None) as batch_op:
        batch_op.drop_constraint('ux_inventory_item_warehouse', type_='unique')
    with op.batch_alter_table('production', schema=None) as batch_op:
        batch_op.drop_constraint('ux_production_batch_id', type_='unique')
    with op.batch_alter_table('suppliers', schema=None) as batch_op:
        batch_op.drop_constraint('ux_suppliers_supplier_id', type_='unique')


