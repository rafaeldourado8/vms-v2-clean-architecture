"""LGPD compliance routes."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from src.modules.admin.lgpd import lgpd_service
from src.api.fastapi_app.dependencies import get_current_user
from src.core.infrastructure.audit_log import audit_logger

router = APIRouter(prefix="/api/lgpd", tags=["lgpd"])


class DataExportResponse(BaseModel):
    user_id: str
    export_date: str
    data: dict


class DataDeletionResponse(BaseModel):
    user_id: str
    deletion_date: str
    deleted_items: dict


class AnonymizationResponse(BaseModel):
    user_id: str
    anonymization_date: str
    anonymized_items: dict


class ConsentResponse(BaseModel):
    user_id: str
    consents: dict
    last_updated: str


@router.get("/export", response_model=DataExportResponse)
async def export_my_data(user: dict = Depends(get_current_user)):
    """Export user data (LGPD Art. 18, III)."""
    user_id = user["user_id"]
    
    audit_logger.log(
        user_id=user_id,
        action="data_export",
        resource_type="lgpd",
        resource_id=user_id
    )
    
    return lgpd_service.export_user_data(user_id)


@router.delete("/delete", response_model=DataDeletionResponse)
async def delete_my_data(user: dict = Depends(get_current_user)):
    """Delete user data (LGPD Art. 18, VI)."""
    user_id = user["user_id"]
    
    audit_logger.log(
        user_id=user_id,
        action="data_deletion",
        resource_type="lgpd",
        resource_id=user_id
    )
    
    return lgpd_service.delete_user_data(user_id)


@router.post("/anonymize", response_model=AnonymizationResponse)
async def anonymize_my_data(user: dict = Depends(get_current_user)):
    """Anonymize user data (LGPD Art. 16)."""
    user_id = user["user_id"]
    
    audit_logger.log(
        user_id=user_id,
        action="data_anonymization",
        resource_type="lgpd",
        resource_id=user_id
    )
    
    return lgpd_service.anonymize_user_data(user_id)


@router.get("/consent", response_model=ConsentResponse)
async def get_my_consent(user: dict = Depends(get_current_user)):
    """Get consent status (LGPD Art. 8)."""
    user_id = user["user_id"]
    return lgpd_service.get_consent_status(user_id)
