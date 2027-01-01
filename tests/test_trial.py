import io
import json

import pytest
import sqlalchemy as sa
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy.pool import StaticPool

from app.config import Settings, get_settings
from app.main import app
from app.services import access_store, analysis_service

STATS = {"sex": "male", "age": "25", "height_cm": "180", "weight_kg": "80", "waist_cm": "90", "language": "fr"}
READING = {"body_visible": True, "looks_adult": True, "body_fat_pct": 22, "photo_confidence": "high"}


@pytest.fixture
def client(monkeypatch):
    engine = sa.create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    access_store._metadata.create_all(engine)
    monkeypatch.setattr(access_store, "get_engine", lambda: engine)
    return TestClient(app)


@pytest.fixture
def model(monkeypatch):
    answer = dict(READING)

    async def fake(messages, max_tokens):
        return json.dumps(answer)

    monkeypatch.setattr(analysis_service, "complete_json", fake)
    return answer


def signup(client, email="a@b.fr", **extra):
    return client.post("/api/v1/access/start", json={"email": email, "is_adult": True, **extra})


def analyze(client, **stats):
    buf = io.BytesIO()
    Image.new("RGB", (40, 60)).save(buf, "JPEG")
    return client.post("/api/v1/analysis/upload", data={**STATS, **stats}, files={"photo": ("p.jpg", buf.getvalue(), "image/jpeg")})


def test_email_is_required(client, model):
    assert analyze(client).status_code == 401
    program = client.post("/api/v1/chat", json={"messages": [{"role": "user", "content": "hi"}]})
    assert program.status_code == 401


def test_one_free_analysis(client, model):
    assert signup(client).json()["remaining"]["analyses"] == 1
    first = analyze(client)
    assert first.status_code == 200
    assert first.json()["body_fat_low"] < first.json()["body_fat_pct"] < first.json()["body_fat_high"]
    assert analyze(client).status_code == 402
    assert signup(client).status_code == 409


def test_gmail_aliases_share_one_trial(client, model):
    signup(client, "jean.dupont@gmail.com")
    analyze(client)
    assert signup(client, "jeandupont+2@gmail.com").status_code == 409


@pytest.mark.parametrize("change", [{"body_visible": False}, {"looks_adult": False}, {"body_fat_pct": 0}])
def test_refused_photo_gives_the_trial_back(client, model, change):
    signup(client)
    model.update(change)
    assert analyze(client).status_code == 422
    model.update(READING)
    assert analyze(client).status_code == 200


def test_minors_and_bad_emails_are_refused(client, model):
    assert signup(client, "pas-un-mail").status_code == 422
    assert signup(client, "x@yopmail.com").status_code == 422
    assert client.post("/api/v1/access/start", json={"email": "a@b.fr", "is_adult": False}).status_code == 422
    signup(client)
    assert analyze(client, age="17").status_code == 422


def test_newsletter_needs_consent(client):
    signup(client)
    with access_store.get_engine().connect() as db:
        assert db.scalar(sa.select(access_store.leads.c.marketing_consent)) is False
    signup(client, marketing_consent=True)
    with access_store.get_engine().connect() as db:
        assert db.scalar(sa.select(access_store.leads.c.marketing_consent)) is True


def test_daily_cap(client, model, monkeypatch):
    monkeypatch.setattr(get_settings(), "max_analyses_per_day", 0)
    signup(client)
    assert analyze(client).json()["detail"] == "daily_limit"
    assert client.get("/api/v1/access/me").json()["remaining"]["analyses"] == 1


def test_signups_per_connection_are_limited(client):
    codes = [signup(client, f"u{i}@b.fr").status_code for i in range(11)]
    assert codes == [200] * 10 + [429]


def test_render_refuses_to_start_without_a_database():
    with pytest.raises(ValueError):
        Settings(render="true", database_url="sqlite:///x.db", _env_file=None)
