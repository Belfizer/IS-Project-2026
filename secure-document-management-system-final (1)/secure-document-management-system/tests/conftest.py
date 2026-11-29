import base64,secrets,pytest,os
from app import create_app
@pytest.fixture
def app(tmp_path):
    os.environ["MASTER_KEY"]=base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
    os.environ["AUDIT_KEY"]="pytest-audit-secret"
    return create_app({"TESTING":True,"SECRET_KEY":"pytest-secret","DATABASE":str(tmp_path/"db.sqlite3"),"STORAGE_DIR":str(tmp_path/"storage")})
@pytest.fixture
def client(app): return app.test_client()
def login(client,name,pw):
    client.post("/api/auth/login",json={"username":name,"password":pw})
    return client.get("/api/me").get_json()["csrf_token"]
def upload(client,csrf,content=b"confidential test content"):
    from io import BytesIO
    return client.post("/api/documents",data={"file":(BytesIO(content),"sample.txt")},headers={"X-CSRF-Token":csrf},content_type="multipart/form-data")
