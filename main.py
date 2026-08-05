from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

from tracker_db import (
    init_db,
    add_application,
    update_status,
    get_application,
    list_applications,
    get_stats,
    delete_application,
)

# ----------------------------------------------------
# Initialize FastAPI
# ----------------------------------------------------
app = FastAPI(
    title="Job Application Tracker API",
    description="Backend API for Interview Tracker",
    version="1.0.0"
)

# Create database/table when server starts
init_db()


# ----------------------------------------------------
# Pydantic Models
# ----------------------------------------------------
class ApplicationCreate(BaseModel):
    company: str
    role: str
    notes: str = ""


class StatusUpdate(BaseModel):
    status: str


# ----------------------------------------------------
# Root Endpoint
# ----------------------------------------------------
@app.get("/")
def home():
    return {
        "message": "Job Application Tracker API is Running 🚀"
    }


# ----------------------------------------------------
# Add New Application
# ----------------------------------------------------
@app.post("/applications")
def create_application(application: ApplicationCreate):
    """
    Add a new job application.
    """

    return add_application(
        company=application.company,
        role=application.role,
        notes=application.notes,
    )


# ----------------------------------------------------
# Get All Applications
# ----------------------------------------------------
@app.get("/applications")
def get_all_applications(status: Optional[str] = None):
    """
    Get all applications.
    Optionally filter by status.
    """

    return list_applications(status_filter=status)


# ----------------------------------------------------
# Get Application by ID
# ----------------------------------------------------
@app.get("/applications/{application_id}")
def get_single_application(application_id: int):
    """
    Get one application using its ID.
    """

    return get_application(application_id)


# ----------------------------------------------------
# Update Application Status
# ----------------------------------------------------
@app.put("/applications/{application_id}")
def change_application_status(
    application_id: int,
    update: StatusUpdate,
):
    """
    Update application status.
    """

    return update_status(
        application_id,
        update.status
    )


# ----------------------------------------------------
# Delete Application
# ----------------------------------------------------
@app.delete("/applications/{application_id}")
def remove_application(application_id: int):
    """
    Delete an application.
    """

    return delete_application(application_id)


# ----------------------------------------------------
# Dashboard Statistics
# ----------------------------------------------------
@app.get("/stats")
def application_statistics():
    """
    Get application statistics.
    """

    return get_stats()
