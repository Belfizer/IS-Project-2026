from datetime import datetime,timezone
from flask import Blueprint,request,jsonify
from .db import get_db
from .security import login_required,current_user,permission_for,audit
bp=Blueprint("sharing",__name__)

@bp.post("/documents/<int:doc_id>/share")
@login_required
def share(doc_id):
    u=current_user();doc,_=permission_for(doc_id,"owner")
    if not doc:return jsonify({"error":"Only the owner can share this document."}),403
    d=request.get_json(silent=True) or {}; name=(d.get("username") or "").strip(); level=d.get("permission"); expiry=d.get("expires_at") or None
    if level not in ("viewer","editor"):return jsonify({"error":"Permission must be viewer or editor."}),400
    if expiry:
        try:
            dt=datetime.fromisoformat(expiry.replace("Z","+00:00"))
            if dt.tzinfo is None:dt=dt.replace(tzinfo=timezone.utc)
            if dt<=datetime.now(timezone.utc):raise ValueError()
            expiry=dt.isoformat()
        except ValueError:return jsonify({"error":"Expiry must be a future ISO-8601 timestamp."}),400
    db=get_db();recipient=db.execute("SELECT id FROM users WHERE username=?",(name,)).fetchone()
    if not recipient:return jsonify({"error":"Recipient not found."}),404
    if recipient["id"]==u["id"]:return jsonify({"error":"You already own this document."}),400
    db.execute("INSERT INTO permissions(document_id,user_id,permission,expires_at) VALUES(?,?,?,?) ON CONFLICT(document_id,user_id) DO UPDATE SET permission=excluded.permission,expires_at=excluded.expires_at",
               (doc_id,recipient["id"],level,expiry));db.commit()
    audit(u["id"],"document.share","document",doc_id,{"recipient_id":recipient["id"],"permission":level,"expires_at":expiry})
    return jsonify({"message":"Document shared"}),201

@bp.get("/documents/<int:doc_id>/shares")
@login_required
def shares(doc_id):
    doc,_=permission_for(doc_id,"owner")
    if not doc:return jsonify({"error":"Only owner can view sharing settings."}),403
    rows=get_db().execute("SELECT p.user_id,u.username,p.permission,p.expires_at FROM permissions p JOIN users u ON u.id=p.user_id WHERE p.document_id=? ORDER BY u.username",(doc_id,)).fetchall()
    return jsonify({"shares":[dict(r) for r in rows]})

@bp.delete("/documents/<int:doc_id>/share/<int:user_id>")
@login_required
def revoke(doc_id,user_id):
    u=current_user();doc,_=permission_for(doc_id,"owner")
    if not doc:return jsonify({"error":"Only owner can revoke access."}),403
    cur=get_db().execute("DELETE FROM permissions WHERE document_id=? AND user_id=?",(doc_id,user_id));get_db().commit()
    audit(u["id"],"document.revoke","document",doc_id,{"recipient_id":user_id,"removed":cur.rowcount})
    return jsonify({"message":"Access revoked. Previously downloaded copies cannot be recalled."})
