#!/usr/bin/env python
"""Diagnostic script to verify backend setup."""

import sys
import os

print("=" * 60)
print("BACKEND DIAGNOSTIC CHECK")
print("=" * 60)

# 1. Check env vars and config
print("\n[1] Checking configuration...")
try:
    from app.core.config import settings
    print(f"  ✓ DATABASE_URL: {settings.DATABASE_URL[:40]}...")
    print(f"  ✓ REDIS_URL: {settings.REDIS_URL}")
    print(f"  ✓ UPLOAD_DIR: {settings.UPLOAD_DIR}")
except Exception as e:
    print(f"  ✗ Config error: {e}")
    sys.exit(1)

# 2. Check database connectivity
print("\n[2] Checking PostgreSQL connection...")
try:
    from app.core.database import engine
    from sqlalchemy import text
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print(f"  ✓ PostgreSQL connected (version query: {result.scalar()})")
except Exception as e:
    print(f"  ✗ PostgreSQL error: {e}")
    print("    → Ensure: docker-compose up -d (for postgres:15)")
    print("    → Or check: psql -U postgres -h localhost -d docdb")

# 3. Check database tables
print("\n[3] Checking database tables...")
try:
    from app.core.database import SessionLocal, Base
    from app.models import document, job, result
    db = SessionLocal()
    try:
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"  ✓ Tables found: {tables}")
        for table in ["documents", "jobs", "results"]:
            if table in tables:
                print(f"    ✓ {table}")
            else:
                print(f"    ✗ {table} MISSING")
    finally:
        db.close()
except Exception as e:
    print(f"  ✗ Table check error: {e}")

# 4. Check Redis connectivity
print("\n[4] Checking Redis connection...")
try:
    from app.core.redis import redis_client
    redis_client.ping()
    print(f"  ✓ Redis connected")
except Exception as e:
    print(f"  ✗ Redis error: {e}")
    print("    → Ensure: docker-compose up -d (for redis:7)")

# 5. Check uploads directory
print("\n[5] Checking uploads directory...")
try:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    print(f"  ✓ Uploads directory ready: {os.path.abspath(settings.UPLOAD_DIR)}")
except Exception as e:
    print(f"  ✗ Directory error: {e}")

# 6. Check Celery
print("\n[6] Checking Celery...")
try:
    from celery_worker import celery
    print(f"  ✓ Celery initialized (broker: {celery.conf.get('broker_url', 'unknown')})")
except Exception as e:
    print(f"  ✗ Celery error: {e}")

print("\n" + "=" * 60)
print("Diagnostic check complete!")
print("=" * 60)
