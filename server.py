from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException

from icon_service import IconService, IconServiceError


app = FastAPI(title="Local OCI Icon Server")

try:
    icon_service = IconService()
except IconServiceError as exc:
    icon_service = None
    startup_error = str(exc)
else:
    startup_error = None


@app.get("/list_oci_icons")
def list_oci_icons(query: Optional[str] = None):
    try:
        if startup_error:
            raise IconServiceError(startup_error)
        return icon_service.list_oci_icons(query=query)
    except IconServiceError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
