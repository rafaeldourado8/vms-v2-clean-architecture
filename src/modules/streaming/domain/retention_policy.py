from enum import Enum
from datetime import timedelta
from src.core.domain.value_object import ValueObject


class RetentionPlan(Enum):
    """Planos de retenção"""
    BASIC = "basic"      # 7 dias
    STANDARD = "standard"  # 15 dias
    PREMIUM = "premium"   # 30 dias


class RetentionPolicy(ValueObject):
    """Value Object: Política de retenção"""
    
    RETENTION_DAYS = {
        RetentionPlan.BASIC: 7,
        RetentionPlan.STANDARD: 15,
        RetentionPlan.PREMIUM: 30
    }
    
    def __init__(self, plan: RetentionPlan):
        self.plan = plan
        self.days = self.RETENTION_DAYS[plan]
    
    @property
    def retention_period(self) -> timedelta:
        """Retorna período de retenção"""
        return timedelta(days=self.days)
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, RetentionPolicy):
            return False
        return self.plan == other.plan
    
    def __hash__(self) -> int:
        return hash(self.plan)
