"""Store owner-visible request and response bodies.

Revision ID: 042_request_log_payloads
Revises: 041_api_key_provider_access
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

revision = "042_request_log_payloads"
down_revision = "041_api_key_provider_access"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # MySQL TEXT is limited to 64 KiB.
    payload_type = sa.Text().with_variant(mysql.LONGTEXT(), "mysql")
    columns = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("request_log")}
    for name in ("request_payload", "response_payload"):
        if name not in columns:
            op.add_column("request_log", sa.Column(name, payload_type, nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("request_log") as batch:
        batch.drop_column("response_payload")
        batch.drop_column("request_payload")
