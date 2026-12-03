"""invitaciones_acceso: acceso por link de invitación (el usuario define su contraseña)

Revision ID: b0c1d2e3f4a5
Revises: a9b0c1d2e3f4
Create Date: 2026-12-03 10:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = 'b0c1d2e3f4a5'
down_revision: Union[str, None] = 'a9b0c1d2e3f4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'invitaciones_acceso',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('usuario_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('usuarios.id'), nullable=False),
        sa.Column('token_hash', sa.String(length=64), nullable=False),
        sa.Column('expira_en', sa.DateTime(timezone=True), nullable=False),
        sa.Column('usada_en', sa.DateTime(timezone=True), nullable=True),
        sa.Column('creada_por', postgresql.UUID(as_uuid=True), sa.ForeignKey('usuarios.id'), nullable=True),
        sa.Column('creado_en', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('actualizado_en', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_invitaciones_acceso_usuario_id', 'invitaciones_acceso', ['usuario_id'])
    op.create_index('ix_invitaciones_acceso_token_hash', 'invitaciones_acceso', ['token_hash'], unique=True)


def downgrade() -> None:
    op.drop_index('ix_invitaciones_acceso_token_hash', table_name='invitaciones_acceso')
    op.drop_index('ix_invitaciones_acceso_usuario_id', table_name='invitaciones_acceso')
    op.drop_table('invitaciones_acceso')
