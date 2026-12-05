"""add role to user

Revision ID: 4e4a2666e200
Revises: 1c1d69938c34
Create Date: 2026-11-22 21:59:51.585504

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '4e4a2666e200'
down_revision = '1c1d69938c34'
branch_labels = None
depends_on = None


def upgrade():
    # step 1 - add role column, allow NULL for now, give server_default "user"
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'role',
                sa.String(length=50),
                nullable=True,
                server_default='user',
            )
        )

    # step 2 - make sure all existing rows have "user" as role
    op.execute('UPDATE "user" SET role = \'user\' WHERE role IS NULL')
    # explanation - quote table name "user" so Postgres doesn't treat it as a keyword

    # step 3 - now it's safe to make the column NOT NULL
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.alter_column('role', nullable=False)