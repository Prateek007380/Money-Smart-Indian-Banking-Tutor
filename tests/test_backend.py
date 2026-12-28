"""Integration and unit tests for Auth, Module 1, Module 2, Module 3, and Gateway."""

import importlib.util
import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


def _load_app(rel_path: str, module_name: str):
    service_dir = (ROOT / rel_path).parent
    sys.path.insert(0, str(service_dir))
    spec = importlib.util.spec_from_file_location(module_name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.app


def test_auth_and_jwt_roles():
    auth_app = _load_app("services/auth_service/main.py", "auth_main")
    with TestClient(auth_app) as client:
        # Health check
        r = client.get("/health")
        assert r.status_code == 200

        # Login seeded learner
        r = client.post("/auth/login", json={"username": "learner_demo", "password": "Learner@123"})
        assert r.status_code == 200
        data = r.json()
        assert "access_token" in data
        assert data["user"]["role"] == "learner"
        learner_token = data["access_token"]

        # Protected /auth/me succeeds with token and fails without
        assert client.get("/auth/me").status_code == 401
        me = client.get("/auth/me", headers={"Authorization": f"Bearer {learner_token}"})
        assert me.status_code == 200
        assert me.json()["role"] == "learner"

        # Login trainer
        r_tr = client.post("/auth/login", json={"username": "trainer_demo", "password": "Trainer@123"})
        assert r_tr.status_code == 200
        trainer_token = r_tr.json()["access_token"]
        return learner_token, trainer_token


def test_module3_rag_rbac_and_search():
    learner_token, trainer_token = test_auth_and_jwt_roles()
    m3_app = _load_app("services/module3_rag/main.py", "m3_main")
    with TestClient(m3_app) as client:
        assert client.get("/health").status_code == 200

        # Unauthorized without token -> 401
        assert client.get("/api/m3/sources").status_code == 401

        # Learner can list sources and search
        sources = client.get("/api/m3/sources", headers={"Authorization": f"Bearer {learner_token}"})
        assert sources.status_code == 200
        assert len(sources.json()["sources"]) >= 4

        search = client.post(
            "/api/m3/search",
            json={"question": "What is the DICGC deposit insurance limit?", "top_k": 3},
            headers={"Authorization": f"Bearer {learner_token}"},
        )
        assert search.status_code == 200
        assert search.json()["count"] >= 1

        # Learner cannot ingest -> 403
        ingest_forbidden = client.post(
            "/api/m3/ingest",
            files={"file": ("test.txt", b"Sample RBI note", "text/plain")},
            headers={"Authorization": f"Bearer {learner_token}"},
        )
        assert ingest_forbidden.status_code == 403

        # Trainer can ingest -> 200
        ingest_ok = client.post(
            "/api/m3/ingest",
            files={"file": ("sample_note.txt", b"RBI UPI Lite supports small pinless payments.", "text/plain")},
            data={"title": "Test Note"},
            headers={"Authorization": f"Bearer {trainer_token}"},
        )
        assert ingest_ok.status_code == 200
        assert ingest_ok.json()["chunks_indexed"] >= 1


def test_module2_transformers_endpoints():
    learner_token, _ = test_auth_and_jwt_roles()
    m2_app = _load_app("services/module2_transformers/main.py", "m2_main")
    with TestClient(m2_app) as client:
        assert client.get("/health").status_code == 200
        cls = client.post(
            "/api/m2/classify",
            json={"query": "Do I need UPI PIN to receive money?"},
            headers={"Authorization": f"Bearer {learner_token}"},
        )
        assert cls.status_code == 200
        assert "predicted_product" in cls.json()

        gen = client.post(
            "/api/m2/generate-scenario",
            json={"product": "upi_safety", "temperature": 0.8, "top_k": 20, "top_p": 0.9},
            headers={"Authorization": f"Bearer {learner_token}"},
        )
        assert gen.status_code == 200
        assert "scenario" in gen.json()

        summ = client.post(
            "/api/m2/summarize-terms",
            json={"terms_text": "DICGC insures deposits up to Rs 5 lakh per depositor per bank."},
            headers={"Authorization": f"Bearer {learner_token}"},
        )
        assert summ.status_code == 200
        assert "summary" in summ.json()


def test_gateway_demo_statements():
    learner_token, _ = test_auth_and_jwt_roles()
    gw_app = _load_app("gateway/main.py", "gw_main")
    with TestClient(gw_app) as client:
        assert client.get("/api/demo/statements").status_code == 401
        res = client.get("/api/demo/statements", headers={"Authorization": f"Bearer {learner_token}"})
        assert res.status_code == 200
        assert len(res.json()["statements"]) >= 1
