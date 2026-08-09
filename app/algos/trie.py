'''
Prefix tree for scope permission matching.

Granting personal allows personal.travel.flights but never allows work.*

Note: Security fails closed (UNK,empty) scopes deny by default, we split on
'.' match whole segments. So 'work' mever matches 'workshop'. 
'''

from __future__ import annotations

class _Node:
    __slots__ = ("children","terminal")

    def __init__(self)-> None:
        self.children: dict[str,_Node]={}
        self.terminal: bool = False

class ScopeTrie:
    '''
    holds granted scopes, answer if a target scope is allowed
    '''
    def __init__(self, granted_scopes:list[str]| None = None)->None:
        self._root=_Node()
        for scope in granted_scopes or []:
            self.grant(scope)

    def grant(self, scope:str)->None:
        node = self._root
        for segment in self._segments(scope):
            node = node.children.setdefault(segment,_Node())
        node.terminal=True 

    def allows(self,target_scope:str)->bool:
        segments = self._segments(target_scope)
        if not segments:
            return False 

        node = self._root
        for segment in segments:
            if node.terminal:
                return True

            child = node.children.get(segment)
            if child is None:
                return False

            node = child

        return node.terminal

    @staticmethod
    def _segments(scope:str)->list[str]:
        return [s for s in scope.strip().split(".") if s]