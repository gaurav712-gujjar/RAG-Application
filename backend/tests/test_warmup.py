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
