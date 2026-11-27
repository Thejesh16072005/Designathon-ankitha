from alembic import op
import sqlalchemy as sa

revision='20261127_001'
down_revision=None
branch_labels=None
depends_on=None


def upgrade():
    op.create_table('flights',sa.Column('id',sa.String(36),primary_key=True),sa.Column('flight_number',sa.String(20),nullable=False),sa.Column('origin',sa.String(3),nullable=False),sa.Column('destination',sa.String(3),nullable=False),sa.Column('scheduled_departure',sa.DateTime(timezone=True),nullable=False),sa.Column('status',sa.String(30),nullable=False))
    op.create_table('passengers',sa.Column('id',sa.String(36),primary_key=True),sa.Column('name',sa.String(120),nullable=False),sa.Column('email',sa.String(180),nullable=False),sa.Column('phone',sa.String(30),nullable=False),sa.Column('preferred_language',sa.String(10),nullable=False),sa.Column('is_vip',sa.Boolean(),nullable=False))
    op.create_index('ix_flights_flight_number','flights',['flight_number'],unique=True)


def downgrade():
    op.drop_index('ix_flights_flight_number',table_name='flights')
    op.drop_table('passengers')
    op.drop_table('flights')
