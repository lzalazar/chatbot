import pytest

import app.main as main


@pytest.fixture(autouse=True)
def clean_state(monkeypatch):
    """Aísla cada test: sin API key (handler de comandos) y store limpio."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    main._handler = None
    main.store.reset()
    yield
    main._handler = None
    main.store.reset()
