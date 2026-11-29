import secrets
from flask import Blueprint, request, jsonify, session
from .db import get_db
from .security import hash_password, verify_password, audit, login_required

bp=Blueprint("auth",__name__)
@bp.post("/register")
def register():
    d=request.get_json(silent=True) or {}; name=(d.get("username") or "").strip(); pw=d.get("password") or ""
    if len(name)<3 or len(name)>40 or not name.replace("_","").isalnum(): return jsonify({"error":"Username must be 3-40 letters, numbers or underscores."}),400
    if len(pw)<10: return jsonify({"error":"Password must be at least 10 characters."}),400
    db=get_db()
    try:
        cur=db.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,'user')",(name,hash_password(pw))); db.commit()
    except Exception: return jsonify({"error":"Username already exists."}),409
    session.clear(); session["user_id"]=cur.lastrowid; session["csrf_token"]=secrets.token_urlsafe(32); session.permanent=True
    audit(cur.lastrowid,"user.register","user",cur.lastrowid,{})
    return jsonify({"message":"Account created","csrf_token":session["csrf_token"]}),201

@bp.post("/login")
def login():
    d=request.get_json(silent=True) or {}; name=(d.get("username") or "").strip(); pw=d.get("password") or ""
    user=get_db().execute("SELECT * FROM users WHERE username=?",(name,)).fetchone()
    if not user or not verify_password(pw,user["password_hash"]): return jsonify({"error":"Invalid username or password."}),401
    session.clear(); session["user_id"]=user["id"]; session["csrf_token"]=secrets.token_urlsafe(32); session.permanent=True
    audit(user["id"],"auth.login","user",user["id"],{})
    return jsonify({"message":"Logged in","csrf_token":session["csrf_token"]})

@bp.post("/logout")
@login_required
def logout():
    from .security import current_user
    u=current_user(); audit(u["id"],"auth.logout","user",u["id"],{}); session.clear()
    return jsonify({"message":"Logged out"})

@bp.get("/users")
@login_required
def users():
    rows=get_db().execute("SELECT id,username,role FROM users ORDER BY username").fetchall()
    return jsonify({"users":[dict(x) for x in rows]})
