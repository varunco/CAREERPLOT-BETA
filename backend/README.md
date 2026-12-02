# Legacy backend import path

The active PrepPilot backend lives in the repository-level `app/` package. Start it from the repository root with:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Files under `src/backend/` remain as compatibility imports for older commands. They delegate to `app.main` and `app.core.database`; they do not define another API or database. Install dependencies from the repository-level `requirements.txt`.
