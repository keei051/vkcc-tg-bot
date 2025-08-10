from alembic import op
import sqlalchemy as sa

revision = '2025_08_10_0001_init'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('tg_id', sa.BigInteger, nullable=False, unique=True, index=True),
        sa.Column('username', sa.String(64)),
        sa.Column('password_hash', sa.String(255)),
        sa.Column('role', sa.String(16), nullable=False, server_default='owner'),
    )
    op.create_table(
        'links',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('owner_id', sa.Integer, sa.ForeignKey('users.id'), index=True),
        sa.Column('source_url', sa.String(2048), nullable=False),
        sa.Column('tag', sa.String(64), index=True),
        sa.Column('alias', sa.String(64)),
        sa.Column('vk_key', sa.String(128), nullable=False, unique=True, index=True),
        sa.Column('vk_short', sa.String(512), nullable=False),
        sa.Column('is_active', sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        'click_cache',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('link_id', sa.Integer, sa.ForeignKey('links.id'), index=True),
        sa.Column('bucket', sa.String(16), nullable=False),
        sa.Column('date', sa.DateTime(timezone=True)),
        sa.Column('clicks', sa.Integer, nullable=False, server_default='0'),
    )
    op.create_table(
        'utm_presets',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('owner_id', sa.Integer, sa.ForeignKey('users.id'), index=True),
        sa.Column('tag', sa.String(64), index=True),
        sa.Column('utm_source', sa.String(64)),
        sa.Column('utm_medium', sa.String(64)),
        sa.Column('utm_campaign', sa.String(128)),
        sa.Column('utm_content', sa.String(128)),
        sa.Column('utm_term', sa.String(128)),
        sa.UniqueConstraint('owner_id', 'tag', name='uq_owner_tag')
    )
    op.create_table(
        'web_tokens',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id'), index=True),
        sa.Column('code', sa.String(64), unique=True, index=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('is_used', sa.Boolean, nullable=False, server_default=sa.false()),
    )

def downgrade() -> None:
    op.drop_table('web_tokens')
    op.drop_table('utm_presets')
    op.drop_table('click_cache')
    op.drop_table('links')
    op.drop_table('users')
