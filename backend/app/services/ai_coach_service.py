"""Guardrailed, Privacy-Sanitized AI Venture Assistant Service (10 Structured Actions)."""

import json
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.config import get_settings
from app.exceptions import AppError
from app.models.enums import EvidenceStatus
from app.models.incubation import AICoachLog
from app.models.venture import Venture
from app.schemas.ai_coach import AIAssistantAction, AIAssistantRequest, AIAssistantResponse
from app.services.financial_service import model_from_record
from app.services.gtm_service import compute_gtm_analytics
from app.services.mvp_service import compute_mvp_analysis

AI_DISCLAIMER = (
    "AI Coach Suggestion (`ai_suggestion`): Advisory guidance only—never customer evidence or "
    "verified market fact. Validate recommendations with real users."
)

SYSTEM_PROMPT = (
    "You are LaunchPath's Socratic Venture Coach for student founders. "
    "STRICT RULES: "
    "(1) Never invent customer quotes, interview counts, conversion numbers, or market statistics. "
    "(2) Clearly separate verified facts from unvalidated assumptions. "
    "(3) Reference only the sanitized venture context provided. "
    "(4) If critical information is missing, explicitly list it under missing_information and ask for it. "
    "(5) Return valid JSON with keys: summary, facts_referenced, assumptions_flagged, "
    "missing_information, recommendations, reasoning."
)


def build_sanitized_venture_context(venture: Venture) -> dict[str, Any]:
    """Build a privacy-sanitized snapshot of the venture (strips user email/PII, uses aliases only)."""
    ps = venture.problem_statement
    unvalidated = {EvidenceStatus.ASSUMPTION, EvidenceStatus.UNVERIFIED}

    interviews_summary = [
        {
            "alias": i.interviewee_alias,
            "segment": i.segment_label,
            "pain_severity": i.pain_severity,
            "category": i.feedback_category.value,
            "tags": i.recurring_problem_tags or [],
            "takeaways": i.key_takeaways[:300],
            "quotes": (i.direct_quotes or [])[:2] if i.quote_consent else [],
            "evidence_source": i.evidence_source.value,
        }
        for i in venture.interviews[:15]
    ]

    mvp_analysis = compute_mvp_analysis(venture)
    gtm_analytics = compute_gtm_analytics(venture)
    fin_summary = None
    if venture.financial_assumption is not None:
        fin_model = model_from_record(venture.financial_assumption)
        b = fin_model.base
        fin_summary = {
            "arpu": b.arpu_monthly,
            "cac": b.cac,
            "ltv": b.ltv,
            "ltv_cac_ratio": b.ltv_cac_ratio,
            "gross_margin_pct": b.gross_margin_pct,
            "monthly_burn": b.month_1_net_burn,
            "runway_months": b.cash_runway_months,
            "sources": fin_model.assumptions_evidence_summary,
        }

    return {
        "venture_name": venture.name,
        "one_liner": venture.one_liner,
        "industry": venture.industry,
        "business_idea": venture.business_idea,
        "stage": venture.stage.value,
        "is_synthetic_demo": venture.is_synthetic_demo,
        "problem_statement": (
            {
                "description": ps.problem_description,
                "segment": ps.affected_segment,
                "evidence_status": ps.evidence_status.value,
                "evidence_source": ps.evidence_source.value,
            }
            if ps
            else None
        ),
        "personas_count": len(venture.personas),
        "pain_points": [
            {
                "title": pp.title,
                "severity": pp.severity_score,
                "evidence_status": pp.evidence_status.value,
            }
            for pp in venture.pain_points[:10]
        ],
        "interviews_count": len(venture.interviews),
        "interviews": interviews_summary,
        "hypotheses": [
            {
                "statement": h.statement,
                "status": h.status.value,
                "evidence_status": h.evidence_status.value,
            }
            for h in venture.hypotheses[:12]
        ],
        "competitors": [
            {
                "name": c.name,
                "type": c.competitor_type.value,
                "pricing": c.pricing_model,
                "differentiation": c.differentiation,
            }
            for c in venture.competitors[:10]
        ],
        "market_sizing": (
            {
                "tam_usd": float(venture.market_sizing.tam_usd),
                "sam_usd": float(venture.market_sizing.sam_usd),
                "som_usd": float(venture.market_sizing.som_usd),
                "evidence_status": venture.market_sizing.evidence_status.value,
            }
            if venture.market_sizing
            else None
        ),
        "canvas_blocks_filled": len({c.block.value for c in venture.canvas_items}),
        "canvas_unvalidated_count": sum(
            1 for c in venture.canvas_items if c.evidence_status in unvalidated
        ),
        "mvp_summary": {
            "total_features": mvp_analysis.total_features,
            "must_count": mvp_analysis.must_count,
            "completion_pct": mvp_analysis.completion_pct,
            "scope_warnings": mvp_analysis.scope_warnings,
        },
        "gtm_summary": {
            "has_plan": venture.gtm_plan is not None,
            "beachhead": venture.gtm_plan.beachhead_segment if venture.gtm_plan else None,
            "has_measured_results": gtm_analytics.has_measured_results,
            "funnel_totals": gtm_analytics.funnel_totals,
        },
        "financial_projection": fin_summary,
    }


