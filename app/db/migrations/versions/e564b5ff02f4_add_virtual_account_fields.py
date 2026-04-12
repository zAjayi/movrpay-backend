"""add_virtual_account_fields

Revision ID: e564b5ff02f4
Revises: d9274004e5e3
Create Date: 2026-04-12 18:35:13.404951

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e564b5ff02f4'
down_revision: Union[str, Sequence[str], None] = 'd9274004e5e3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('users', sa.Column('bvn', sa.String(length=11), nullable=True))
    op.add_column('users', sa.Column('paystack_customer_code', sa.String(), nullable=True))
    op.add_column('users', sa.Column('virtual_account_number', sa.String(length=50), nullable=True))
    op.add_column('users', sa.Column('virtual_account_bank', sa.String(length=100), nullable=True))
    op.add_column('users', sa.Column('virtual_account_name', sa.String(length=255), nullable=True))
    
    op.create_unique_constraint('uq_user_paystack_customer_code', 'users', ['paystack_customer_code'])
    op.create_unique_constraint('uq_user_virtual_account_number', 'users', ['virtual_account_number'])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('uq_user_virtual_account_number', 'users', type_='unique')
    op.drop_constraint('uq_user_paystack_customer_code', 'users', type_='unique')
    op.drop_column('users', 'virtual_account_name')
    op.drop_column('users', 'virtual_account_bank')
    op.drop_column('users', 'virtual_account_number')
    op.drop_column('users', 'paystack_customer_code')
    op.drop_column('users', 'bvn')
