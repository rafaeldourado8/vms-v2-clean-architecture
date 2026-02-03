"""E2E test: Recording cleanup workflow."""
import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from src.modules.streaming.domain.recording import Recording, RecordingStatus
from src.modules.streaming.domain.retention_policy import RetentionPolicy
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository
from src.modules.streaming.infrastructure.cleanup_service import CleanupService


@pytest.mark.asyncio
async def test_cleanup_expired_recordings():
    """Test cleanup of expired recordings."""
    # Setup
    recording_repo = InMemoryRecordingRepository()
    storage_service = MagicMock()
    storage_service.delete_recording = AsyncMock(return_value=True)
    
    cleanup_service = CleanupService(recording_repo, storage_service)
    
    # Create expired recording (8 days old with BASIC policy = 7 days)
    expired_recording = Recording(
        camera_id="cam-001",
        start_time=datetime.utcnow() - timedelta(days=8),
        retention_policy=RetentionPolicy.BASIC,
        storage_path="recordings/cam-001/old.mp4"
    )
    expired_recording.mark_completed()
    await recording_repo.save(expired_recording)
    
    # Create valid recording (5 days old with BASIC policy = 7 days)
    valid_recording = Recording(
        camera_id="cam-002",
        start_time=datetime.utcnow() - timedelta(days=5),
        retention_policy=RetentionPolicy.BASIC,
        storage_path="recordings/cam-002/recent.mp4"
    )
    valid_recording.mark_completed()
    await recording_repo.save(valid_recording)
    
    # Run cleanup
    deleted_count = await cleanup_service.cleanup_expired_recordings()
    
    # Verify only expired recording was deleted
    assert deleted_count == 1
    
    # Verify expired recording is gone
    expired = await recording_repo.get_by_id(expired_recording.id)
    assert expired is None
    
    # Verify valid recording still exists
    valid = await recording_repo.get_by_id(valid_recording.id)
    assert valid is not None


@pytest.mark.asyncio
async def test_cleanup_different_retention_policies():
    """Test cleanup with different retention policies."""
    recording_repo = InMemoryRecordingRepository()
    storage_service = MagicMock()
    storage_service.delete_recording = AsyncMock(return_value=True)
    
    cleanup_service = CleanupService(recording_repo, storage_service)
    
    # BASIC: expired (8 days, limit 7)
    basic_expired = Recording(
        camera_id="cam-001",
        start_time=datetime.utcnow() - timedelta(days=8),
        retention_policy=RetentionPolicy.BASIC,
        storage_path="recordings/basic_expired.mp4"
    )
    basic_expired.mark_completed()
    await recording_repo.save(basic_expired)
    
    # STANDARD: valid (10 days, limit 15)
    standard_valid = Recording(
        camera_id="cam-002",
        start_time=datetime.utcnow() - timedelta(days=10),
        retention_policy=RetentionPolicy.STANDARD,
        storage_path="recordings/standard_valid.mp4"
    )
    standard_valid.mark_completed()
    await recording_repo.save(standard_valid)
    
    # PREMIUM: valid (20 days, limit 30)
    premium_valid = Recording(
        camera_id="cam-003",
        start_time=datetime.utcnow() - timedelta(days=20),
        retention_policy=RetentionPolicy.PREMIUM,
        storage_path="recordings/premium_valid.mp4"
    )
    premium_valid.mark_completed()
    await recording_repo.save(premium_valid)
    
    # Run cleanup
    deleted_count = await cleanup_service.cleanup_expired_recordings()
    
    # Only BASIC expired should be deleted
    assert deleted_count == 1
    
    # Verify
    assert await recording_repo.get_by_id(basic_expired.id) is None
    assert await recording_repo.get_by_id(standard_valid.id) is not None
    assert await recording_repo.get_by_id(premium_valid.id) is not None
