from models import AuditLog
from sqlalchemy.orm import Session
from typing import Any, Optional


def log_action(
    db: Session,
    action: str,
    entity_type: str,
    entity_id: Optional[int] = None,
    details: Optional[str] = None
) -> AuditLog:
    """
    Log an action to the audit log
    
    Args:
        db: Database session
        action: Action performed (create, update, delete, borrow, return)
        entity_type: Type of entity (book, member, borrowing)
        entity_id: ID of the affected entity
        details: Additional details about the action
    
    Returns:
        AuditLog record
    """
    audit_log = AuditLog(
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details
    )
    db.add(audit_log)
    db.commit()
    db.refresh(audit_log)
    return audit_log


def get_entity_audit_logs(
    db: Session,
    entity_type: str,
    entity_id: int
) -> list:
    """Get all audit logs for a specific entity"""
    return db.query(AuditLog).filter(
        AuditLog.entity_type == entity_type,
        AuditLog.entity_id == entity_id
    ).order_by(AuditLog.timestamp.desc()).all()
