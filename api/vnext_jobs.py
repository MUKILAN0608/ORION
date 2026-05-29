"""In-process background jobs for long-running vNext pipelines."""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, Literal, Optional

from api.schemas import VNextRunRequest, VNextRunResponse
from api.vnext_runner import execute_vnext_run

log = logging.getLogger("orion.api.jobs")

JobStatus = Literal["queued", "running", "completed", "failed"]


@dataclass
class VNextJob:
    job_id: str
    topic: str
    status: JobStatus = "queued"
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    finished_at: Optional[float] = None
    response: Optional[VNextRunResponse] = None
    error: Optional[str] = None
    progress_hint: str = "queued"


class VNextJobStore:
    def __init__(self) -> None:
        self._jobs: Dict[str, VNextJob] = {}
        self._lock = asyncio.Lock()

    async def create(self, body: VNextRunRequest) -> VNextJob:
        job_id = f"vnext-{uuid.uuid4().hex[:16]}"
        job = VNextJob(job_id=job_id, topic=(body.topic or "").strip())
        async with self._lock:
            self._jobs[job_id] = job
        asyncio.create_task(self._run_job(job_id, body))
        return job

    async def get(self, job_id: str) -> Optional[VNextJob]:
        async with self._lock:
            return self._jobs.get(job_id)

    async def _run_job(self, job_id: str, body: VNextRunRequest) -> None:
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.status = "running"
            job.started_at = time.time()
            job.progress_hint = "pipeline_running"

        try:
            response = await execute_vnext_run(body)
            async with self._lock:
                job = self._jobs.get(job_id)
                if not job:
                    return
                job.response = response
                job.finished_at = time.time()
                result = response.result or {}
                report = str(
                    result.get("final_report")
                    or result.get("research_proposal_markdown")
                    or ""
                ).strip()
                if response.status == "ok" and report:
                    job.status = "completed"
                    job.progress_hint = "completed"
                elif response.status == "ok" and response.result:
                    job.status = "completed"
                    job.progress_hint = "completed"
                else:
                    job.status = "failed"
                    job.error = response.error or "Pipeline returned no result."
                    job.progress_hint = "failed"
        except Exception as exc:
            log.exception("vnext job %s crashed: %s", job_id, exc)
            async with self._lock:
                job = self._jobs.get(job_id)
                if not job:
                    return
                job.status = "failed"
                job.error = str(exc)
                job.finished_at = time.time()
                job.progress_hint = "failed"


JOB_STORE = VNextJobStore()
