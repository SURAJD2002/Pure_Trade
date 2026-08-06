"""Trade Management panel — Pure Trade Core levels only (never Gemini)."""

from __future__ import annotations

from app.models.schemas import CompanionAnalysisResponse, TradeManagementPanel


def _f(v: str | None) -> float | None:
    if v is None or v in {"", "—", "-"}:
        return None
    try:
        return float(str(v).replace(",", "").replace("₹", "").strip())
    except ValueError:
        return None


def build_trade_management(core: CompanionAnalysisResponse) -> TradeManagementPanel:
    """Derive progress / thesis validity from Pure Trade technical plan only."""
    entry = _f(core.entry_zone)
    stop = _f(core.stop_loss)
    t1 = _f(core.target)
    t2 = _f(core.target_2)
    price = float(core.reference_price) if core.reference_price is not None else None

    progress_t: float | None = None
    progress_s: float | None = None
    review = "—"
    thesis = "Not active"
    risk_changes = "No active technical plan — monitoring only."
    notes = "Levels sourced exclusively from Pure Trade Core."
    trade_progress = "Inactive"
    exit_strategy = "No active plan — wait for Core decision BUY/SELL with quality ≥ thresholds."
    suggested_action = "Observe"
    suggested_reason = "Plan not active."

    if not core.trade_plan_active or price is None or entry is None:
        return TradeManagementPanel(
            entry=core.entry_zone or "—",
            current_price=f"{price:.2f}" if price is not None else "—",
            stop_loss=core.stop_loss or "—",
            target_1=core.target or "—",
            target_2=core.target_2 or "—",
            progress_to_target_pct=None,
            progress_to_stop_pct=None,
            suggested_review_level=str(core.reference_vwap) if core.reference_vwap else "VWAP / prior structure",
            thesis_validity=thesis,
            risk_changes=risk_changes,
            plan_active=False,
            notes=notes + f" Decision={core.decision}.",
            risk_reward=core.risk_reward,
            trade_progress=trade_progress,
            exit_strategy=exit_strategy,
            suggested_action=suggested_action,
            suggested_action_reason=suggested_reason,
        )

    long_side = core.decision == "BUY"
    short_side = core.decision == "SELL"

    if long_side and t1 is not None and stop is not None:
        span_t = t1 - entry
        span_s = entry - stop
        if abs(span_t) > 1e-9:
            progress_t = round(max(0.0, min(150.0, (price - entry) / span_t * 100)), 1)
        if abs(span_s) > 1e-9:
            progress_s = round(max(0.0, min(150.0, (entry - price) / span_s * 100)), 1)
        review = f"{round((entry + t1) / 2, 2)}"
        if price <= stop:
            thesis = "Invalid — stop challenged"
            risk_changes = "Price at/through stop. Thesis broken on Pure Trade levels."
            trade_progress = "Stop zone"
            exit_strategy = "Exit / flatten — invalidation hit."
            suggested_action = "Exit"
            suggested_reason = "Stop loss challenged on Core levels."
        elif progress_t is not None and progress_t >= 100:
            thesis = "Target zone reached"
            risk_changes = "Target 1 tagged. Consider partial / trail using Core levels."
            trade_progress = "Target 1 Reached"
            exit_strategy = "Review for partial profit booking; trail remainder below structure."
            suggested_action = "Review for partial profit booking"
            suggested_reason = "Index/price approaching or tagging Target 1 / resistance."
        elif progress_s is not None and progress_s >= 70:
            thesis = "Weakening"
            risk_changes = "Approaching stop. Risk elevated vs entry thesis."
            trade_progress = f"{progress_t or 0:.0f}% to target · {progress_s:.0f}% to stop"
            exit_strategy = "Tighten risk; respect Core invalidation."
            suggested_action = "Tighten review"
            suggested_reason = "Progress toward stop elevated."
        else:
            thesis = "Valid"
            risk_changes = "Within plan. Monitor volume + Core invalidation rule."
            trade_progress = f"{progress_t or 0:.0f}% to Target 1"
            exit_strategy = "Hold while thesis valid; exit on Core invalidation."
            suggested_action = "Hold / monitor"
            suggested_reason = "Within Pure Trade plan bounds."
    elif short_side and t1 is not None and stop is not None:
        span_t = entry - t1
        span_s = stop - entry
        if abs(span_t) > 1e-9:
            progress_t = round(max(0.0, min(150.0, (entry - price) / span_t * 100)), 1)
        if abs(span_s) > 1e-9:
            progress_s = round(max(0.0, min(150.0, (price - entry) / span_s * 100)), 1)
        review = f"{round((entry + t1) / 2, 2)}"
        if price >= stop:
            thesis = "Invalid — stop challenged"
            risk_changes = "Price at/through stop. Thesis broken on Pure Trade levels."
            trade_progress = "Stop zone"
            exit_strategy = "Exit / flatten — invalidation hit."
            suggested_action = "Exit"
            suggested_reason = "Stop loss challenged on Core levels."
        elif progress_t is not None and progress_t >= 100:
            thesis = "Target zone reached"
            risk_changes = "Target 1 tagged. Consider partial / trail using Core levels."
            trade_progress = "Target 1 Reached"
            exit_strategy = "Review for partial profit booking; trail remainder above structure."
            suggested_action = "Review for partial profit booking"
            suggested_reason = "Index/price approaching or tagging Target 1 / support."
        elif progress_s is not None and progress_s >= 70:
            thesis = "Weakening"
            risk_changes = "Approaching stop. Risk elevated vs entry thesis."
            trade_progress = f"{progress_t or 0:.0f}% to target · {progress_s:.0f}% to stop"
            exit_strategy = "Tighten risk; respect Core invalidation."
            suggested_action = "Tighten review"
            suggested_reason = "Progress toward stop elevated."
        else:
            thesis = "Valid"
            risk_changes = "Within plan. Monitor volume + Core invalidation rule."
            trade_progress = f"{progress_t or 0:.0f}% to Target 1"
            exit_strategy = "Hold while thesis valid; exit on Core invalidation."
            suggested_action = "Hold / monitor"
            suggested_reason = "Within Pure Trade plan bounds."
    else:
        thesis = "Incomplete levels"
        risk_changes = "Trade plan active but levels incomplete."
        trade_progress = "Incomplete"
        exit_strategy = "Wait for complete Core levels."
        suggested_action = "Wait"
        suggested_reason = "Incomplete entry/stop/target."

    if t2 is not None:
        notes += f" Target 2 context={t2}."

    return TradeManagementPanel(
        entry=core.entry_zone,
        current_price=f"{price:.2f}",
        stop_loss=core.stop_loss,
        target_1=core.target,
        target_2=core.target_2 or "—",
        progress_to_target_pct=progress_t,
        progress_to_stop_pct=progress_s,
        suggested_review_level=review,
        thesis_validity=thesis,
        risk_changes=risk_changes,
        plan_active=True,
        notes=notes,
        risk_reward=core.risk_reward,
        trade_progress=trade_progress,
        exit_strategy=exit_strategy,
        suggested_action=suggested_action,
        suggested_action_reason=suggested_reason,
    )
