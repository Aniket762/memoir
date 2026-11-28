'''
near duplicate detection using minhash + locality sensitive handling (lsh)

comparing every memory against all stored ones with embeddings is too slow. 
LSH bucketing shortlists, embeddings then confirms the survivors. 

Why Compare embeddings?
Very short texts give noisy estimates, so we confirm candidates with embeddings
before merging. 

Design Choice:

1. MinHash estimates Jaccard similarity of two text shingle sets. Hash each shingle and 
keep the minimum, the chance of two sets share a min-hash equals their jaccard similarlity. 
K hash functions give a k-length signature. 

2. LSH avoids comparing all signatures, split each sign into bands, hash each band into 
buckets, and only compare items that collide in a bucket.
'''

from __future__ import annotations
import hashlib
import re
from collections.abc import Iterable

def _singles(text:str, k:int=3) -> set[str]:
    '''
    word level k singles, sliding window of k consecutive words.

    shingling preserves a little word order, so "not happy" and "happy"
    don't look identical, k=3 handles short facts
    '''
    words = re.findall(r"[a-z0-9]+",text.lower())
    if len(words)<k:
        return set(words) or {text.lower().strip()}
    return {"".join(words[i:i+k]) for i in range(len(words)-k+1)}

def _hash_family(num_hashes:int)->list[int]:
    '''
    deterministic salts for num_hashes indepedent hash functions.  

    simulate a family of hashes by salting one strong hash(blake2b) with 
    a different integer each time - simpler than storing random a,b co-eff
    and good enough for shortlisting.
    '''
    return list(range(num_hashes))

def minhash_signature(text:str,num_hashes:int=64)->tuple[int,...]:
    '''
    compute k-length minhash signature of text

    for each of the k salted hash functions, take the minimum hash over all
    shingles. two similar texts share many of these minima.
    '''
    shingles = _singles(text)
    salts = _hash_family(num_hashes)
    sig:list[int] = []
    for salt in salts:
        best = None
        salt_bytes = salt.to_bytes(4,"little")
        for sh in shingles:
            h = hashlib.blake2b(sh.encode("utf-8"),salt=salt_bytes[:8],digest_size=8)
            val = int.from_bytes(h.digest(),"little")
            if best is None or val<best:
                best = val

        # empty shingle set is impossible but keep it total
        sig.append(best if best is not None else 0)
    return tuple(sig)

def estimated_jaccard(a:tuple[int,...],b:tuple[int,...])->float:
    '''
    fraction of signature positions that match
    '''
    if not a or not b or len(a)!=len(b):
        return 0.0
    matches = sum(1 for x,y in zip(a,b) if x==y)
    return matches/len(a)

class LSHIndex:
    '''
    banded lsh over minHash signatures for candidate:pair generation

    insert signatures,  `query` returns ids that collide in at least one band,
    i.e. the shortlist worth confirming with embeddings
    '''
    def __init__(self, num_hashes:int=64, bands:int=16)->None:
        if num_hashes%bands!=0:
            raise ValueError("num_hashes must be divisible by bands")
        self.num_hashes = num_hashes
        self.bands=bands
        self.rows = num_hashes//bands 

        # one bucket dict per band: band_key -> set of member ids
        self._buckets: list[dict[str,set[str]]] = [dict() for _ in range(bands)]
        self._sigs:dict[str,tuple[int,...]] = {}

    def _band_keys(self, sig:tuple[int,...]) -> list[str]:
        keys = []
        for b in range(self.bands):
            band = sig[b* self.rows: (b+1)*self.rows]
            # hash the band tuple into a compact bucket key
            keys.append(hashlib.blake2b(repr(band).encode(),digest_size=8).hexdigest())
        return keys
        
    def add(self, item_id: str, sig:tuple[int,...])-> None:
        self._sigs[item_id]=sig
        for b, key in enumerate(self._band_keys(sig)):
            self._buckets[b].setdefault(key,set()).add(item_id)

    def query(self,sig:tuple[int,...])->set[str]:
        '''
        return ids sharing at least one band bucked with sig
        '''
        candidates: set[str]=set()
        for b,key in enumerate(self._band_keys(sig)):
            candidates |= self._buckets[b].get(key,set())
        return candidates

    def candidate_pairs(self, ids:Iterable[str])-> set[frozenset[str]]:
        '''
        all unordered pairs among ids that collide in some band
        '''
        pairs: set[frozenset[str]] = set()
        for item_id in ids:
            sig = self._sigs.get(item_id)
            if sig is None:
                continue
            for other in self.query(sig):
                if other != item_id:
                    pairs.add(frozenset((item_id,other)))
            return pairs