import os
from pathlib import Path
from flask import Flask, jsonify, render_template, session
from .db import init_db, get_db
from .security import csrf_protect, ensure_demo_users
from .auth import bp as auth_bp
from .documents import bp as docs_bp
from .sharing import bp as sharing_bp
from .audit import bp as audit_bp

def create_app(test_config=None):
    base = Path(__file__).resolve().parent.parent
    app = Flask(__name__)
    # Keep the development session secret stable across restarts without using
    # a hard-coded fallback. Production deployments should set FLASK_SECRET_KEY.
    instance_dir = Path(app.instance_path)
    instance_dir.mkdir(parents=True, exist_ok=True)
    secret_path = instance_dir / "flask_secret.key"
    configured_secret = os.getenv("FLASK_SECRET_KEY")
    if not configured_secret:
        if not secret_path.exists():
            secret_path.write_text(os.urandom(48).hex(), encoding="utf-8")
            try:
                os.chmod(secret_path, 0o600)
            except OSError:
                pass
        configured_secret = secret_path.read_text(encoding="utf-8").strip()
    app.config.update(
        SECRET_KEY=configured_secret,
        DATABASE=str(base / "database" / "app.sqlite3"),
        STORAGE_DIR=str(base / "storage"),
        MAX_CONTENT_LENGTH=int(os.getenv("MAX_CONTENT_LENGTH_MB", "20")) * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE", "0") == "1",
        PERMANENT_SESSION_LIFETIME=1800
    )
    if test_config: app.config.update(test_config)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    Path(app.config["STORAGE_DIR"]).mkdir(parents=True, exist_ok=True)
    init_db(app)
    with app.app_context(): ensure_demo_users()
    app.before_request(csrf_protect)
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(docs_bp, url_prefix="/api/documents")
    app.register_blueprint(sharing_bp, url_prefix="/api")
    app.register_blueprint(audit_bp, url_prefix="/api/audit")

    @app.get("/")
    def home(): return render_template("index.html")

    @app.get("/api/me")
    def me():
        uid = session.get("user_id")
        if not uid: return jsonify({"authenticated": False})
        row = get_db().execute("SELECT id,username,role FROM users WHERE id=?", (uid,)).fetchone()
        if not row:
            session.clear()
            return jsonify({"authenticated": False})
        return jsonify({"authenticated": True, "user": dict(row), "csrf_token": session.get("csrf_token")})

    @app.errorhandler(413)
    def too_large(_): return jsonify({"error": "Upload exceeds the configured size limit."}), 413
    @app.errorhandler(404)
    def not_found(_): return jsonify({"error": "Not found."}), 404
    return app
