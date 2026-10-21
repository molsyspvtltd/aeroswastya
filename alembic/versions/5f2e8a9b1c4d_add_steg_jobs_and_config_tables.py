"""add steg_jobs and config tables

Revision ID: 5f2e8a9b1c4d
Revises: 471c0df58c32
Create Date: 2026-06-17 00:15:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '5f2e8a9b1c4d'
down_revision = '471c0df58c32'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create steg_jobs table
    op.create_table('steg_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('job_id', sa.String(length=50), nullable=False),
        sa.Column('job_type', sa.String(length=20), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', name='stegjobstatus'), nullable=False),
        sa.Column('traveler_id', sa.Integer(), nullable=True),
        sa.Column('health_record_id', sa.Integer(), nullable=True),
        sa.Column('payload', sa.Text(), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('output_image_url', sa.String(length=500), nullable=True),
        sa.Column('extracted_data', sa.Text(), nullable=True),
        sa.Column('integrity_verified', sa.Boolean(), nullable=True),
        sa.Column('priority', sa.Integer(), nullable=True),
        sa.Column('attempts', sa.Integer(), nullable=True),
        sa.Column('max_attempts', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_steg_job_created', 'steg_jobs', ['created_at'], unique=False)
    op.create_index('idx_steg_job_priority', 'steg_jobs', ['priority'], unique=False)
    op.create_index('idx_steg_job_status', 'steg_jobs', ['status'], unique=False)
    op.create_index(op.f('ix_steg_jobs_id'), 'steg_jobs', ['id'], unique=False)
    op.create_index(op.f('ix_steg_jobs_job_id'), 'steg_jobs', ['job_id'], unique=True)

    # Create steg_config table
    op.create_table('steg_config',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('config_key', sa.String(length=100), nullable=False),
        sa.Column('config_value', sa.Text(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('updated_by', sa.Integer(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['updated_by'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_steg_config_config_key'), 'steg_config', ['config_key'], unique=True)
    op.create_index(op.f('ix_steg_config_id'), 'steg_config', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_steg_config_id'), table_name='steg_config')
    op.drop_index(op.f('ix_steg_config_config_key'), table_name='steg_config')
    op.drop_table('steg_config')
    op.drop_index(op.f('ix_steg_jobs_job_id'), table_name='steg_jobs')
    op.drop_index(op.f('ix_steg_jobs_id'), table_name='steg_jobs')
    op.drop_index('idx_steg_job_status', table_name='steg_jobs')
    op.drop_index('idx_steg_job_priority', table_name='steg_jobs')
    op.drop_index('idx_steg_job_created', table_name='steg_jobs')
    op.drop_table('steg_jobs')
    op.execute('DROP TYPE stegjobstatus')
