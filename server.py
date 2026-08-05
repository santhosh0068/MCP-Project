
from mcp.server.fastmcp import FastMCP
from tracker_db import (
    init_db, add_application, update_status, get_application,
    list_applications, get_stats, delete_application, VALID_STATUSES
)

mcp = FastMCP("job-application-tracker")

# Ensure the database and table exist before the server starts handling requests
init_db()


@mcp.tool()
def track_new_application(company: str, role: str, notes: str = "") -> dict:
    """
    Log a new job application. Automatically sets status to 'applied'
    and records today's date. Use this when the user says something
    like 'I just applied to X for Y role.'
    """
    return add_application(company, role, notes)


@mcp.tool()
def update_application_status(application_id: int, new_status: str) -> dict:
    """
    Update the status of an existing application by its ID.
    Valid statuses: applied, screening, interview_scheduled, interviewed,
    offer, rejected, withdrawn.
    Use this when the user reports a change, e.g. 'I got an interview
    with Cognizant' or 'Accenture rejected me.'
    """
    return update_status(application_id, new_status)


@mcp.tool()
def get_application_by_id(application_id: int) -> dict:
    """Get full details of one specific application by its ID."""
    return get_application(application_id)


@mcp.tool()
def list_all_applications(status_filter: str = None) -> list:
    """
    List job applications, optionally filtered by status.
    Valid statuses to filter by: applied, screening, interview_scheduled,
    interviewed, offer, rejected, withdrawn.
    Use this when the user asks things like 'what applications do I
    have pending?' or 'show me everywhere I've interviewed.'
    """
    return list_applications(status_filter)


@mcp.tool()
def get_application_stats() -> dict:
    """
    Get a summary count of applications by status (e.g. how many are
    'applied' vs 'interview_scheduled' vs 'rejected'), plus a total count.
    Use this for questions like 'how many jobs have I applied to?' or
    'what's my application pipeline look like?'
    """
    return get_stats()


@mcp.tool()
def remove_application(application_id: int) -> dict:
    """Delete an application record entirely, e.g. if it was logged by mistake."""
    return delete_application(application_id)


if __name__ == "__main__":
    mcp.run()
