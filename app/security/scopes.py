'''
a thin wrapper around ScopeTrie

keeping it here, makes it unit testable in isolation + one home for rule.
Important for security control since rest of the app calls the wrapper
'''

from __future__ import annotations
from app.algos.trie import ScopeTrie

class ScopeChecker:
    def __init__(self, granted_scopes:list[str])->None:
        self._trie = ScopeTrie(granted_scopes)
        self._granted = list(granted_scopes)

    def allows(self, memory_scope:str)-> bool:
        return self._trie.allows(memory_scope)

    @property
    def granted(self)-> list[str]:
        return self._granted