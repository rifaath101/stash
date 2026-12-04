# Health endpoints. Called by infrastructure (Docker, Kubernetes, load balancers,
# uptime monitors), never by the frontend.

from fastapi import APIRouter, Response, status

from app import __version__

router = APIRouter(prefix="/health", tags=["health"])


# GET /health/ready
# Caller:   orchestrator / load balancer, every few seconds.
# Purpose:  "Can I send this instance traffic?" Checks dependencies (DB, Redis).
# Response: 200 if every check is ok, 503 if any is down.
# On 503:   traffic is paused until it recovers. The container is NOT restarted.
# Uses `response` to switch the status code to 503.

@router.get("/ready")
def ready(response: Response) -> dict:
    """Readiness: can the API serve requests right now?

    Checks the services the API depends on. A failure pauses traffic,
    it never restarts the container.
    """
    # Each check reports "ok" or "down". Postgres is added in step 5, Redis in step 7.
    checks: dict[str, str] = {}

    all_ok = all(result == "ok" for result in checks.values())
    if not all_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return {
        "status": "ok" if all_ok else "unavailable",
        "version": __version__,
        "checks": checks,
    }


# GET /health/live
# Caller:   orchestrator, every few seconds.
# Purpose:  "Is the process alive?" Answering at all is the check; nothing else is tested.
# Response: always 200 {"status": "ok"}.
# No reply: the container is restarted.
# No `response` param: the status never changes.

@router.get("/live")
def live() -> dict:

    return {
        "status": "ok" 
    }





