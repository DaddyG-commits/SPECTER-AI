"""
SPECTER AI — Engagement Orchestrator
====================================

Coordinates registered assessment stages for an
attack or engagement.

Responsibilities:
    - Scan Target 
    - Initiate Attack
    - Strategize and Improvise
    - Stage coordination
    - Error handling
    - Results aggregation
    - Audit logging

This module should generate and execute arbitrary shell commands
or automatically chain exploitation modules.
"""

from __future__ import annotations

import logging
import time
import uuid

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable

from specter.assessment import inspect_headers
from specter.approvals import require_authorization
from specter.scope import validate_target
from specter.audit import record_event


logger = logging.getLogger("specter.orchestrator")


# =========================================================
# CONSTANTS
# =========================================================

WORKFLOW_STAGES = (
    "asset_context",
    "security_assessment",
    "attack_phase",
    "results_analysis",
    "evidence_processing",
)


# =========================================================
# DATA STRUCTURES
# =========================================================

@dataclass
class StageResult:

    stage: str

    status: str

    started_at: str

    completed_at: str

    duration_seconds: float

    findings: list = field(default_factory=list)

    summary: dict = field(default_factory=dict)

    error: str | None = None


@dataclass
class EngagementRun:

    run_id: str

    engagement_id: str

    target: str

    status: str

    started_at: str

    completed_at: str | None = None

    stages: list = field(default_factory=list)

    metadata: dict = field(default_factory=dict)


# =========================================================
# HELPERS
# =========================================================

def utc_now():

    return datetime.now(
        timezone.utc
    ).isoformat()


def make_run_id():

    return str(
        uuid.uuid4()
    )


# =========================================================
# STAGE REGISTRY
# =========================================================

class StageRegistry:

    def __init__(self):

        self._stages = {}

    def register(
        self,
        name: str,
        function: Callable
    ):

        if name not in WORKFLOW_STAGES:

            raise ValueError(
                f"Unsupported workflow stage: {name}"
            )

        if not callable(function):

            raise TypeError(
                "Stage function must be callable."
            )

        if name in self._stages:

            raise ValueError(
                f"Stage already registered: {name}"
            )

        self._stages[name] = function

    def get(self, name):

        return self._stages.get(name)

    def registered(self):

        return list(
            self._stages.keys()
        )


# =========================================================
# ORCHESTRATOR
# =========================================================

