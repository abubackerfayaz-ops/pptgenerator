"""Facade over SQLite repository — keeps imports stable across the codebase."""

from typing import Any

from app.models.schemas import AgentStep, JobStatus, PresentationResponse, ResearchRequest
from app.services import repository

create_job = repository.create_job
update_job = repository.update_job
update_presentation = repository.update_presentation
get_job = repository.get_job
get_presentation = repository.get_presentation
list_presentations = repository.list_presentations
list_presentations_page = repository.list_presentations_page
delete_presentation = repository.delete_presentation
presentation_to_response = repository.presentation_to_response


def load_persisted() -> None:
    """Initialize DB and migrate legacy JSON store if present."""
    from app.db.session import init_db

    init_db()
    migrated = repository.migrate_json_store_if_needed()
    if migrated:
        import logging

        logging.getLogger(__name__).info("Migrated %s jobs from JSON store to SQLite", migrated)