def _generate_grounded_structured_coaching(
    action: AIAssistantAction, ctx: dict[str, Any], user_question: str | None
) -> dict[str, Any]:
    """Deterministic, zero-hallucination structured coaching grounded strictly in saved context."""
    facts: list[str] = []
    assumptions: list[str] = []
    missing: list[str] = []
    recs: list[str] = []

    if ctx["is_synthetic_demo"]:
        assumptions.append("Workspace is a synthetic demonstration (`synthetic_sample`); no real customer evidence exists.")

    ps = ctx["problem_statement"]
    if ps:
        if ps["evidence_status"] in ("verified", "partially_validated"):
            facts.append(f"Problem statement ({ps['evidence_status']}): {ps['description']}")
        else:
            assumptions.append(f"Unvalidated problem statement ({ps['evidence_status']}): {ps['description']}")
    else:
        missing.append("No problem statement defined yet in Stage 1 (Discovery).")

    if ctx["interviews_count"] > 0:
        facts.append(f"{ctx['interviews_count']} customer interview(s) logged.")
    else:
        missing.append("0 customer interviews logged—talk to at least 5 target users before building.")

    if action == AIAssistantAction.EVALUATE_IDEA:
        summary = f"Idea Evaluation for {ctx['venture_name']} ({ctx['stage']} stage)."
        if not ctx["business_idea"]:
            missing.append("Detailed business idea description is missing.")
        if ctx["interviews_count"] < 5:
            recs.append("Validate whether target users experience this pain weekly by running 5+ Mom-Test interviews.")
        if len(ctx["competitors"]) < 3:
            missing.append("Fewer than 3 competitors/workarounds mapped.")
            recs.append("Map status-quo workarounds (e.g., spreadsheets, chat threads) to verify switching motivation.")
        recs.append("Narrow your initial target segment to a single reachable campus or community beachhead.")
        reasoning = "Early ideas fail most often from weak problem urgency rather than technical execution; grounding the idea in logged interviews and real alternatives reduces risk."

    elif action == AIAssistantAction.IMPROVE_PROBLEM:
        summary = "Problem Statement Diagnostic."
        if ps:
            recs.append("Specify measurable frequency and cost of the current workaround (time or money lost).")
            recs.append("Ensure the problem statement describes the customer's pain without embedding your solution.")
        else:
            recs.append("Draft a 2-sentence problem statement naming the exact user, trigger event, and current workaround.")
        reasoning = "Specific, observable problems make customer interviews and MVP scoping far sharper."

    elif action == AIAssistantAction.INTERVIEW_QUESTIONS:
        summary = "Non-Leading (Mom-Test) Customer Interview Guide."
        segment = ps["segment"] if ps else "your target customer"
        recs = [
            f"1. Walk me through the last time you dealt with this workflow as {segment}.",
            "2. What was the hardest or most frustrating part of that experience?",
            "3. What tools, spreadsheets, or workarounds are you using today to handle it?",
            "4. Have you tried looking for a better solution? If not, why not?",
            "5. How much time or money did this issue cost you in the past month?",
        ]
        reasoning = "Questions anchored in past behavior avoid polite compliments and reveal whether the pain is worth solving."

    elif action == AIAssistantAction.ANALYZE_FEEDBACK:
        summary = f"Recorded Customer Feedback Synthesis ({ctx['interviews_count']} interviews)."
        if ctx["interviews_count"] == 0:
            recs.append("Record at least 3-5 real customer interviews before synthesizing patterns.")
        else:
            if ctx["interviews_count"] < 5:
                assumptions.append("Sample size is under 5 interviews—treat patterns as directional only.")
            for iv in ctx["interviews"][:5]:
                facts.append(f"{iv['alias']} ({iv['segment']}, pain {iv['pain_severity']}/5): {iv['takeaways']}")
            recs.append("Tag recurring pains consistently across interviews and link supporting/contradicting quotes to hypotheses.")
        reasoning = "Synthesis strictly reflects logged interview records without extrapolating unrecorded feedback."

    elif action == AIAssistantAction.WEAK_ASSUMPTIONS:
        summary = "Audit of Weak & Unvalidated Assumptions."
        for h in ctx["hypotheses"]:
            if h["evidence_status"] in ("assumption", "unverified"):
                assumptions.append(f"Hypothesis ({h['evidence_status']}): {h['statement']}")
        if ctx["canvas_unvalidated_count"] > 0:
            assumptions.append(f"{ctx['canvas_unvalidated_count']} Business Model Canvas entries remain unvalidated.")
        if ctx["market_sizing"] and ctx["market_sizing"]["evidence_status"] in ("assumption", "unverified"):
            assumptions.append("Bottom-up TAM/SAM/SOM sizing relies on unvalidated assumptions.")
        recs.append("Rank your riskiest assumption (desirability before feasibility) and design a 1-week test.")
        reasoning = "Exposing unvalidated assumptions early prevents building on untested beliefs."

    elif action == AIAssistantAction.COMPETITOR_POSITIONING:
        summary = f"Competitor Positioning Review ({len(ctx['competitors'])} mapped)."
        if not ctx["competitors"]:
            missing.append("No direct, indirect, or workaround competitors logged yet.")
            recs.append("Add at least 3 alternatives—including 'doing nothing' or manual spreadsheets.")
        else:
            for c in ctx["competitors"][:5]:
                facts.append(f"Competitor {c['name']} ({c['type']}): pricing={c['pricing'] or 'unknown'}.")
            recs.append("Clarify one concrete switching advantage over the customer's current workaround.")
        reasoning = "Real differentiation is measured against what users actually do today, not hypothetical competitors."

    elif action == AIAssistantAction.IMPROVE_BUSINESS_MODEL:
        summary = f"Business Model Canvas Review ({ctx['canvas_blocks_filled']}/9 blocks filled)."
        if ctx["canvas_blocks_filled"] < 9:
            missing.append(f"{9 - ctx['canvas_blocks_filled']} canvas block(s) are still empty.")
        recs.append("Verify that your Revenue Streams match the target segment's documented willingness to pay.")
        recs.append("Validate your primary acquisition Channels before investing in secondary partnerships.")
        reasoning = "A coherent business model aligns customer pain, value delivery, channel reach, and unit economics."

    elif action == AIAssistantAction.PRIORITIZE_MVP:
        mvp = ctx["mvp_summary"]
        summary = f"MVP Scope & Prioritization Review ({mvp['total_features']} features, {mvp['must_count']} Must-Have)."
        if mvp["total_features"] == 0:
            missing.append("No MVP features logged yet.")
            recs.append("Add 3-5 candidate features and score each on User Value, Learning Value, and Build Effort.")
        else:
            for w in mvp["scope_warnings"]:
                assumptions.append(w)
            recs.append("Build Quick-Win features first and defer Low-Impact / High-Effort items.")
        reasoning = "The goal of v0.1 is maximum validated learning per unit of engineering effort."

    elif action == AIAssistantAction.GTM_STRATEGY:
        gtm = ctx["gtm_summary"]
        summary = "Go-To-Market & First-Customer Strategy Review."
        if not gtm["has_plan"]:
            missing.append("No Go-To-Market plan saved yet.")
            recs.append("Define one narrow beachhead segment and a single repeatable outreach or campus channel.")
        if not gtm["has_measured_results"]:
            missing.append("No actual acquisition experiment metrics recorded yet.")
            recs.append("Run a 7-day acquisition test (e.g., landing page or direct outreach) and log real funnel numbers.")
        else:
            facts.append(f"Observed funnel leads={gtm['funnel_totals']['leads']}, conversions={gtm['funnel_totals']['conversion']}.")
            recs.append("Double down on the highest-converting channel and investigate the biggest funnel drop-off.")
        reasoning = "First-customer acquisition works best through focused, measurable experiments in one channel at a time."

    else:  # UNIT_ECONOMICS
        fin = ctx["financial_projection"]
        summary = "Unit Economics & Financial Health Review (Hypothetical Projections)."
        if not fin:
            missing.append("No financial assumptions saved in Stage 6 (Unit Economics).")
            recs.append("Enter editable ARPU, COGS, CAC, churn, and monthly burn assumptions to test viability.")
        else:
            assumptions.append("All financial figures are hypothetical projections based on founder assumptions.")
            facts.append(
                f"Modeled ARPU=${fin['arpu']}, CAC=${fin['cac']}, LTV=${fin['ltv']}, "
                f"LTV:CAC={fin['ltv_cac_ratio']}, Gross Margin={fin['gross_margin_pct']}%."
            )
            if fin["ltv_cac_ratio"] is not None and fin["ltv_cac_ratio"] < 3.0:
                recs.append("Modeled LTV:CAC is below 3.0x—test higher pricing, lower-cost organic channels, or retention improvements.")
            if fin["runway_months"] is not None and fin["runway_months"] < 6.0:
                recs.append(f"Projected runway is {fin['runway_months']} months—reduce fixed burn or validate revenue faster.")
            recs.append("Replace assumed CAC and ARPU with real measurements from your GTM experiments.")
        reasoning = "Healthy early-stage unit economics require positive contribution margin and a credible path to LTV:CAC >= 3x."

    if user_question:
        reasoning += f" Addressed founder's specific question: '{user_question.strip()[:200]}'."

    return {
        "summary": summary,
        "facts_referenced": facts,
        "assumptions_flagged": assumptions,
        "missing_information": missing,
        "recommendations": recs,
        "reasoning": reasoning,
    }


