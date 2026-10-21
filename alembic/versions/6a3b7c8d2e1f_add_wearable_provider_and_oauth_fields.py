"""add wearable provider and oauth fields

Revision ID: 6a3b7c8d2e1f
Revises: 5f2e8a9b1c4d
Create Date: 2026-06-17 00:30:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '6a3b7c8d2e1f'
down_revision = '5f2e8a9b1c4d'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add provider and OAuth fields to wearable_readings
    op.add_column('wearable_readings', sa.Column('provider', sa.String(length=50), nullable=True))
    op.add_column('wearable_readings', sa.Column('provider_user_id', sa.String(length=100), nullable=True))
    op.add_column('wearable_readings', sa.Column('access_token', sa.String(length=500), nullable=True))
    op.add_column('wearable_readings', sa.Column('refresh_token', sa.String(length=500), nullable=True))
    op.add_column('wearable_readings', sa.Column('token_expires_at', sa.DateTime(), nullable=True))

    # Add index for provider
    op.create_index('idx_wearable_provider', 'wearable_readings', ['provider'], unique=False)


def downgrade() -> None:
    op.drop_index('idx_wearable_provider', table_name='wearable_readings')
    op.drop_column('wearable_readings', 'token_expires_at')
    op.drop_column('wearable_readings', 'refresh_token')
    op.drop_column('wearable_readings', 'access_token')
    op.drop_column('wearable_readings', 'provider_user_id')
    op.drop_column('wearable_readings', 'provider')
