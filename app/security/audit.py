'''
Append only logging of every permissioned read.

Every recall made with a capability token writes one row here,
appending which memory ids were returned and which scopes were in force

Never delete or update audit rows except a full 'forget me'
'''

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from app.models.orm import AuditLogRow

async def record_read(
        session: AsyncSession,
        *, # implies everything below must be passed by param name: val eg. {user_id:"abc"}
        user_id: str,
        grantee:str,
        grant_id: str | None,
        query: str,
        returned_ids: list[str],
        allowed_scopes:list[str],
) -> None:
    session.add(
        AuditLogRow(
            user_id=user_id,
            grantee=grantee,
            grant_id=grant_id,
            query=query,
            returned_ids=returned_ids,
            allowed_scopes=allowed_scopes
        )
    )