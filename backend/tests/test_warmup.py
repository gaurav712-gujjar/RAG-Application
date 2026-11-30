async def test_warmup_is_public_and_cheap(ctx):
    r = await ctx.get("/warmup")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


async def test_warmup_survives_a_database_error(ctx, monkeypatch):
    import app.main as main

    class Broken:
        async def __aenter__(self):
            raise RuntimeError("db asleep")

        async def __aexit__(self, *a):
            return False

    monkeypatch.setattr(main, "SessionLocal", lambda: Broken())
    assert (await ctx.get("/warmup")).status_code == 200  # never blocks the sign-in page


async def test_warmup_does_not_use_up_login_attempts(ctx, monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "rate_limit_auth_per_min", 3)  # tests normally allow 1000
    for _ in range(10):  # more than the login limit, fewer than the warm-up limit
        assert (await ctx.get("/warmup")).status_code == 200
    r = await ctx.post("/auth/login", json={"email": "nobody@example.com", "password": "password123"})
    assert r.status_code == 401  # wrong credentials, but not 429 "too many attempts"
