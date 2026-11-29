import uuid, hashlib
from pathlib import Path
from io import BytesIO
from flask import Blueprint, request, jsonify, current_app, send_file
from werkzeug.utils import secure_filename
from .db import get_db
from .security import login_required,current_user,permission_for,encrypt_bytes,decrypt_bytes,audit

bp=Blueprint("documents",__name__)
ALLOWED={".pdf",".txt",".doc",".docx",".png",".jpg",".jpeg",".csv",".xlsx"}
@bp.get("")
@login_required
def listing():
    u=current_user()
    rows=get_db().execute("SELECT DISTINCT d.id,d.owner_id,d.original_name,d.mime_type,d.size_bytes,d.sha256,d.created_at,d.updated_at,CASE WHEN d.owner_id=? THEN 'owner' ELSE p.permission END my_permission FROM documents d LEFT JOIN permissions p ON p.document_id=d.id AND p.user_id=? WHERE d.owner_id=? OR p.user_id=? ORDER BY d.created_at DESC",
                          (u["id"],u["id"],u["id"],u["id"])).fetchall()
    return jsonify({"documents":[dict(r) for r in rows]})

@bp.post("")
@login_required
def upload():
    u=current_user(); f=request.files.get("file")
    if not f or not f.filename: return jsonify({"error":"Select a file."}),400
    name=secure_filename(f.filename)
    if not name or Path(name).suffix.lower() not in ALLOWED: return jsonify({"error":"Unsupported file type."}),400
    plain=f.read()
    if not plain: return jsonify({"error":"Empty files are not accepted."}),400
    encrypted,wrapped,wn,fn=encrypt_bytes(plain); stored=uuid.uuid4().hex+".enc"
    (Path(current_app.config["STORAGE_DIR"])/stored).write_bytes(encrypted)
    cur=get_db().execute("INSERT INTO documents(owner_id,original_name,stored_name,mime_type,size_bytes,sha256,wrapped_key,wrap_nonce,file_nonce) VALUES(?,?,?,?,?,?,?,?,?)",
        (u["id"],name,stored,f.mimetype or "application/octet-stream",len(plain),hashlib.sha256(plain).hexdigest(),wrapped,wn,fn))
    get_db().commit(); audit(u["id"],"document.upload","document",cur.lastrowid,{"filename":name,"size":len(plain)})
    return jsonify({"message":"Encrypted upload complete","document_id":cur.lastrowid}),201

@bp.get("/<int:doc_id>/download")
@login_required
def download(doc_id):
    doc,level=permission_for(doc_id,"viewer")
    if not doc:
        audit(current_user()["id"],"document.access_denied","document",doc_id,{})
        return jsonify({"error":"Document not found or access denied."}),404
    try:
        encrypted=(Path(current_app.config["STORAGE_DIR"])/doc["stored_name"]).read_bytes()
        plain=decrypt_bytes(encrypted,doc["wrapped_key"],doc["wrap_nonce"],doc["file_nonce"])
        if hashlib.sha256(plain).hexdigest()!=doc["sha256"]: raise ValueError("digest mismatch")
    except Exception:
        audit(current_user()["id"],"document.integrity_failure","document",doc_id,{})
        return jsonify({"error":"Document integrity verification failed. No file released."}),409
    audit(current_user()["id"],"document.download","document",doc_id,{"permission":level})
    return send_file(BytesIO(plain),as_attachment=True,download_name=doc["original_name"],mimetype=doc["mime_type"],max_age=0)

@bp.post("/<int:doc_id>/replace")
@login_required
def replace(doc_id):
    doc,level=permission_for(doc_id,"editor")
    if not doc: return jsonify({"error":"Document not found or edit permission required."}),404
    f=request.files.get("file")
    if not f or not f.filename: return jsonify({"error":"Select a replacement file."}),400
    name=secure_filename(f.filename)
    if Path(name).suffix.lower() not in ALLOWED: return jsonify({"error":"Unsupported file type."}),400
    plain=f.read()
    if not plain: return jsonify({"error":"Empty files are not accepted."}),400
    encrypted,wrapped,wn,fn=encrypt_bytes(plain); stored=uuid.uuid4().hex+".enc"
    folder=Path(current_app.config["STORAGE_DIR"]); (folder/stored).write_bytes(encrypted)
    get_db().execute("UPDATE documents SET original_name=?,stored_name=?,mime_type=?,size_bytes=?,sha256=?,wrapped_key=?,wrap_nonce=?,file_nonce=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
       (name,stored,f.mimetype or "application/octet-stream",len(plain),hashlib.sha256(plain).hexdigest(),wrapped,wn,fn,doc_id))
    get_db().commit()
    try:(folder/doc["stored_name"]).unlink(missing_ok=True)
    except OSError:pass
    audit(current_user()["id"],"document.replace","document",doc_id,{"filename":name})
    return jsonify({"message":"Document replaced"})

@bp.delete("/<int:doc_id>")
@login_required
def delete(doc_id):
    doc,level=permission_for(doc_id,"owner")
    if not doc:return jsonify({"error":"Only the owner can delete this document."}),403
    get_db().execute("DELETE FROM documents WHERE id=?",(doc_id,));get_db().commit()
    try:(Path(current_app.config["STORAGE_DIR"])/doc["stored_name"]).unlink(missing_ok=True)
    except OSError:pass
    audit(current_user()["id"],"document.delete","document",doc_id,{})
    return jsonify({"message":"Document deleted"})
