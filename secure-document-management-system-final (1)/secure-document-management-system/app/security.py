import os, base64, hashlib, hmac, json, secrets
from datetime import datetime, timezone
from functools import wraps
from flask import request, session, jsonify, current_app
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from .db import get_db

def master_key():
    raw = os.getenv("MASTER_KEY")
    if raw:
        key = base64.urlsafe_b64decode(raw.encode())
        if len(key) != 32: raise RuntimeError("MASTER_KEY must decode to 32 bytes")
        return key
    path = os.path.join(current_app.instance_path, "master.key")
    os.makedirs(current_app.instance_path, exist_ok=True)
    if not os.path.exists(path):
        with open(path, "wb") as f: f.write(AESGCM.generate_key(bit_length=256))
        try: os.chmod(path, 0o600)
        except OSError: pass
    return open(path, "rb").read()

def hash_password(password):
    salt = secrets.token_bytes(16)
    value = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return base64.b64encode(salt + value).decode()

def verify_password(password, encoded):
    try:
        raw = base64.b64decode(encoded)
        actual = hashlib.scrypt(password.encode(), salt=raw[:16], n=2**14, r=8, p=1, dklen=32)
        return hmac.compare_digest(actual, raw[16:])
    except Exception: return False

def encrypt_bytes(data):
    dek = AESGCM.generate_key(bit_length=256)
    wn, fn = secrets.token_bytes(12), secrets.token_bytes(12)
    wrapped = AESGCM(master_key()).encrypt(wn, dek, b"SDMS-DEK-v1")
    encrypted = AESGCM(dek).encrypt(fn, data, b"SDMS-FILE-v1")
    return encrypted, wrapped, wn, fn

def decrypt_bytes(data, wrapped, wn, fn):
    dek = AESGCM(master_key()).decrypt(wn, wrapped, b"SDMS-DEK-v1")
    return AESGCM(dek).decrypt(fn, data, b"SDMS-FILE-v1")

def csrf_protect():
    if request.method in ("POST","PUT","PATCH","DELETE"):
        if request.path in ("/api/auth/register", "/api/auth/login") and not session.get("user_id"): return None
        supplied = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token")
        expected = session.get("csrf_token")
        if not supplied or not expected or not hmac.compare_digest(str(supplied), str(expected)):
            return jsonify({"error":"CSRF validation failed"}), 403

def login_required(fn):
    @wraps(fn)
    def inner(*args, **kwargs):
        if not session.get("user_id"): return jsonify({"error":"Authentication required"}), 401
        return fn(*args, **kwargs)
    return inner

def current_user():
    uid = session.get("user_id")
    return get_db().execute("SELECT id,username,role FROM users WHERE id=?", (uid,)).fetchone() if uid else None

def permission_for(doc_id, required="viewer"):
    user = current_user()
    doc = get_db().execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()
    if not user or not doc: return None, None
    if doc["owner_id"] == user["id"]: return doc, "owner"
    row = get_db().execute("SELECT permission,expires_at FROM permissions WHERE document_id=? AND user_id=?",
                           (doc_id,user["id"])).fetchone()
    if not row: return None, None
    if row["expires_at"]:
        try:
            expiry = datetime.fromisoformat(row["expires_at"].replace("Z","+00:00"))
            if expiry.tzinfo is None: expiry=expiry.replace(tzinfo=timezone.utc)
            if expiry <= datetime.now(timezone.utc): return None,None
        except ValueError: return None,None
    rank={"viewer":1,"editor":2,"owner":3}
    if rank.get(row["permission"],0) < rank.get(required,1): return None,None
    return doc,row["permission"]

def audit_key():
    return os.getenv("AUDIT_KEY", current_app.config["SECRET_KEY"]+"-audit").encode()

def audit(actor, action, target_type, target_id=None, details=None):
    db=get_db()
    last=db.execute("SELECT entry_hash FROM audit_logs ORDER BY id DESC LIMIT 1").fetchone()
    prev=last["entry_hash"] if last else "GENESIS"
    payload={"actor_id":actor,"action":action,"target_type":target_type,
             "target_id":str(target_id) if target_id is not None else None,
             "details":json.dumps(details or {},sort_keys=True,separators=(",",":")),"previous_hash":prev}
    canonical=json.dumps(payload,sort_keys=True,separators=(",",":")).encode()
    digest=hmac.new(audit_key(),canonical,hashlib.sha256).hexdigest()
    db.execute("INSERT INTO audit_logs(actor_id,action,target_type,target_id,details,previous_hash,entry_hash) VALUES(?,?,?,?,?,?,?)",
               (actor,action,target_type,payload["target_id"],payload["details"],prev,digest))
    db.commit()

def verify_audit():
    rows=get_db().execute("SELECT * FROM audit_logs ORDER BY id").fetchall()
    prev="GENESIS"
    for row in rows:
        payload={"actor_id":row["actor_id"],"action":row["action"],"target_type":row["target_type"],
                 "target_id":row["target_id"],"details":row["details"],"previous_hash":prev}
        expected=hmac.new(audit_key(),json.dumps(payload,sort_keys=True,separators=(",",":")).encode(),hashlib.sha256).hexdigest()
        if row["previous_hash"]!=prev or not hmac.compare_digest(expected,row["entry_hash"]): return False,row["id"]
        prev=row["entry_hash"]
    return True,None

def ensure_demo_users():
    db=get_db()
    for username,password,role in [("admin","Admin123!","admin"),("alice","Alice123!","user"),
                                   ("bob","Bob123!","user"),("charlie","Charlie123!","user")]:
        if not db.execute("SELECT id FROM users WHERE username=?",(username,)).fetchone():
            db.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                       (username,hash_password(password),role))
    db.commit()