def _call_external_llm(
    provider: str, api_key: str, model_name: str, user_prompt: str
) -> tuple[dict[str, Any], int | None]:
    """Call OpenAI-compatible or Gemini REST API with strict timeout & failure handling."""
    if not api_key:
        raise AppError(
            message=f"LLM provider '{provider}' is configured without an API key.",
            code="llm_configuration_error",
            status_code=503,
        )

    try:
        if provider == "openai":
            resp = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "model": model_name or "gpt-4o-mini",
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.2,
                },
                timeout=25.0,
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            tokens = data.get("usage", {}).get("total_tokens")
            return json.loads(content), tokens

        if provider == "gemini":
            chosen_model = model_name or "gemini-2.0-flash"
            resp = httpx.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{chosen_model}:generateContent",
                params={"key": api_key},
                json={
                    "contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{user_prompt}"}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2},
                },
                timeout=25.0,
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["candidates"][0]["content"]["parts"][0]["text"]
            tokens = data.get("usageMetadata", {}).get("totalTokenCount")
            return json.loads(content), tokens

        raise AppError(
            message=f"Unsupported LLM provider '{provider}'. Use 'mock', 'openai', or 'gemini'.",
            code="llm_configuration_error",
            status_code=400,
        )
    except AppError:
        raise
    except (httpx.TimeoutException, httpx.RequestError) as exc:
        raise AppError(
            message="AI service is temporarily unreachable. Please try again shortly.",
            code="llm_unavailable",
            status_code=503,
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise AppError(
            message=f"External AI provider returned an error (HTTP {exc.response.status_code}).",
            code="llm_provider_error",
            status_code=502,
        ) from exc
    except (ValueError, KeyError, IndexError) as exc:
        raise AppError(
            message="AI provider returned an unreadable response format.",
            code="llm_invalid_response",
            status_code=502,
        ) from exc


def run_ai_assistant(
    db: Session, venture: Venture, payload: AIAssistantRequest
) -> AIAssistantResponse:
    """Execute one of the 10 structured AI Venture Assistant actions and log the interaction."""
    settings = get_settings()
    provider = (settings.llm_provider or "mock").strip().lower()
    model_name = settings.llm_model or ("launchpath-grounded-coach-v1" if provider == "mock" else "default")

    sanitized_ctx = build_sanitized_venture_context(venture)
    prompt_payload = json.dumps(
        {
            "action": payload.action.value,
            "user_question": payload.user_question,
            "venture_context": sanitized_ctx,
        },
        ensure_ascii=False,
    )

    tokens_used: int | None = None
    if provider == "mock":
        result = _generate_grounded_structured_coaching(
            payload.action, sanitized_ctx, payload.user_question
        )
    else:
        result, tokens_used = _call_external_llm(
            provider=provider,
            api_key=settings.llm_api_key,
            model_name=model_name,
            user_prompt=prompt_payload,
        )

    log = AICoachLog(
        venture_id=venture.id,
        module_name=payload.action.value,
        action_type=payload.action.value,
        provider=provider,
        model_name=model_name,
        prompt_summary=(payload.user_question or f"Action: {payload.action.value}")[:500],
        response_text=json.dumps(result, ensure_ascii=False),
        tokens_used=tokens_used,
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return AIAssistantResponse(
        action=payload.action,
        provider=provider,
        model_name=model_name,
        summary=str(result.get("summary", "")),
        facts_referenced=list(result.get("facts_referenced", [])),
        assumptions_flagged=list(result.get("assumptions_flagged", [])),
        missing_information=list(result.get("missing_information", [])),
        recommendations=list(result.get("recommendations", [])),
        reasoning=str(result.get("reasoning", "")),
        disclaimer=AI_DISCLAIMER,
        log_id=log.id,
    )


def list_ai_logs(db: Session, venture: Venture) -> list[AICoachLog]:
    return (
        db.query(AICoachLog)
        .filter(AICoachLog.venture_id == venture.id)
        .order_by(AICoachLog.created_at.desc())
        .limit(20)
        .all()
    )
