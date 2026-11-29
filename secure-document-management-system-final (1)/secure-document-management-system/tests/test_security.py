from pathlib import Path
from app.db import get_db
from app.security import verify_audit
from tests.conftest import login,upload

def test_unauthorized_and_identifier_manipulation(client):
    a=login(client,"alice","Alice123!");doc=upload(client,a).json["document_id"]
    client.post("/api/auth/logout",headers={"X-CSRF-Token":a});login(client,"bob","Bob123!")
    assert client.get(f"/api/documents/{doc}/download").status_code==404
    assert client.get(f"/api/documents/{doc+999}/download").status_code==404

def test_storage_exposure_ciphertext(client,app):
    c=login(client,"alice","Alice123!");doc=upload(client,c,b"PLAINTEXT-SECRET-XYZ").json["document_id"]
    with app.app_context():
        row=get_db().execute("SELECT stored_name FROM documents WHERE id=?",(doc,)).fetchone()
    data=(Path(app.config["STORAGE_DIR"])/row["stored_name"]).read_bytes()
    assert b"PLAINTEXT-SECRET-XYZ" not in data

def test_external_modification_detected(client,app):
    c=login(client,"alice","Alice123!");doc=upload(client,c).json["document_id"]
    with app.app_context():
        row=get_db().execute("SELECT stored_name FROM documents WHERE id=?",(doc,)).fetchone()
    path=Path(app.config["STORAGE_DIR"])/row["stored_name"];data=bytearray(path.read_bytes());data[-1]^=1;path.write_bytes(data)
    assert client.get(f"/api/documents/{doc}/download").status_code==409

def test_privilege_misuse(client,app):
    a=login(client,"alice","Alice123!");doc=upload(client,a).json["document_id"]
    with app.app_context():
        bob=get_db().execute("SELECT id FROM users WHERE username='bob'").fetchone()
        get_db().execute("INSERT INTO permissions(document_id,user_id,permission) VALUES(?,?,'editor')",(doc,bob["id"]));get_db().commit()
    client.post("/api/auth/logout",headers={"X-CSRF-Token":a});b=login(client,"bob","Bob123!")
    assert client.delete(f"/api/documents/{doc}",headers={"X-CSRF-Token":b}).status_code==403

def test_permission_revocation(client,app):
    a=login(client,"alice","Alice123!");doc=upload(client,a).json["document_id"]
    with app.app_context():
        bob=get_db().execute("SELECT id FROM users WHERE username='bob'").fetchone()
        get_db().execute("INSERT INTO permissions(document_id,user_id,permission) VALUES(?,?,'viewer')",(doc,bob["id"]));get_db().commit()
    client.post("/api/auth/logout",headers={"X-CSRF-Token":a})
    b=login(client,"bob","Bob123!")
    assert client.get(f"/api/documents/{doc}/download").status_code==200
    client.post("/api/auth/logout",headers={"X-CSRF-Token":b})
    a=login(client,"alice","Alice123!")
    assert client.delete(f"/api/documents/{doc}/share/{bob['id']}",headers={"X-CSRF-Token":a}).status_code==200
    client.post("/api/auth/logout",headers={"X-CSRF-Token":a})
    login(client,"bob","Bob123!")
    assert client.get(f"/api/documents/{doc}/download").status_code==404

def test_audit_tampering(client,app):
    c=login(client,"alice","Alice123!");upload(client,c)
    with app.app_context():
        row=get_db().execute("SELECT id FROM audit_logs ORDER BY id LIMIT 1").fetchone()
        get_db().execute("UPDATE audit_logs SET action='tampered' WHERE id=?",(row["id"],));get_db().commit()
        ok,bad=verify_audit()
    assert not ok and bad==row["id"]

def test_admin_cannot_read_private_document(client):
    a=login(client,"alice","Alice123!");doc=upload(client,a).json["document_id"]
    client.post("/api/auth/logout",headers={"X-CSRF-Token":a});login(client,"admin","Admin123!")
    assert client.get(f"/api/documents/{doc}/download").status_code==404

def test_csrf_required_for_authenticated_state_changes(client):
    token=login(client,"alice","Alice123!")
    # Login is possible without a pre-existing CSRF token, but authenticated
    # state-changing requests must carry the session token.
    assert client.post("/api/auth/logout").status_code==403
    assert client.post("/api/auth/logout",headers={"X-CSRF-Token":token}).status_code==200
