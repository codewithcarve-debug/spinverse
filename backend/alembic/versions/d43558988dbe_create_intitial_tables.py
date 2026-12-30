
"""create initial tables and seed categories

Revision ID: d43558988dbe
Revises:
Create Date: 2026-12-27 15:43:11.445309
"""

from typing import Sequence, Union
from uuid import uuid4

from alembic import op
import sqlalchemy as sa


revision: str = 'd43558988dbe'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


categories = [
    'Gen AI',
    'SaaS',
    'Data Science & Analytics',
    'Web App',
    'Mini Project',
    'Blockchain & Web3',
    'DevOps & Cloud',
    'Game Dev',
    'Prompt Engineering',
    'AI Tool',
    'AI Agent Dev',
    'Speech AI & Voice Agents',
    'Machine Learning',
    'RAG (Retrieval-Augmented Generation)',
    'Chatboat',
    'Cybersecurity',
    'Data Engineering',
    'Deep Learning',
    'Computer Vision',
    'EdTech',
    'Mobile App',
    'Automation',
    'Natural Language Processing (NLP)',
    'AI Infrastructure & LLMOps',
    'MLOps',
    'Business Intelligence (BI)',
    'MCP (Model Context Protocol) Server',
    'AI Security & Guardrails',
    'AI Search Engines',
    'AI Coding Assistants',
    'DevTools & Developer Productivity',
    'Big Data & Analytics Engineering',
    'Low-Code / No-Code Development',
    'Fine-Tuning & Model Optimization',
    'Recommendation Systems',
    'Reinforcement Learning',
    'Computer Use & Browser Agents',
    'Digital Twins',
    'Multimodal AI',
    'UI/UX & Product Design',
]


def upgrade() -> None:

    # Categories table
    op.create_table(
        'categories',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )

    # Users table
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=True),
        sa.Column('first_name', sa.String(length=100), nullable=True),
        sa.Column('last_name', sa.String(length=100), nullable=True),
        sa.Column(
            'category',
            sa.Enum('USER', 'AI', name='category'),
            nullable=False
        ),
        sa.Column(
            'role',
            sa.Enum('USER', 'ADMIN', 'SUPER_ADMIN', name='user_role'),
            nullable=False
        ),
        sa.Column('is_subscriber', sa.Boolean(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False
        ),
        sa.Column(
            'updated_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_users_email'),
        'users',
        ['email'],
        unique=True
    )

    op.create_index(
        op.f('ix_users_username'),
        'users',
        ['username'],
        unique=True
    )

    # Ideas table
    op.create_table(
        'ideas',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=150), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('completed', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )

    # Conversations table
    op.create_table(
        'conversations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('idea_id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['idea_id'], ['ideas.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )

    # Project helper conversations table
    op.create_table(
        'project_helper_conversations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('idea_id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['idea_id'], ['ideas.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )

    # Seed categories
    op.bulk_insert(
        sa.table(
            'categories',
            sa.column('id', sa.UUID()),
            sa.column('category', sa.String(length=100)),
        ),
        [
            {
                'id': uuid4(),
                'category': category
            }
            for category in categories
        ]
    )


def downgrade() -> None:

    op.drop_table('project_helper_conversations')
    op.drop_table('conversations')
    op.drop_table('ideas')

    op.drop_index(
        op.f('ix_users_username'),
        table_name='users'
    )

    op.drop_index(
        op.f('ix_users_email'),
        table_name='users'
    )

    op.drop_table('users')
    op.drop_table('categories')
