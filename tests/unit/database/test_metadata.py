"""Tests for deterministic SQLAlchemy naming."""

from sqlalchemy import Column, ForeignKey, Integer, String, Table, UniqueConstraint

from aios_database.metadata import metadata


def test_constraint_and_index_names_are_deterministic() -> None:
    parent = Table(
        "naming_parent",
        metadata,
        Column("id", Integer, primary_key=True),
    )
    child = Table(
        "naming_child",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("parent_id", ForeignKey(parent.c.id), index=True),
        Column("label", String, nullable=False),
        UniqueConstraint("label"),
    )

    names = {constraint.name for constraint in child.constraints}
    index_names = {index.name for index in child.indexes}

    assert names == {
        "pk_naming_child",
        "fk_naming_child_parent_id_naming_parent",
        "uq_naming_child_label",
    }
    assert index_names == {"ix_naming_child_parent_id"}

    metadata.remove(child)
    metadata.remove(parent)
