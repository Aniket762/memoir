'''
qdrant wrapper for approximate nearest neighbour (ANN) search

Problem:
compare memory embeddings, at query time gives O(N*dim). Not possible for millions.

DR Choice:
Qdrant uses HNSW, a layered graph of vectors: search starts in sparse lanes, hops
greedily toward the query, then descends to refine, keeping a small pq of best candidates.

O(logN) hops for tiny, tunable recall loss.
'''

from __future__ import annotations

from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models as qm

from app.config import get_settings
from app.models.schemas import Memory

class VectorStore:
    '''
    this async wrapper over a single qdrant collection of memory vectors
    '''
    def __init__(self, client:AsyncQdrantClient, collection:str, dim: int)->None:
        self.__client = client
        self._collection = collection
        self._dim = dim

    @classmethod
    def from_settings(cls)->"VectorStore":
        s = get_settings()
        return cls(AsyncQdrantClient(url=s.qdrant_url), s.qdrant_collection, s.embedding_dim)

    async def ensure_collection(self)->None:
        '''
        create the collection if missing

        COSINE distance pairs with L2-normalized vectors so distance
        is a true semantic similarity measure
        '''
        exists = await self.__client.collection_exists(self._collection)
        if not exists:
            await self.__client.create_collection(
                collection_name=self._collection,
                vectors_config=qm.VectorParams(size=self._dim, distance=qm.Distance.COSINE)
            )

    async def upsert(self, memory:Memory, vector:list[float])->None:
        '''
        insert/replace one memory's vector, carrying key metadata in payload
        '''
        await self.__client.upsert(
            collection_name=self._collection,
            points=[
                qm.PointStruct(
                    id = memory.id,
                    vector=vector,
                    payload = {
                        "user_id":memory.user_id,
                        "content":memory.content,
                        "access_scope":memory.access_scope
                    }
                )
            ]
        )

    async def search(
            self, 
            user_id:str, 
            query_vector:list[float],
            limit: int,
            allowed_scopes: list[str] | None= None,
        )-> list[tuple[str,float]]:
        '''
        returnn [(memory_id,similarility_score),....] nearest to query
        '''
        must: list[qm.FieldCondition] = [
            qm.FieldCondition(key="user_id",match=qm.MatchValue(value=user_id))
        ]

        if allowed_scopes:
            must.append(
                qm.FieldCondition(key="access_scope",match=qm.MatchValue(any=allowed_scopes))
            )

        results = await self.__client.query_points(
            collection_name=self._collection,
            query=query_vector,
            limit=limit,
            query_filter=qm.Filter(must=must),
            with_payload=False
        )

        # qdrant returns cosine similarity as score
        return [(str(p.id),float(p.score)) for p in results.points]

    async def delete_user(self, user_id:str)->None:
        '''
        hard delete every vector for a user, the forget-me feat
        '''
        await self.__client.delete(
            collection_name=self._collection,
            points_selector=qm.FilterSelector(
                filter= qm.Filter(
                    must = [qm.FieldCondition(key="user_id", match=qm.MatchValue(value=user_id))]
                )
            )
        )

    async def delete_points(self, memory_ids: list[str])->None:
        '''
        delete specific vectors by id
        '''
        if not memory_ids:
            return
        await self.__client.delete(
            collection_name=self._collection,
            points_selector=qm.PointIdsList(points=memory_ids)
        )