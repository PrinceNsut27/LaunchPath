"""Typed HTTP client for communicating with the LaunchPath FastAPI backend."""

from typing import Any

import httpx

from config import API_BASE_URL, REQUEST_TIMEOUT_SECONDS


class APIClientError(Exception):
    """Structured error returned by the LaunchPath FastAPI backend."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        code: str = "api_error",
        details: Any = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details


class LaunchPathClient:
    """Thin REST client keeping frontend cleanly separated from backend/DB."""

    def __init__(
        self,
        base_url: str = API_BASE_URL,
        token: str | None = None,
        timeout: float = REQUEST_TIMEOUT_SECONDS,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.transport = transport

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.base_url}{path}"
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                response = client.request(method, url, headers=self._headers(), **kwargs)
        except httpx.RequestError as exc:
            raise APIClientError(
                message="Could not reach the LaunchPath backend API. Is FastAPI running?",
                code="connection_error",
            ) from exc

        if response.status_code >= 400:
            self._raise_api_error(response)

        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    @staticmethod
    def _raise_api_error(response: httpx.Response) -> None:
        try:
            body = response.json()
        except ValueError:
            raise APIClientError(
                message=f"Unexpected server response ({response.status_code}).",
                status_code=response.status_code,
            )

        err = body.get("error", {}) if isinstance(body, dict) else {}
        message = err.get("message") or body.get("detail") or "Request failed."
        code = err.get("code", "api_error")
        details = err.get("details")
        raise APIClientError(
            message=str(message),
            status_code=response.status_code,
            code=str(code),
            details=details,
        )

    # ---- Health ----
    def health(self) -> dict[str, Any]:
        return self._request("GET", "/health")

    # ---- Auth ----
    def register(
        self,
        email: str,
        password: str,
        full_name: str,
        affiliation: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "email": email,
            "password": password,
            "full_name": full_name,
        }
        if affiliation and affiliation.strip():
            payload["affiliation"] = affiliation.strip()
        return self._request("POST", "/auth/register", json=payload)

    def login(self, email: str, password: str) -> dict[str, Any]:
        return self._request("POST", "/auth/login", json={"email": email, "password": password})

    def logout(self) -> dict[str, Any]:
        return self._request("POST", "/auth/logout")

    def get_me(self) -> dict[str, Any]:
        return self._request("GET", "/auth/me")

    # ---- Ventures ----
    def list_ventures(self, include_archived: bool = False) -> list[dict[str, Any]]:
        return self._request("GET", "/ventures", params={"include_archived": include_archived})

    def create_venture(
        self,
        name: str,
        one_liner: str,
        stage: str = "idea",
        industry: str | None = None,
        business_idea: str | None = None,
        initial_problem_hunch: str | None = None,
        target_segment_hunch: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "name": name,
            "one_liner": one_liner,
            "stage": stage,
        }
        if industry and industry.strip():
            payload["industry"] = industry.strip()
        if business_idea and business_idea.strip():
            payload["business_idea"] = business_idea.strip()
        if initial_problem_hunch and initial_problem_hunch.strip():
            payload["initial_problem_hunch"] = initial_problem_hunch.strip()
        if target_segment_hunch and target_segment_hunch.strip():
            payload["target_segment_hunch"] = target_segment_hunch.strip()
        return self._request("POST", "/ventures", json=payload)

    def create_demo_venture(self) -> dict[str, Any]:
        return self._request("POST", "/ventures/demo")

    def get_venture(self, venture_id: str) -> dict[str, Any]:
        return self._request("GET", f"/ventures/{venture_id}")

    def update_venture(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PATCH", f"/ventures/{venture_id}", json=payload)

    def delete_venture(self, venture_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}")

    # ---- Customer Discovery & Evidence Management ----
    def get_problem(self, venture_id: str) -> dict[str, Any] | None:
        return self._request("GET", f"/ventures/{venture_id}/discovery/problem")

    def upsert_problem(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/ventures/{venture_id}/discovery/problem", json=payload)

    def list_personas(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/discovery/personas")

    def create_persona(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/discovery/personas", json=payload)

    def delete_persona(self, venture_id: str, persona_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/discovery/personas/{persona_id}")

    def list_pain_points(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/discovery/pain-points")

    def create_pain_point(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/discovery/pain-points", json=payload)

    def update_pain_point(
        self, venture_id: str, pain_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request(
            "PATCH", f"/ventures/{venture_id}/discovery/pain-points/{pain_id}", json=payload
        )

    def delete_pain_point(self, venture_id: str, pain_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/discovery/pain-points/{pain_id}")

    def list_questions(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/discovery/questions")

    def create_question(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/discovery/questions", json=payload)

    def delete_question(self, venture_id: str, question_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/discovery/questions/{question_id}")

    def list_hypotheses(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/discovery/hypotheses")

    def create_hypothesis(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/discovery/hypotheses", json=payload)

    def update_hypothesis(
        self, venture_id: str, hypothesis_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request(
            "PATCH", f"/ventures/{venture_id}/discovery/hypotheses/{hypothesis_id}", json=payload
        )

    def delete_hypothesis(self, venture_id: str, hypothesis_id: str) -> dict[str, Any]:
        return self._request(
            "DELETE", f"/ventures/{venture_id}/discovery/hypotheses/{hypothesis_id}"
        )

    def list_interviews(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/discovery/interviews")

    def create_interview(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/discovery/interviews", json=payload)

    def delete_interview(self, venture_id: str, interview_id: str) -> dict[str, Any]:
        return self._request(
            "DELETE", f"/ventures/{venture_id}/discovery/interviews/{interview_id}"
        )

    def get_discovery_analytics(self, venture_id: str) -> dict[str, Any]:
        return self._request("GET", f"/ventures/{venture_id}/discovery/analytics")

    # ---- Market Research ----
    def get_industry_analysis(self, venture_id: str) -> dict[str, Any] | None:
        return self._request("GET", f"/ventures/{venture_id}/market/industry")

    def upsert_industry_analysis(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/ventures/{venture_id}/market/industry", json=payload)

    def list_market_segments(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/market/segments")

    def create_market_segment(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/market/segments", json=payload)

    def delete_market_segment(self, venture_id: str, segment_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/market/segments/{segment_id}")

    def list_competitors(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/market/competitors")

    def create_competitor(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/market/competitors", json=payload)

    def update_competitor(
        self, venture_id: str, competitor_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request(
            "PATCH", f"/ventures/{venture_id}/market/competitors/{competitor_id}", json=payload
        )

    def delete_competitor(self, venture_id: str, competitor_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/market/competitors/{competitor_id}")

    def get_market_sizing(self, venture_id: str) -> dict[str, Any] | None:
        return self._request("GET", f"/ventures/{venture_id}/market/sizing")

    def upsert_market_sizing(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/ventures/{venture_id}/market/sizing", json=payload)

    # ---- Business Model Canvas ----
    def list_canvas_items(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/canvas")

    def get_canvas_summary(self, venture_id: str) -> dict[str, Any]:
        return self._request("GET", f"/ventures/{venture_id}/canvas/summary")

    def create_canvas_item(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/canvas", json=payload)

    def update_canvas_item(
        self, venture_id: str, item_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request("PATCH", f"/ventures/{venture_id}/canvas/{item_id}", json=payload)

    def delete_canvas_item(self, venture_id: str, item_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/canvas/{item_id}")

    # ---- MVP Planner ----
    def get_mvp_definition(self, venture_id: str) -> dict[str, Any] | None:
        return self._request("GET", f"/ventures/{venture_id}/mvp/definition")

    def upsert_mvp_definition(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/ventures/{venture_id}/mvp/definition", json=payload)

    def list_mvp_features(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/mvp/features")

    def create_mvp_feature(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/mvp/features", json=payload)

    def update_mvp_feature(
        self, venture_id: str, feature_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request(
            "PATCH", f"/ventures/{venture_id}/mvp/features/{feature_id}", json=payload
        )

    def delete_mvp_feature(self, venture_id: str, feature_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/mvp/features/{feature_id}")

    def get_mvp_analysis(self, venture_id: str) -> dict[str, Any]:
        return self._request("GET", f"/ventures/{venture_id}/mvp/analysis")

    # ---- Go-To-Market & Acquisition Experiments ----
    def get_gtm_plan(self, venture_id: str) -> dict[str, Any] | None:
        return self._request("GET", f"/ventures/{venture_id}/gtm/plan")

    def upsert_gtm_plan(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/ventures/{venture_id}/gtm/plan", json=payload)

    def list_gtm_experiments(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/gtm/experiments")

    def create_gtm_experiment(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/gtm/experiments", json=payload)

    def update_gtm_experiment(
        self, venture_id: str, experiment_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request(
            "PATCH", f"/ventures/{venture_id}/gtm/experiments/{experiment_id}", json=payload
        )

    def delete_gtm_experiment(self, venture_id: str, experiment_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/gtm/experiments/{experiment_id}")

    def get_gtm_analytics(self, venture_id: str) -> dict[str, Any]:
        return self._request("GET", f"/ventures/{venture_id}/gtm/analytics")

    # ---- Financial Planning & Unit Economics ----
    def get_financials(self, venture_id: str) -> dict[str, Any] | None:
        return self._request("GET", f"/ventures/{venture_id}/financials")

    def upsert_financials(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/ventures/{venture_id}/financials", json=payload)

    def get_financial_model(self, venture_id: str) -> dict[str, Any] | None:
        return self._request("GET", f"/ventures/{venture_id}/financials/model")

    def simulate_financials(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/financials/simulate", json=payload)

    # ---- Incubation Management ----
    def list_milestones(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/incubation/milestones")

    def create_milestone(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/incubation/milestones", json=payload)

    def update_milestone(
        self, venture_id: str, milestone_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request(
            "PATCH", f"/ventures/{venture_id}/incubation/milestones/{milestone_id}", json=payload
        )

    def delete_milestone(self, venture_id: str, milestone_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/incubation/milestones/{milestone_id}")

    def list_tasks(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/incubation/tasks")

    def create_task(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/incubation/tasks", json=payload)

    def update_task(self, venture_id: str, task_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PATCH", f"/ventures/{venture_id}/incubation/tasks/{task_id}", json=payload)

    def delete_task(self, venture_id: str, task_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/incubation/tasks/{task_id}")

    def list_blockers(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/incubation/blockers")

    def create_blocker(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", f"/ventures/{venture_id}/incubation/blockers", json=payload)

    def update_blocker(
        self, venture_id: str, blocker_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request(
            "PATCH", f"/ventures/{venture_id}/incubation/blockers/{blocker_id}", json=payload
        )

    def delete_blocker(self, venture_id: str, blocker_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/ventures/{venture_id}/incubation/blockers/{blocker_id}")

    def list_mentor_feedback(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/incubation/mentor-feedback")

    def create_mentor_feedback(self, venture_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request(
            "POST", f"/ventures/{venture_id}/incubation/mentor-feedback", json=payload
        )

    def delete_mentor_feedback(self, venture_id: str, feedback_id: str) -> dict[str, Any]:
        return self._request(
            "DELETE", f"/ventures/{venture_id}/incubation/mentor-feedback/{feedback_id}"
        )

    def list_fundraising_checklist(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/incubation/fundraising-checklist")

    def update_fundraising_item(
        self, venture_id: str, item_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return self._request(
            "PATCH",
            f"/ventures/{venture_id}/incubation/fundraising-checklist/{item_id}",
            json=payload,
        )

    def export_venture_brief(self, venture_id: str) -> dict[str, Any]:
        return self._request("GET", f"/ventures/{venture_id}/incubation/brief")

    # ---- AI Venture Assistant ----
    def run_ai_assistant(
        self, venture_id: str, action: str, user_question: str | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"action": action}
        if user_question and user_question.strip():
            payload["user_question"] = user_question.strip()
        return self._request("POST", f"/ventures/{venture_id}/ai/assist", json=payload)

    def list_ai_logs(self, venture_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/ventures/{venture_id}/ai/logs")
