import pytest
from src.core.domain.entity import Entity


class TestEntity(Entity):
    """Entity de teste"""
    pass


def test_entity_creates_with_id():
    entity = TestEntity()
    assert entity.id is not None
    assert len(entity.id) == 36  # UUID format


def test_entity_creates_with_custom_id():
    entity = TestEntity(id="custom-id")
    assert entity.id == "custom-id"


def test_entity_equality():
    entity1 = TestEntity(id="same-id")
    entity2 = TestEntity(id="same-id")
    assert entity1 == entity2


def test_entity_inequality():
    entity1 = TestEntity(id="id-1")
    entity2 = TestEntity(id="id-2")
    assert entity1 != entity2


def test_entity_hash():
    entity1 = TestEntity(id="same-id")
    entity2 = TestEntity(id="same-id")
    assert hash(entity1) == hash(entity2)
