"""initial_tables

Revision ID: af2a4edad55f
Revises: 
Create Date: 2026-08-05 23:01:50.641266
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'af2a4edad55f'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. providers table
    op.create_table(
        'providers',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('base_url', sa.Text(), nullable=True),
        sa.Column('active', sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_providers_name'), 'providers', ['name'], unique=True)

    # 2. models table
    op.create_table(
        'models',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('provider_id', sa.UUID(), nullable=False),
        sa.Column('model_name', sa.String(length=100), nullable=False),
        sa.Column('context_window', sa.Integer(), nullable=True),
        sa.Column('input_price', sa.Numeric(precision=12, scale=6), nullable=True),
        sa.Column('output_price', sa.Numeric(precision=12, scale=6), nullable=True),
        sa.Column('active', sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(['provider_id'], ['providers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_models_model_name'), 'models', ['model_name'], unique=False)
    op.create_index(op.f('ix_models_provider_id'), 'models', ['provider_id'], unique=False)

    # 3. requests table
    op.create_table(
        'requests',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('provider_id', sa.UUID(), nullable=False),
        sa.Column('model_id', sa.UUID(), nullable=False),
        sa.Column('endpoint', sa.String(length=255), nullable=False),
        sa.Column('prompt', sa.Text(), nullable=False),
        sa.Column('response', sa.Text(), nullable=True),
        sa.Column('prompt_tokens', sa.Integer(), nullable=False),
        sa.Column('completion_tokens', sa.Integer(), nullable=False),
        sa.Column('total_tokens', sa.Integer(), nullable=False),
        sa.Column('latency_ms', sa.Float(), nullable=False),
        sa.Column('estimated_cost', sa.Numeric(precision=12, scale=6), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['model_id'], ['models.id']),
        sa.ForeignKeyConstraint(['provider_id'], ['providers.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_requests_endpoint'), 'requests', ['endpoint'], unique=False)
    op.create_index(op.f('ix_requests_latency_ms'), 'requests', ['latency_ms'], unique=False)
    op.create_index(op.f('ix_requests_model_id'), 'requests', ['model_id'], unique=False)
    op.create_index(op.f('ix_requests_provider_id'), 'requests', ['provider_id'], unique=False)
    op.create_index(op.f('ix_requests_status'), 'requests', ['status'], unique=False)
    op.create_index(op.f('ix_requests_timestamp'), 'requests', ['timestamp'], unique=False)

    # 4. quality_scores table
    op.create_table(
        'quality_scores',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('request_id', sa.UUID(), nullable=False),
        sa.Column('hallucination', sa.Float(), nullable=True),
        sa.Column('groundedness', sa.Float(), nullable=True),
        sa.Column('helpfulness', sa.Float(), nullable=True),
        sa.Column('faithfulness', sa.Float(), nullable=True),
        sa.Column('toxicity', sa.Float(), nullable=True),
        sa.Column('evaluated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['request_id'], ['requests.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_quality_scores_request_id'), 'quality_scores', ['request_id'], unique=True)

    # 5. prompt_embeddings table
    op.create_table(
        'prompt_embeddings',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('request_id', sa.UUID(), nullable=False),
        sa.Column('embedding_model', sa.String(length=100), nullable=False),
        sa.Column('vector', sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(['request_id'], ['requests.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_prompt_embeddings_request_id'), 'prompt_embeddings', ['request_id'], unique=True)

    # 6. recommendations table
    op.create_table(
        'recommendations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('resolved', sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_recommendations_category'), 'recommendations', ['category'], unique=False)
    op.create_index(op.f('ix_recommendations_resolved'), 'recommendations', ['resolved'], unique=False)

    # 7. anomaly_events table
    op.create_table(
        'anomaly_events',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('event_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('anomaly_type', sa.String(length=50), nullable=False),
        sa.Column('severity', sa.String(length=20), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('request_id', sa.UUID(), nullable=True),
        sa.Column('resolved', sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(['request_id'], ['requests.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_anomaly_events_anomaly_type'), 'anomaly_events', ['anomaly_type'], unique=False)
    op.create_index(op.f('ix_anomaly_events_event_time'), 'anomaly_events', ['event_time'], unique=False)
    op.create_index(op.f('ix_anomaly_events_request_id'), 'anomaly_events', ['request_id'], unique=False)
    op.create_index(op.f('ix_anomaly_events_resolved'), 'anomaly_events', ['resolved'], unique=False)
    op.create_index(op.f('ix_anomaly_events_severity'), 'anomaly_events', ['severity'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_anomaly_events_severity'), table_name='anomaly_events')
    op.drop_index(op.f('ix_anomaly_events_resolved'), table_name='anomaly_events')
    op.drop_index(op.f('ix_anomaly_events_request_id'), table_name='anomaly_events')
    op.drop_index(op.f('ix_anomaly_events_event_time'), table_name='anomaly_events')
    op.drop_index(op.f('ix_anomaly_events_anomaly_type'), table_name='anomaly_events')
    op.drop_table('anomaly_events')

    op.drop_index(op.f('ix_recommendations_resolved'), table_name='recommendations')
    op.drop_index(op.f('ix_recommendations_category'), table_name='recommendations')
    op.drop_table('recommendations')

    op.drop_index(op.f('ix_prompt_embeddings_request_id'), table_name='prompt_embeddings')
    op.drop_table('prompt_embeddings')

    op.drop_index(op.f('ix_quality_scores_request_id'), table_name='quality_scores')
    op.drop_table('quality_scores')

    op.drop_index(op.f('ix_requests_timestamp'), table_name='requests')
    op.drop_index(op.f('ix_requests_status'), table_name='requests')
    op.drop_index(op.f('ix_requests_provider_id'), table_name='requests')
    op.drop_index(op.f('ix_requests_model_id'), table_name='requests')
    op.drop_index(op.f('ix_requests_latency_ms'), table_name='requests')
    op.drop_index(op.f('ix_requests_endpoint'), table_name='requests')
    op.drop_table('requests')

    op.drop_index(op.f('ix_models_provider_id'), table_name='models')
    op.drop_index(op.f('ix_models_model_name'), table_name='models')
    op.drop_table('models')

    op.drop_index(op.f('ix_providers_name'), table_name='providers')
    op.drop_table('providers')

