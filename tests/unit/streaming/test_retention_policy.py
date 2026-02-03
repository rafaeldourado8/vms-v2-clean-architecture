import pytest
from datetime import timedelta
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan


def test_basic_retention_policy():
    """Testa política básica (7 dias)"""
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    assert policy.plan == RetentionPlan.BASIC
    assert policy.days == 7
    assert policy.retention_period == timedelta(days=7)


def test_standard_retention_policy():
    """Testa política standard (15 dias)"""
    policy = RetentionPolicy(RetentionPlan.STANDARD)
    
    assert policy.plan == RetentionPlan.STANDARD
    assert policy.days == 15
    assert policy.retention_period == timedelta(days=15)


def test_premium_retention_policy():
    """Testa política premium (30 dias)"""
    policy = RetentionPolicy(RetentionPlan.PREMIUM)
    
    assert policy.plan == RetentionPlan.PREMIUM
    assert policy.days == 30
    assert policy.retention_period == timedelta(days=30)


def test_retention_policy_equality():
    """Testa igualdade de políticas"""
    policy1 = RetentionPolicy(RetentionPlan.BASIC)
    policy2 = RetentionPolicy(RetentionPlan.BASIC)
    policy3 = RetentionPolicy(RetentionPlan.PREMIUM)
    
    assert policy1 == policy2
    assert policy1 != policy3
