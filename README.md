#!/usr/bin/env python
"""
Complete setup and startup guide for Document Processing Backend.
"""

print("""
╔════════════════════════════════════════════════════════════════╗
║     DOCUMENT PROCESSING BACKEND - COMPLETE SETUP GUIDE         ║
╚════════════════════════════════════════════════════════════════╝

SYSTEM SUPPORTS:
  ✓ PDF files (.pdf)
  ✓ Text files (.txt)
  ✓ Word documents (.docx)
  ✓ Excel spreadsheets (.xlsx, .xls)
  ✓ CSV files (.csv)
  ✓ JSON files (.json)
  ✓ And more...

WORKFLOW:
  User uploads file
      ↓
  Backend saves file info + job
      ↓
  Celery worker starts processing
      ↓
  Step 1 → parsing started
  Step 2 → parsing completed
  Step 3 → extraction started
  Step 4 → extraction completed
      ↓
  Result stored in DB (JSON)
      ↓
  User sees live progress (SSE stream)
      ↓
  User edits extracted data (optional)
      ↓
  User clicks "Finalize"
      ↓
  User downloads JSON / CSV export
      
════════════════════════════════════════════════════════════════

SETUP STEPS:

1. Install Python dependencies:
   ────────────────────────────
   pip install -r requirements.txt

2. Start Docker services (PostgreSQL + Redis):
   ────────────────────────────────────────
   In main DocumentProcessing folder:
   docker-compose up -d

3. Initialize database:
   ────────────────────
   cd backend
   python init_db.py

4. Run in 3 separate terminals:
   ──────────────────────────

   Terminal A (Celery Worker):
   python run_worker.py

   Terminal B (FastAPI Server):
   python -m uvicorn app.main:app --reload

   Terminal C (Optional - Run tests):
   python test_api.py

════════════════════════════════════════════════════════════════

API DOCUMENTATION:
  Open browser: http://127.0.0.1:8000/docs

QUICK START TEST:
  1. Go to http://127.0.0.1:8000/docs
  2. Expand "Upload" endpoint
  3. Click "Try it out"
  4. Select any file (PDF, TXT, DOCX, CSV, JSON, etc.)
  5. Click "Execute"
  6. Copy the job_id from response
  7. Use /jobs/{job_id} to check status
  8. Use /progress/{job_id} to watch live progress
  9. Use /documents/{document_id}/result to see extracted data
  10. Edit with PATCH /documents/{document_id}/result
  11. Finalize with POST /documents/{document_id}/finalize
  12. Export with GET /export/{document_id}?format=json|csv

════════════════════════════════════════════════════════════════

TROUBLESHOOTING:

❌ "ModuleNotFoundError: No module named..."
   → Run: pip install -r requirements.txt

❌ Redis connection error
   → Check: docker-compose up -d

❌ Database connection error
   → Verify PostgreSQL is running
   → Run: python init_db.py

❌ Celery tasks not registered
   → Restart worker: python run_worker.py

❌ File extraction not working
   → Check file format is supported
   → See console logs for extraction errors

════════════════════════════════════════════════════════════════

API ENDPOINTS SUMMARY:

FILE UPLOAD:
  POST /upload                           - Upload file
  GET /upload                            - Upload info

PROCESSING & PROGRESS:
  GET /jobs/{job_id}                     - Poll job status
  GET /progress/{job_id}                 - Real-time progress (SSE)

DOCUMENT MANAGEMENT:
  GET /documents                         - List all documents
  GET /documents/{document_id}           - Get document info

RESULTS & EDITING:
  GET /documents/{document_id}/result    - Get extracted result
  PATCH /documents/{document_id}/result  - Edit result
  POST /documents/{document_id}/finalize - Lock & finalize
  GET /export/{document_id}              - Export JSON/CSV

RETRY:
  POST /retry/{job_id}                   - Retry failed job

════════════════════════════════════════════════════════════════

VERSION: 1.0 (Stable)
LAST UPDATED: 2026-03-29

For help: Check http://127.0.0.1:8000/docs or /diagnose.py
""")
