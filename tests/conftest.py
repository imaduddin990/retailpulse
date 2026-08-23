"""Keep pure unit tests independent of a running PostgreSQL service."""
import os
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
