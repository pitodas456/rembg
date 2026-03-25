# Railway rembg Service

This is a Railway-ready processor service used by the backend at `POST /api/generate`.

## Endpoints

- `GET /health` - health check
- `POST /jobs` - accepts an async processing job and sends callback updates

## Environment Variables

- `PROCESSOR_API_KEY` (optional but recommended)

If set, the service requires `x-processor-api-key` on `POST /jobs`.

## Local Run

```bash
cd services/rembg
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Railway Deploy

1. Create a new Railway service from this folder: `services/rembg`.
2. Add env var: `PROCESSOR_API_KEY=<same secret used by backend>`.
3. Deploy and copy the service URL.
4. Set backend `RAILWAY_REMBG_URL` to the deployed URL.

## Notes

Current implementation is an async placeholder and returns the foreground URL as the result.
Replace `_process_job` in `app.py` with real `rembg` extraction + ffmpeg compositing.