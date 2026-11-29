"""defer_product_changes_fk

Revision ID: 4e9c165e3825
Revises: 3f553d40d23a
Create Date: 2026-11-29 18:40:12.544730

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4e9c165e3825'
down_revision: Union[str, Sequence[str], None] = '3f553d40d23a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("productChanges_productId_fkey", "productChanges", type_="foreignkey")
    op.create_foreign_key(
        "productChanges_productId_fkey",
        "productChanges",
        "products",
        ["productId"],
        ["productId"],
        deferrable=True,
        initially="DEFERRED",
    )


def downgrade() -> None:
    op.drop_constraint("productChanges_productId_fkey", "productChanges", type_="foreignkey")
    op.create_foreign_key(
        "productChanges_productId_fkey",
        "productChanges",
        "products",
        ["productId"],
        ["productId"],
        ondelete="CASCADE",
    )