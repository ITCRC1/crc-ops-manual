"""línea de aprobación electrónica: rol del firmante, PDF controlado en la base y firma de descriptores

Revision ID: c1d2e3f4a5b6
Revises: b0c1d2e3f4a5
Create Date: 2026-12-03 15:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = 'c1d2e3f4a5b6'
down_revision: Union[str, None] = 'b0c1d2e3f4a5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

UUID = postgresql.UUID(as_uuid=True)


def _tiempos():
    return [
        sa.Column('creado_en', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('actualizado_en', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def upgrade() -> None:
    # SOPs: rol de cada firmante en la línea y PDF controlado guardado en la base (el disco
    # del servidor de Railway se borra en cada despliegue).
    op.add_column('firmantes_sop', sa.Column('rol_firma', sa.String(length=120), nullable=True))
    op.add_column('documento_controlado', sa.Column('pdf_contenido', sa.LargeBinary(), nullable=True))

    # Descriptores de puesto: misma línea de aprobación que los SOPs.
    op.create_table(
        'firmantes_descriptor',
        sa.Column('id', UUID, primary_key=True),
        sa.Column('descriptor_id', UUID, sa.ForeignKey('descriptor_puesto_master.id'), nullable=False, index=True),
        sa.Column('usuario_id', UUID, sa.ForeignKey('usuarios.id'), nullable=False, index=True),
        sa.Column('orden', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('obligatorio', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('rol_firma', sa.String(length=120), nullable=True),
        *_tiempos(),
    )
    op.create_table(
        'firmas_descriptor',
        sa.Column('id', UUID, primary_key=True),
        sa.Column('descriptor_id', UUID, sa.ForeignKey('descriptor_puesto_master.id'), nullable=False, index=True),
        sa.Column('version', sa.Integer(), nullable=False),
        sa.Column('usuario_id', UUID, sa.ForeignKey('usuarios.id'), nullable=False, index=True),
        sa.Column('fecha_hora', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metodo', sa.String(length=50), nullable=True),
        sa.Column('ip', sa.String(length=64), nullable=True),
        sa.Column('hash_pdf', sa.String(length=128), nullable=True),
        *_tiempos(),
    )
    op.create_table(
        'documento_controlado_descriptor',
        sa.Column('id', UUID, primary_key=True),
        sa.Column('descriptor_id', UUID, sa.ForeignKey('descriptor_puesto_master.id'), nullable=False, index=True),
        sa.Column('version', sa.Integer(), nullable=False),
        sa.Column('pdf_contenido', sa.LargeBinary(), nullable=False),
        sa.Column('hash_pdf', sa.String(length=128), nullable=False),
        sa.Column('fecha_firma', sa.DateTime(timezone=True), nullable=False),
        sa.Column('es_vigente', sa.Boolean(), nullable=False, server_default=sa.true()),
        *_tiempos(),
    )


def downgrade() -> None:
    op.drop_table('documento_controlado_descriptor')
    op.drop_table('firmas_descriptor')
    op.drop_table('firmantes_descriptor')
    op.drop_column('documento_controlado', 'pdf_contenido')
    op.drop_column('firmantes_sop', 'rol_firma')
