import pytest
from src.core.domain.value_object import ValueObject


class TestValueObject(ValueObject):
    def __init__(self, value: str):
        self.value = value


def test_value_object_equality():
    vo1 = TestValueObject("test")
    vo2 = TestValueObject("test")
    assert vo1 == vo2


def test_value_object_inequality():
    vo1 = TestValueObject("test1")
    vo2 = TestValueObject("test2")
    assert vo1 != vo2


def test_value_object_hash():
    vo1 = TestValueObject("test")
    vo2 = TestValueObject("test")
    assert hash(vo1) == hash(vo2)