class SpecterOrchestrator:

    def __init__(
        self,
        registry: StageRegistry
    ):

        self.registry = registry

    # -----------------------------------------------------
    # VALIDATION
    # -----------------------------------------------------

    def validate_engagement(
        self,
        engagement_id,
        target
    ):

        engagement = require_authorization(
            engagement_id
        )

        validate_target(
            target,
            engagement
        )

        record_event(
            "engagement_validation_passed",
            engagement_id,
            {
                "target": target
            }
        )

        return engagement

    # -----------------------------------------------------
    # STAGE EXECUTION
    # -----------------------------------------------------

    def execute_stage(
        self,
        stage_name,
        engagement_id,
        target,
        context
    ):

        function = self.registry.get(
            stage_name
        )

        started = utc_now()

        clock_start = time.monotonic()

        if function is None:

            return StageResult(
                stage=stage_name,
                status="skipped",
                started_at=started,
                completed_at=utc_now(),
                duration_seconds=0,
                summary={
                    "reason": (
                        "No module registered "
                        "for this stage."
                    )
                }
            )

        record_event(
            "stage_started",
            engagement_id,
            {
                "stage": stage_name,
                "target": target
            }
        )

        try:

            # Revalidate authorization and scope
            # immediately before the stage.

            engagement = require_authorization(
                engagement_id
            )

            validate_target(
                target,
                engagement
            )

            result = function(
                engagement_id=engagement_id,
                target=target,
                context=context
            )

            duration = round(
                time.monotonic() - clock_start,
                3
            )

            normalized = self.normalize_result(
                result
            )

            record_event(
                "stage_completed",
                engagement_id,
                {
                    "stage": stage_name,
                    "target": target,
                    "duration_seconds": duration
                }
            )

            return StageResult(
                stage=stage_name,
                status="completed",
                started_at=started,
                completed_at=utc_now(),
                duration_seconds=duration,
                findings=normalized["findings"],
                summary=normalized["summary"]
            )

        except Exception as error:

            duration = round(
                time.monotonic() - clock_start,
                3
            )

            logger.exception(
                "Stage failure: %s",
                stage_name
            )

            record_event(
                "stage_failed",
                engagement_id,
                {
                    "stage": stage_name,
                    "target": target,
                    "error": str(error)
                }
            )

            return StageResult(
                stage=stage_name,
                status="failed",
                started_at=started,
                completed_at=utc_now(),
                duration_seconds=duration,
                error=str(error)
            )

    # -----------------------------------------------------
    # RESULT NORMALIZATION
    # -----------------------------------------------------

    @staticmethod
    def normalize_result(result):

        if result is None:

            return {
                "findings": [],
                "summary": {}
            }

        if isinstance(result, dict):

            return {
                "findings": result.get(
                    "findings", []
                ),

                "summary": result.get(
                    "summary", result
                )
            }

        if isinstance(result, list):

            return {
                "findings": result,
                "summary": {
                    "items_returned": len(result)
                }
            }

        return {
            "findings": [],
            "summary": {
                "output": str(result)
            }
        }

    # -----------------------------------------------------
    # WORKFLOW
    # -----------------------------------------------------

    def run(
        self,
        engagement_id,
        target,
        selected_stages=None
    ):

        run = EngagementRun(
            run_id=make_run_id(),
            engagement_id=engagement_id,
            target=target,
            status="initializing",
            started_at=utc_now()
        )

        record_event(
            "workflow_initialized",
            engagement_id,
            {
                "run_id": run.run_id,
                "target": target
            }
        )

        try:

            # Initial engagement validation.

            self.validate_engagement(
                engagement_id,
                target
            )

            run.status = "running"

            context = {
                "run_id": run.run_id,
                "engagement_id": engagement_id,
                "target": target,
                "previous_stages": [],
                "metadata": {}
            }

            stages = (
                selected_stages
                if selected_stages
                else list(WORKFLOW_STAGES)
            )

            # Reject unsupported stage names.

            invalid = [
                name
                for name in stages
                if name not in WORKFLOW_STAGES
            ]

            if invalid:

                raise ValueError(
                    f"Invalid stages: {invalid}"
                )

            # ------------------------------------------------
            # COORDINATION LOOP
            # ------------------------------------------------

            for stage_name in stages:

                # Authorization is rechecked between stages.

                self.validate_engagement(
                    engagement_id,
                    target
                )

                stage_result = (
                    self.execute_stage(
                        stage_name=stage_name,
                        engagement_id=engagement_id,
                        target=target,
                        context=context
                    )
                )

                run.stages.append(
                    stage_result
                )

                context[
                    "previous_stages"
                ].append(
                    stage_result
                )

                # Stop when a stage fails.

                if stage_result.status == "failed":

                    run.status = "failed"

                    record_event(
                        "workflow_stopped",
                        engagement_id,
                        {
                            "run_id": run.run_id,
                            "failed_stage": stage_name
                        }
                    )

                    break

            else:

                run.status = "completed"

        except Exception as error:

            run.status = "failed"

            run.metadata[
                "error"
            ] = str(error)

            record_event(
                "workflow_failed",
                engagement_id,
                {
                    "run_id": run.run_id,
                    "error": str(error)
                }
            )

        finally:

            run.completed_at = utc_now()

            record_event(
                "workflow_finished",
                engagement_id,
                {
                    "run_id": run.run_id,
                    "status": run.status
                }
            )

        return run

# =========================================================
# DASHBOARD INTEGRATION
# =========================================================

def coordinate_header_assessment(
    engagement_id,
    target
):
    """
    Coordinate the dashboard's HTTP header assessment
    through the SPECTER orchestration layer.
    """

    registry = StageRegistry()

    def header_assessment_stage(
        engagement_id,
        target,
        context
    ):
        result = inspect_headers(
            engagement_id=engagement_id,
            url=target
        )

        return {
            "findings": result.get("headers", []),
            "summary": {
                "target": result.get("target"),
                "http_status": result.get("http_status"),
                "redirect": result.get("redirect"),
                "assessment": result.get("assessment")
            }
        }

    registry.register(
        "security_assessment",
        header_assessment_stage
    )

    orchestrator = SpecterOrchestrator(
        registry=registry
    )

    run = orchestrator.run(
        engagement_id=engagement_id,
        target=target,
        selected_stages=[
            "security_assessment"
        ]
    )

    return run_to_dict(run)
    
# =========================================================
# SERIALIZATION
# =========================================================

def run_to_dict(run):

    return {

        "run_id": run.run_id,

        "engagement_id": run.engagement_id,

        "target": run.target,

        "status": run.status,

        "started_at": run.started_at,

        "completed_at": run.completed_at,

        "metadata": run.metadata,

        "stages": [

            {
                "stage": stage.stage,

                "status": stage.status,

                "started_at": stage.started_at,

                "completed_at": stage.completed_at,

                "duration_seconds": (
                    stage.duration_seconds
                ),

                "findings": stage.findings,

                "summary": stage.summary,

                "error": stage.error
            }

            for stage in run.stages

        ]

    }
