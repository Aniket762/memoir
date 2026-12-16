'''
Design Decision:
- Keeping orm seperate from schemas, so that we can reshape storage without breaking the API
- Vector embeddings(Qdrant) keyed by memory id stored in pgsql
- pgsql stores memory's metadata, graph-edges between memories

TODO: If edge lists grows, move to dedicated graph store
'''

from __future__ import annotations
from datetime import datetime, timezone
from sqlalchemy import(
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

def _utcnow() -> datetime:
    return datetime.now(timezone.utc)

class MemoryEventRow(Base):
    '''
    we capture the raw messages, kept for provenance and re-extraction

    If we improve extractor later, we can re-derive better memories from og text.
    '''

    _tablename_ = "memory_events"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(String, index=True,nullable=False)
    source: Mapped[str] = mapped_column(String,nullable=False)    
    role: Mapped[str] = mapped_column(String,nullable=False) 
    text: Mapped[str] = mapped_column(Text,nullable=False) 
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=_utcnow)
    thread_id: Mapped[str|None] = mapped_column(String, nullable=True)      

class MemoryRow(Base):
    '''
    A stored atomic memory's metadata (embedding lives in Qdrant by id)
    '''
    _tablename_ = "memories"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[str] = mapped_column(String, index=True,nullable=False)
    content: Mapped[str] = mapped_column(Text,nullable=False)
    importance: Mapped[float] = mapped_column(Float,default=0.5)
    confidence: Mapped[float] = mapped_column(Float,default=0.7)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=_utcnow)
    lastused_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=_utcnow)
    use_count: Mapped[int] = mapped_column(Integer,default=0)

    source_events:Mapped[list] = mapped_column(JSON,default=list)
    tags:Mapped[list] = mapped_column(JSON,default=list)

    # specifices TYPE OF DATA that we share with third party
    access_scope:Mapped[str] = mapped_column(String, default="personal.general",index=True) 

    # old data referenced by id of new data instead of deleting it
    superseded_by: Mapped[str|None] = mapped_column(String,nullable=True) 

class MemoryEdgeRow(Base):
    '''
    Weighted, directed edge between two memories, memory graph

    Edge wt, encodes relatedness (co-occurace, shared entities, embedding proximity),
    helps in pageRank walks
    '''
    _tablename_ = "memory_edges"

    _table_args_ = (
        UniqueConstraint("src_id","dst_id",name="uq_edge_src_dst")
    )

    id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
    user_id:Mapped[str] = mapped_column(String, index=True,nullable=False)
    src_id: Mapped[str] =mapped_column(ForeignKey("memories.id",ondelete="CASCADE"),index=True)
    dst_id: Mapped[str] =mapped_column(ForeignKey("memories.id",ondelete="CASCADE"),index=True)
    weight: Mapped[float] = mapped_column(Float,default=1.0)
    relation:Mapped[str] = mapped_column(String, default="related")

class TombstoneRow(Base):
    '''
    record of a deletion, keyed by content not id

    ids are per-device, a fact re-learned on another phone gets a new id.
    hashing the normalized content is what lets every device agree the 
    user deleted this!
    '''
    __tablename__ = "tombstones"
    __table_args__ = (
        UniqueConstraint("user_id","target_type","content_hash", name="uq_tombstone_user_hash")
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String, index=True, nullable=False)
    target_type: Mapped[str] = mapped_column(String, nullable=False)
    target_id: Mapped[str] = mapped_column(String, nullable=False)
    content_hash: Mapped[str] = mapped_column(String, nullable=False)
    deleted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, index=True)
    reason: Mapped[str] = mapped_column(String, default="user")

class MemoryGrantRow(Base):
    '''
    Scoped permission tokens, oAuth for memory

    When exposed to third party, we control from here, how much data we are actually exposing
   
    eg. for travel chat bot share rows mapped with travel.*
    '''
    _tablename_ = "memory_grants"

    grant_id: Mapped[str]= mapped_column(String, primary_key=True)
    user_id:Mapped[str] = mapped_column(String, index=True,nullable=False)
    grantee: Mapped[str]= mapped_column(String, nullable=False)
    scopes: Mapped[list]= mapped_column(JSON,default=list)
    expires_at: Mapped[datetime|None] = mapped_column(DateTime(timezone=True),nullable=True)
    revoked:Mapped[bool] = mapped_column(Boolean,default=False)

class MemoryEntityRow(Base):
    '''
    Memory mapping used to build the knowledge graph

    Indexed Interverted Index (entity->memories) that feeds edge creation
    '''
    _tablename_ = "memory_entities"
    _table_args_ = (
        UniqueConstraint("memory_id","entity", name="uq_entity_memory")
    )

    id:Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
    user_id: Mapped[str]= mapped_column(String, index=True,nullable=False)
    memory_id:Mapped[str] = mapped_column(
        ForeignKey("memories.id",ondelete="CASCADE"), index=True
    )
    entity:Mapped[str]= mapped_column(String,index=True,nullable=False)

class AuditLogRow(Base):
    '''
    delete only on 'forget me'
    '''
    _tablename_ = "audit_log"

    id:Mapped[int]= mapped_column(Integer,primary_key=True,autoincrement=True)
    user_id: Mapped[str] = mapped_column(String,index=True,nullable=False)
    grantee: Mapped[str] = mapped_column(String, nullable=False)
    grant_id: Mapped[str|None]= mapped_column(String,nullable=False)
    query:Mapped[str] = mapped_column(Text,nullable=False)
    returned_ids:Mapped[list] = mapped_column(JSON, default=list)
    allowed_scopes: Mapped[list] = mapped_column(JSON,default=list)
    created_at:Mapped[datetime] =mapped_column(DateTime(timezone=True),default=_utcnow)



