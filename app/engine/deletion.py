'''
Tombstone pattern to remove nodes and edges

Tombstone deletion is a two-step delete pattern where a system marks deleted data with a special 
"tombstone" marker instead of erasing it right away, then physically purges it 
later during a background cleanup or compaction pass
'''

from __future__ import annotations
import hashlib
from collections.abc import Iterable

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.engine.vector_store import VectorStore
from app.models.orm import MemoryEdgeRow, MemoryEntityRow, MemoryRow, TombstoneRow

def content_hash(text:str)->str:
    return hashlib.sha256(text.strip().lower().encode("utf-8")).hexdigest()

def pair_hash(a:str, b:str, relation:str)->str:
    lo,hi = sorted((a,b))
    return content_hash(f"{lo}|{hi}|{relation}")

async def hard_delete(
        session: AsyncSession,
        vector_store: VectorStore | None,
        user_id:str,
        ids: Iterable[str],
)->int:
    '''
    remove nodes from every store.
    returns the num of edges that went w them
    '''
    ids = [i for i in ids]
    if not ids:
        return 0
    if vector_store is not None:
        await vector_store.delete_points(ids)
    
    touching = (MemoryEdgeRow.src_id.in_(ids)| (MemoryEdgeRow.dst_id.in_(ids)))
    edge_count = len(
        (
            await session.execute(
                select(MemoryEdgeRow.id).where(MemoryEdgeRow.user_id == user_id, touching)
            )
        ).all()
    )

    await session.execute(delete(MemoryEdgeRow).where(MemoryEdgeRow.user_id==user_id, touching))
    await session.execute(delete(MemoryEntityRow).where(MemoryEntityRow.memory_id.in_(ids)))
    await session.execute(
        delete(MemoryRow).where(MemoryRow.user_id==user_id, MemoryRow.id.in_(ids))
    )
    return edge_count

async def add_tombstone(
        session: AsyncSession,
        *,
        user_id: str,
        target_type: str,
        target_id:str,
        hash_:str,
        reason:str="user",
)->None:
    '''
    idempotent: same deletion arriving from two devices is one tombstone
    '''
    stmt = pg_insert(TombstoneRow).values(
        user_id=user_id,
        target_id=target_id,
        target_type=target_type,
        content_hash=hash_,
        reason=reason,
    )

    stmt = stmt.on_conflict_do_nothing(constraint="uq_tombstone_user_hash")
    await session.execute(stmt)

async def remove_tombstone(session:AsyncSession,*,user_id:str, target_type:str, hash_:str)->None:
    '''
    user re-creating something they deleted lifts the tombstone,
    basically undo and remember again
    '''
    await session.execute(
        delete(TombstoneRow).where(
            TombstoneRow.user_id == user_id,
            TombstoneRow.target_type== target_type,
            TombstoneRow.content_hash == hash_
        )
    )

async def is_tombstoned(session:AsyncSession,*,user_id:str, target_type:str, hash_:str)->bool:
    row = (
        await session.execute(
            select(TombstoneRow.id).where(
                TombstoneRow.user_id == user_id,
                TombstoneRow.target_type == target_type,
                TombstoneRow.content_hash == hash_
            )
        )
    ).first()
    return row is not None