import os
import threading
from typing import Any, Dict, Optional

import requests
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field


class JobRequest(BaseModel):
    jobId: str = Field(..., min_length=1)
    videoId: str = Field(..., min_length=1)
    foregroundUrl: str = Field(..., min_length=1)
    backgroundUrl: str = Field(..., min_length=1)
    callbackUrl: str = Field(..., min_length=1)
    callbackAuth: Optional[str] = None


app = FastAPI(title='transition-rembg-service', version='0.1.0')


def _verify_api_key(api_key: Optional[str]) -> None:
    expected = os.getenv('PROCESSOR_API_KEY', '').strip()
    if not expected:
        return

    if not api_key or api_key != expected:
        raise HTTPException(status_code=401, detail='Invalid x-processor-api-key')


def _send_callback(url: str, payload: Dict[str, Any], callback_auth: Optional[str]) -> None:
    headers = {'Content-Type': 'application/json'}
    if callback_auth:
        headers['x-processor-api-key'] = callback_auth

    requests.post(url, json=payload, headers=headers, timeout=30)


def _process_job(job: JobRequest) -> None:
    # MVP processor: acknowledges processing and returns foreground URL as placeholder result.
    # Replace this with true rembg + ffmpeg composition pipeline.
    try:
        _send_callback(
            job.callbackUrl,
            {
                'jobId': job.jobId,
                'status': 'processing',
                'progress': 35,
                'message': 'Foreground extraction in progress',
            },
            job.callbackAuth,
        )

        _send_callback(
            job.callbackUrl,
            {
                'jobId': job.jobId,
                'status': 'processing',
                'progress': 75,
                'message': 'Compositing output video',
            },
            job.callbackAuth,
        )

        _send_callback(
            job.callbackUrl,
            {
                'jobId': job.jobId,
                'status': 'complete',
                'progress': 100,
                'message': 'Processing complete',
                'resultUrl': job.foregroundUrl,
            },
            job.callbackAuth,
        )
    except Exception as exc:
        _send_callback(
            job.callbackUrl,
            {
                'jobId': job.jobId,
                'status': 'failed',
                'progress': 100,
                'message': 'Processor failed',
                'error': str(exc),
            },
            job.callbackAuth,
        )


@app.get('/health')
def health() -> Dict[str, Any]:
    return {'ok': True, 'service': 'rembg', 'version': '0.1.0'}


@app.post('/jobs')
def create_job(job: JobRequest, x_processor_api_key: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    _verify_api_key(x_processor_api_key)

    worker = threading.Thread(target=_process_job, args=(job,), daemon=True)
    worker.start()

    return {'ok': True, 'railwayJobId': job.jobId, 'status': 'accepted'}
