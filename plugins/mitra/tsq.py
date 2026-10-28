"""RFC 3161 time-stamp REQUEST builder. It only builds the DER bytes for a TimeStampReq over a sha256 digest (for example an
anchor's head hash); it opens no network connection. Submitting it to a time-stamping authority, and verifying the reply, are
left to the operator (the helper prints a curl command). Until a reply is obtained and verified, nothing here is timestamped."""
import os
SHA256_OID=bytes.fromhex('0609608648016503040201')
def _len(n):
    if n<0x80:return bytes([n])
    b=n.to_bytes((n.bit_length()+7)//8,'big');return bytes([0x80|len(b)])+b
def _tlv(tag,body):return bytes([tag])+_len(len(body))+body
def build_tsq(digest_hex,nonce=None,cert_req=True):
    d=bytes.fromhex(digest_hex)
    if len(d)!=32:raise ValueError('sha256 digest of 32 bytes required')
    nonce=nonce if nonce is not None else int.from_bytes(os.urandom(8),'big')>>1
    nb=nonce.to_bytes(max(1,(nonce.bit_length()+8)//8),'big')
    alg=_tlv(0x30,SHA256_OID+bytes.fromhex('0500'))
    imprint=_tlv(0x30,alg+_tlv(0x04,d))
    body=_tlv(0x02,b'\x01')+imprint+_tlv(0x02,nb)+(_tlv(0x01,b'\xff') if cert_req else b'')
    return _tlv(0x30,body)
def curl_command(tsa_url,tsq_path,tsr_path):
    return f'curl -sS -H "Content-Type: application/timestamp-query" --data-binary @{tsq_path} {tsa_url} -o {tsr_path}'
def parse(der):
    """Tiny DER reader used by the tests: returns (tag, content) for the outer element and checks the length."""
    tag=der[0];l=der[1]
    if l<0x80:start,n=2,l
    else:k=l&0x7f;start,n=2+k,int.from_bytes(der[2:2+k],'big')
    if start+n!=len(der):raise ValueError('length mismatch')
    return tag,der[start:]
