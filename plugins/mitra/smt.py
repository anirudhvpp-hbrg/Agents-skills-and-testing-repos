"""Sparse Merkle tree over the ledger's current rows. Gives a compact root plus inclusion AND non-inclusion proofs, which a bare
hash chain cannot: 'no claim with this id existed when the root was anchored' is a checkable statement.
Depth 256 over sha256(entity:id); leaves are hashes of row bodies. Standard-library only. This is a straightforward
construction written for this candidate and has not been audited or checked against another implementation."""
import hashlib,json,sqlite3
from pathlib import Path
DEPTH=256
TABLES=('sources','claims','packets','experiments','ideas','beliefs')
def _h(b):return hashlib.sha256(b).digest()
EMPTY=[b'\x00'*32]
for _ in range(DEPTH):EMPTY.append(_h(b'N'+EMPTY[-1]+EMPTY[-1]))
def key_of(entity,ident):return int.from_bytes(_h((entity+':'+ident).encode()),'big')
def leaf_of(body):return _h(b'L'+_h(body.encode()))
class SMT:
    def __init__(self):self.nodes={}
    def _get(self,level,prefix):return self.nodes.get((level,prefix),EMPTY[level])
    def set(self,key,leaf):
        self.nodes[(0,key)]=leaf
        for level in range(DEPTH):
            prefix=key>>level;sib=self._get(level,prefix^1);cur=self.nodes[(level,prefix)]
            left,right=(cur,sib) if prefix%2==0 else (sib,cur)
            self.nodes[(level+1,prefix>>1)]=_h(b'N'+left+right)
    def root(self):return self._get(DEPTH,0).hex()
    def prove(self,key):
        """256 sibling hashes from leaf to root. Works whether or not the key is present."""
        return [self._get(level,(key>>level)^1).hex() for level in range(DEPTH)]
    def present(self,key):return (0,key) in self.nodes
def verify(root_hex,key,body,siblings):
    """body=None asserts NON-inclusion (the position holds the empty leaf); otherwise asserts inclusion of that exact body."""
    if len(siblings)!=DEPTH:return False
    cur=leaf_of(body) if body is not None else EMPTY[0]
    for level in range(DEPTH):
        sib=bytes.fromhex(siblings[level]);left,right=(cur,sib) if (key>>level)%2==0 else (sib,cur)
        cur=_h(b'N'+left+right)
    return cur.hex()==root_hex
def from_ledger(db):
    c=sqlite3.connect('file:'+Path(db).resolve().as_posix()+'?mode=ro',uri=True);t=SMT()
    try:
        for table in TABLES:
            for ident,body in c.execute(f'select id,body from {table}'):t.set(key_of(table,ident),leaf_of(body))
    finally:c.close()
    return t
