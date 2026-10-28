"""Crypto-shredding. Sensitive text is stored in the ledger only as AES-256-GCM ciphertext under a per-subject key that lives
OUTSIDE the database. The hash chain covers the ciphertext, so destroying the key makes the plaintext unrecoverable while the
chain still verifies. Limits: key files on an SSD or in backups may survive deletion (the overwrite is best effort); a key kept
beside the database protects nothing against someone who can read both; this is a software key store, not an HSM."""
import hashlib,os,uuid
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
class KeyVault:
    def __init__(self,directory):
        self.dir=Path(directory);self.dir.mkdir(parents=True,exist_ok=True)
    def _path(self,subject):return self.dir/(hashlib.sha256(subject.encode()).hexdigest()[:32]+'.key')
    def has(self,subject):return self._path(subject).exists()
    def _key(self,subject,create):
        p=self._path(subject)
        if p.exists():
            k=p.read_bytes()
            if len(k)!=32:raise ValueError('key file is damaged')
            return k
        if not create:raise ValueError('erased: the key for this subject no longer exists')
        k=AESGCM.generate_key(bit_length=256);tmp=p.with_name(p.name+'.'+uuid.uuid4().hex+'.tmp')
        fd=os.open(tmp,os.O_CREAT|os.O_EXCL|os.O_WRONLY|getattr(os,'O_BINARY',0),0o600)   # binary: Windows text mode would turn a 0x0a key byte into CRLF and corrupt the key
        try:os.write(fd,k);os.fsync(fd)
        finally:os.close(fd)
        try:os.link(tmp,p)                       # appears with its full content or not at all
        except FileExistsError:k=p.read_bytes()   # another writer won the race: use its key
        finally:
            try:os.unlink(tmp)
            except FileNotFoundError:pass
        if len(k)!=32:raise ValueError('key file is damaged')
        return k
    def seal(self,subject,plaintext):
        """Returns {'subject','key_id','nonce','ct'} (hex). The subject is bound in as associated data."""
        if not subject or not isinstance(plaintext,str):raise ValueError('subject and text required')
        k=self._key(subject,True);nonce=os.urandom(12)
        ct=AESGCM(k).encrypt(nonce,plaintext.encode(),subject.encode())
        return {'subject':subject,'key_id':hashlib.sha256(k).hexdigest()[:16],'nonce':nonce.hex(),'ct':ct.hex()}
    def open(self,sealed):
        k=self._key(sealed['subject'],False)
        try:return AESGCM(k).decrypt(bytes.fromhex(sealed['nonce']),bytes.fromhex(sealed['ct']),sealed['subject'].encode()).decode()
        except Exception as e:raise ValueError('cannot decrypt: wrong key or altered ciphertext') from e
    def destroy(self,subject):
        """Overwrites then deletes the key. After this the subject's sealed text is gone for good."""
        p=self._path(subject)
        if not p.exists():return False
        n=p.stat().st_size
        with open(p,'r+b') as f:f.write(b'\x00'*n);f.flush();os.fsync(f.fileno())
        p.unlink();return True
