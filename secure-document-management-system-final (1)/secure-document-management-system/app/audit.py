from flask import Blueprint,jsonify
from .security import login_required,current_user,verify_audit
from .db import get_db
bp=Blueprint("audit",__name__)

@bp.get("")
@login_required
def events():
    u=current_user()
    if u["role"]=="admin":
        rows=get_db().execute("SELECT a.id,a.actor_id,u.username,a.action,a.target_type,a.target_id,a.details,a.created_at FROM audit_logs a LEFT JOIN users u ON u.id=a.actor_id ORDER BY a.id DESC LIMIT 300").fetchall()
    else:
        rows=get_db().execute("SELECT a.id,a.actor_id,u.username,a.action,a.target_type,a.target_id,a.details,a.created_at FROM audit_logs a LEFT JOIN users u ON u.id=a.actor_id WHERE a.actor_id=? ORDER BY a.id DESC LIMIT 200",(u["id"],)).fetchall()
    return jsonify({"events":[dict(r) for r in rows]})

@bp.get("/verify")
@login_required
def verify():
    if current_user()["role"]!="admin":return jsonify({"error":"Administrator role required."}),403
    ok,bad=verify_audit()
    return jsonify({"valid":ok,"failed_record_id":bad,"message":"Audit chain is valid." if ok else "Audit tampering detected."})
