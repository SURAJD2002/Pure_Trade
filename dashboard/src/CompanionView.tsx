import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  CompanionAnalysis,
  CompanionIntelligence,
  CompanionPrediction,
  Symbol,
  createCompanionPrediction,
  fetchCompanionIntelligence,
  fetchCompanionPredictions,
  fetchSymbols,
  updateCompanionOutcome,
} from "./api";
import { TradingViewEmbed } from "./TradingViewEmbed";
import "./companion.css";

const FALLBACK = ["NIFTY", "BANKNIFTY", "FINNIFTY", "RELIANCE", "TCS", "INFY", "HDFCBANK"];
const INDEX_QUICK = ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "SENSEX", "BANKEX", "INDIAVIX"];
const CACHE_PREFIX = "pt_companion_intel_v5:";
const REPLAY_PREFIX = "pt_companion_replay_v1:";
const TIMEFRAMES = ["1m", "5m", "15m", "1H", "4H", "1D"] as const;

function decisionClass(d: string): string {
  const x = d.toUpperCase();
  if (x === "BUY") return "buy";
  if (x === "SELL") return "sell";
  if (x === "WAIT") return "wait";
  return "insuff";
}

function decisionLabel(d: string): string {
  const x = d.toUpperCase();
  if (x === "BUY") return "🟢 BUY";
  if (x === "SELL") return "🔴 SELL";
  if (x === "WAIT") return "🟡 WAIT";
  return "⚪ INSUFFICIENT DATA";
}

function isEmpty(v: unknown): boolean {
  if (v === null || v === undefined) return true;
  const s = String(v).trim();
  return !s || s === "—" || s === "-" || s.toLowerCase() === "n/a";
}

function fmtNum(v: string | number | null | undefined): string {
  if (isEmpty(v)) return "";
  const n = Number(v);
  if (Number.isFinite(n)) return n.toLocaleString("en-IN", { maximumFractionDigits: 2 });
  return String(v);
}

function tradeQuality(conf: number, reliability: number, decision: string): string {
  if (decision === "INSUFFICIENT DATA") return "—";
  const score = conf * 0.55 + reliability * 0.45;
  if (score >= 80) return "A";
  if (score >= 65) return "B";
  if (score >= 50) return "C";
  return "D";
}

function confidenceView(a: CompanionAnalysis): { value: string; chips: string[] } {
  const chips: string[] = [];
  if (!a.long_term_confirmation_available) chips.push("⚠ EMA200 Missing");
  if ((a.data_quality?.higher_timeframes ?? 0) < 40) chips.push("⚠ Higher TF Missing");
  if (a.bar_count < 20) chips.push("⚠ History Thin");
  if (a.decision === "INSUFFICIENT DATA" || a.confidence_pct === 0) {
    return {
      value: "Unavailable",
      chips: chips.length ? chips : ["⚠ Collecting Data"],
    };
  }
  return { value: `${Math.round(a.confidence_pct)}%`, chips };
}

function friendlyAiStatus(raw?: string): string {
  if (!raw) return "Idle";
  const s = raw.toLowerCase();
  if (s.includes("error")) return "Issue";
  if (s.includes("demo")) return "Demo";
  if (s.includes("online") || s.includes("ready") || s.includes("configured")) return "Online";
  if (s.includes("idle")) return "Idle";
  return "Ready";
}

function friendlyGemini(raw?: string, mode?: string): string {
  if (mode === "demo" || (raw || "").toLowerCase().includes("demo")) return "Demo";
  if ((raw || "").toLowerCase().includes("error")) return "Issue";
  if ((raw || "").toLowerCase().includes("online") || mode === "gemini") return "Online";
  return raw ? "Ready" : "Idle";
}

function catIcon(cat: string): string {
  const c = cat.toLowerCase();
  if (c.includes("compan")) return "📰 Company";
  if (c.includes("sector")) return "🏦 Sector";
  if (c.includes("global")) return "🌍 Global";
  if (c.includes("macro")) return "🏛 Macro";
  if (c.includes("market")) return "📈 Market";
  return "📅 Events";
}

function impactClass(impact: string): string {
  const i = impact.toLowerCase();
  if (i.includes("pos") || i.includes("bull")) return "bull";
  if (i.includes("neg") || i.includes("bear")) return "bear";
  return "neu";
}

function structureParts(a: CompanionAnalysis) {
  const s = (a.market_structure || "").toLowerCase();
  const hh = (a.hh_hl_state || "").toUpperCase();
  if (hh.includes("HH") || hh.includes("HL") || s.includes("higher")) {
    return { left: "Higher High", right: "Higher Low", arrow: "⬆", tone: "bull", trend: "Bullish" };
  }
  if (hh.includes("LH") || hh.includes("LL") || s.includes("lower")) {
    return { left: "Lower High", right: "Lower Low", arrow: "⬇", tone: "bear", trend: "Bearish" };
  }
  if (s.includes("breakout")) {
    return { left: "Breakout", right: "Follow-through", arrow: "⬆", tone: "bull", trend: "Bullish" };
  }
  if (s.includes("breakdown")) {
    return { left: "Breakdown", right: "Pressure", arrow: "⬇", tone: "bear", trend: "Bearish" };
  }
  return { left: "Range High", right: "Range Low", arrow: "↔", tone: "neutral", trend: a.bias || "Neutral" };
}

function shortName(name: string): string {
  const n = name.toLowerCase();
  if (n.includes("vwap")) return "Above VWAP";
  if (n.includes("ema20") && n.includes("ema50")) return "EMA20";
  if (n.includes("ema200") || n.includes("ema50 > ema200") || n.includes("ema50 < ema200")) return "EMA200";
  if (n.includes("volume")) return "Volume";
  if (n.includes("rsi")) return "RSI";
  if (n.includes("higher high") || n.includes("higher tf") || n.includes("higher timeframe")) return "Higher TF";
  if (n.includes("higher low")) return "Higher Low";
  if (n.includes("price > ema") || n.includes("price < ema")) return "EMA20";
  return name.split(":")[0].slice(0, 18);
}

function whyScorecards(a: CompanionAnalysis): { ok: boolean; label: string }[] {
  const confs = a.confirmations || [];
  if (confs.length) {
    return confs.slice(0, 6).map((c) => ({ ok: c.passed, label: shortName(c.name) }));
  }
  const why = (a.why_for || []).slice(0, 3).map((w) => ({
    ok: true,
    label: shortName(w.replace(/^[✅✔\s]+/, "")),
  }));
  const no = (a.why_against || a.risks || []).slice(0, 3).map((w) => ({
    ok: false,
    label: shortName(w.replace(/^[❌✕\s]+/, "")),
  }));
  return [...why, ...no].slice(0, 6);
}

function buildExit(intel: CompanionIntelligence) {
  const tm = intel.trade_management;
  if (!tm.plan_active) {
    return {
      position: "No Position",
      next: "WAIT",
      strategy: "Unavailable",
      reason: "Waiting for confirmation",
      actions: [] as { label: string; on: boolean }[],
    };
  }
  const thesis = (tm.thesis_validity || "").toLowerCase();
  const progress = (tm.trade_progress || "").toLowerCase();
  const actions = [
    { label: "Hold", on: false },
    { label: "Trail", on: false },
    { label: "Partial Exit", on: false },
    { label: "Exit Now", on: false },
  ];
  let next = "Hold";
  if (thesis.includes("invalid") || progress.includes("stop")) {
    next = "Exit Now";
    actions[3].on = true;
  } else if (progress.includes("target") || thesis.includes("target")) {
    next = "Partial Exit";
    actions[1].on = true;
    actions[2].on = true;
  } else if (thesis.includes("weaken")) {
    next = "Trail";
    actions[1].on = true;
  } else {
    actions[0].on = true;
  }
  return {
    position: "In Trade",
    next,
    strategy: tm.exit_strategy?.slice(0, 60) || next,
    reason: tm.suggested_action_reason || tm.risk_changes || "Within plan",
    actions,
  };
}

function buildTimeline(intel: CompanionIntelligence) {
  const a = intel.pure_trade;
  const t = a.as_of?.replace(" IST", "") || "—";
  const events: { t: string; e: string }[] = [];
  (a.confirmations || [])
    .filter((c) => c.passed)
    .slice(0, 3)
    .forEach((c) => events.push({ t, e: shortName(c.name) }));
  (intel.news_timeline || []).slice(0, 2).forEach((n) => {
    events.push({ t: (n.published_at || t).slice(0, 16), e: n.headline.slice(0, 42) });
  });
  events.push({ t, e: `${a.decision} Signal` });
  if ((intel.trade_management.trade_progress || "").toLowerCase().includes("target")) {
    events.push({ t, e: "Target Hit" });
  }
  return events.slice(0, 7);
}

function geminiCards(intel: CompanionIntelligence) {
  const g = intel.gemini_research;
  const fromTimeline = (intel.news_timeline || []).slice(0, 5).map((n) => ({
    cat: catIcon(n.category),
    headline: n.headline,
    impact: n.impact || "Neutral",
    time: n.published_at || "—",
    source: n.source || "Research",
  }));
  if (fromTimeline.length) return fromTimeline;
  const stance = g.research_stance || "Neutral";
  const fallback = [
    { cat: "📰 Company", text: g.company_summary },
    { cat: "🏦 Sector", text: g.sector_summary },
    { cat: "🌍 Global", text: g.global_summary },
    { cat: "🏛 Macro", text: g.macro_summary },
    { cat: "📅 Events", text: g.earnings_notes || g.catalysts?.[0] || "" },
  ];
  return fallback
    .filter((x) => x.text && String(x.text).trim())
    .map((x) => ({
      cat: x.cat,
      headline: String(x.text).slice(0, 120),
      impact: stance,
      time: intel.ai_status.last_update || "—",
      source: "Research",
    }));
}

function findRecentDuplicate(
  rows: CompanionPrediction[],
  symbol: string,
  decision: string,
  withinMs = 2 * 60 * 1000,
): CompanionPrediction | null {
  const now = Date.now();
  return (
    rows.find((r) => {
      if (r.symbol !== symbol) return false;
      if (String(r.trend).toUpperCase() !== decision.toUpperCase()) return false;
      const created = new Date(r.created_at).getTime();
      return Number.isFinite(created) && now - created <= withinMs;
    }) || null
  );
}

export function CompanionView() {
  const [symbolMeta, setSymbolMeta] = useState<Symbol[]>([]);
  const [symbolOptions, setSymbolOptions] = useState<string[]>(FALLBACK);
  const [symbol, setSymbol] = useState("NIFTY");
  const [intel, setIntel] = useState<CompanionIntelligence | null>(null);
  const [predictions, setPredictions] = useState<CompanionPrediction[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saveMsg, setSaveMsg] = useState<string | null>(null);
  const [chartFullscreen, setChartFullscreen] = useState(false);
  const [journalOpen, setJournalOpen] = useState(false);
  const [tf, setTf] = useState<(typeof TIMEFRAMES)[number]>("5m");
  const [tvNotes, setTvNotes] = useState("");
  const [aiWidth, setAiWidth] = useState(26);
  const abortRef = useRef<AbortController | null>(null);
  const workRef = useRef<HTMLDivElement | null>(null);
  const dragging = useRef(false);

  const analysis = intel?.pure_trade ?? null;

  useEffect(() => {
    fetchSymbols()
      .then((rows: Symbol[]) => {
        if (rows.length > 0) {
          setSymbolMeta(rows);
          setSymbolOptions(rows.map((r) => r.symbol));
        }
      })
      .catch(() => undefined);
  }, []);

  const refreshLog = useCallback(async () => {
    setPredictions(await fetchCompanionPredictions());
  }, []);

  useEffect(() => {
    refreshLog().catch(() => undefined);
  }, [refreshLog]);

  useEffect(() => {
    const onMove = (e: MouseEvent) => {
      if (!dragging.current || !workRef.current) return;
      const rect = workRef.current.getBoundingClientRect();
      const fromRight = ((rect.right - e.clientX) / rect.width) * 100;
      setAiWidth(Math.min(40, Math.max(20, fromRight)));
    };
    const onUp = () => {
      dragging.current = false;
      document.body.style.cursor = "";
      document.body.style.userSelect = "";
    };
    window.addEventListener("mousemove", onMove);
    window.addEventListener("mouseup", onUp);
    return () => {
      window.removeEventListener("mousemove", onMove);
      window.removeEventListener("mouseup", onUp);
    };
  }, []);

  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(CACHE_PREFIX + symbol);
      setIntel(raw ? (JSON.parse(raw) as CompanionIntelligence) : null);
    } catch {
      setIntel(null);
    }
  }, [symbol]);

  const selectedMeta = useMemo(
    () => symbolMeta.find((r) => r.symbol === symbol),
    [symbolMeta, symbol],
  );
  const exchange = selectedMeta?.exchange_code || analysis?.exchange || "NSE";

  async function runAnalyze() {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;
    setLoading(true);
    setError(null);
    setSaveMsg(null);
    try {
      const result = await fetchCompanionIntelligence(
        symbol,
        exchange,
        tvNotes.trim() || undefined,
        controller.signal,
      );
      setIntel(result);
      sessionStorage.setItem(CACHE_PREFIX + symbol, JSON.stringify(result));
    } catch (err) {
      if ((err as Error).name === "AbortError") return;
      setError(err instanceof Error ? err.message : "Analyze failed");
    } finally {
      setLoading(false);
    }
  }

  async function onSavePrediction() {
    if (!analysis || !intel) return;
    const dup = findRecentDuplicate(predictions, analysis.symbol, analysis.decision);
    if (dup) {
      sessionStorage.setItem(REPLAY_PREFIX + dup.id, JSON.stringify({ intel, tvNotes }));
      setSaveMsg("Journal updated · duplicate skipped");
      setJournalOpen(true);
      return;
    }
    try {
      const saved = await createCompanionPrediction({
        symbol: analysis.symbol,
        exchange: analysis.exchange,
        mode: analysis.mode,
        model: analysis.model,
        trend: analysis.decision,
        market_structure: analysis.market_structure,
        support_levels: analysis.support_levels,
        resistance_levels: analysis.resistance_levels,
        entry_zone: analysis.entry_zone,
        stop_loss: analysis.stop_loss,
        target: analysis.target,
        confidence_pct: analysis.confidence_pct,
        rationale: analysis.rationale,
        tradingview_notes: tvNotes || analysis.comparison.tradingview_indicators,
        pure_trade_reasoning: analysis.comparison.pure_trade_reasoning,
        key_differences: analysis.comparison.final_verdict || analysis.comparison.key_differences,
        reference_price: analysis.reference_price,
        reference_vwap: analysis.reference_vwap,
        data_disclaimer: analysis.data_disclaimer,
      });
      sessionStorage.setItem(REPLAY_PREFIX + saved.id, JSON.stringify({ intel, tvNotes }));
      setSaveMsg("Saved to journal");
      await refreshLog();
      setJournalOpen(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Save failed");
    }
  }

  function replayPrediction(row: CompanionPrediction) {
    try {
      const raw = sessionStorage.getItem(REPLAY_PREFIX + row.id);
      if (raw) {
        const snap = JSON.parse(raw) as { intel?: CompanionIntelligence; tvNotes?: string };
        if (snap.intel) {
          setSymbol(snap.intel.symbol);
          setIntel(snap.intel);
          if (snap.tvNotes) setTvNotes(snap.tvNotes);
          setSaveMsg(`Replayed ${snap.intel.symbol}`);
          return;
        }
      }
    } catch {
      /* ignore */
    }
    setSymbol(row.symbol);
    setTvNotes(row.tradingview_notes || "");
    setSaveMsg("Notes restored — Analyze to refresh");
  }

  async function onOutcome(id: string, outcome_status: string) {
    try {
      await updateCompanionOutcome(id, { outcome_status });
      await refreshLog();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Update failed");
    }
  }

  const changePct = useMemo(() => {
    if (!analysis?.reference_price || !analysis.session_open) return null;
    const price = Number(analysis.reference_price);
    const open = Number(analysis.session_open);
    if (!Number.isFinite(price) || !open) return null;
    return ((price - open) / open) * 100;
  }, [analysis]);

  const journalStats = useMemo(() => {
    const wins = predictions.filter((p) => p.outcome_status === "hit_target");
    const losses = predictions.filter((p) => p.outcome_status === "hit_stop");
    const n = wins.length + losses.length;
    const recent = predictions[0];
    return {
      win: n ? Math.round((wins.length / n) * 100) : 0,
      loss: n ? Math.round((losses.length / n) * 100) : 0,
      accuracy: n ? Math.round((wins.length / n) * 100) : 0,
      total: predictions.length,
      avgRr: "—",
      recent: recent ? `${recent.symbol} · ${recent.trend}` : "None",
    };
  }, [predictions]);

  const dataBadge = (analysis?.data_source || "DEMO").toUpperCase() === "LIVE" ? "LIVE" : "DEMO";
  const dq = analysis?.data_quality;
  const reliability = dq?.overall ?? 0;
  const geminiDemo = intel?.gemini_research.mode === "demo" || intel?.gemini_research.status === "demo";
  const researchCards = intel ? geminiCards(intel) : [];

  return (
    <div className="terminal">
      <header className="v2-header">
        <div>
          <div className="v2-brand">PURE TRADE</div>
          <div className="v2-row">
            <h1 className="v2-symbol">{symbol}</h1>
            <div className="v2-price">
              {analysis?.reference_price != null ? fmtNum(analysis.reference_price) : "…"}
            </div>
            {changePct != null && (
              <div className={`v2-chg ${changePct >= 0 ? "up" : "down"}`}>
                {changePct >= 0 ? "+" : ""}
                {changePct.toFixed(2)}%
              </div>
            )}
          </div>
          <div className="v2-pills">
            <span className={`pill ${dataBadge === "LIVE" ? "live" : "demo"}`}>
              {dataBadge === "LIVE" ? "● LIVE" : "● DEMO"}
            </span>
            <span className={`pill ${analysis?.market_status?.includes("Open") ? "open" : ""}`}>
              {analysis?.market_status || "Market"}
            </span>
            <span className="pill">{analysis?.as_of || "IST"}</span>
            <span className="pill">{tf}</span>
            <span className="pill">Quality {reliability ? `${Math.round(reliability)}%` : "…"}</span>
            <span className="pill">AI · {friendlyAiStatus(intel?.ai_status.pure_trade_engine)}</span>
            <span className="pill gemini">
              Gemini · {friendlyGemini(intel?.ai_status.gemini_research, intel?.gemini_research.mode)}
            </span>
          </div>
          <div className="idx-row">
            {INDEX_QUICK.map((s) => (
              <button
                key={s}
                type="button"
                className={`idx-btn ${symbol === s ? "active" : ""}`}
                onClick={() => setSymbol(s)}
              >
                {s}
              </button>
            ))}
          </div>
        </div>
        <div className="v2-actions">
          <select className="v2-select" value={symbol} onChange={(e) => setSymbol(e.target.value)}>
            {symbolOptions.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <button type="button" className="v2-btn primary" onClick={runAnalyze} disabled={loading}>
            {loading ? "…" : "Analyze"}
          </button>
          <button type="button" className="v2-btn" onClick={onSavePrediction} disabled={!analysis || loading}>
            Save
          </button>
        </div>
      </header>

      {error && <div className="v2-alert err">{error}</div>}
      {saveMsg && <div className="v2-alert ok">{saveMsg}</div>}

      <div
        className="v2-work"
        ref={workRef}
        style={{ gridTemplateColumns: `minmax(0, 1fr) 6px minmax(280px, ${aiWidth}%)` }}
      >
        <section className={`v2-chart ${chartFullscreen ? "fullscreen" : ""}`}>
          <div className="v2-chart-bar">
            <div className="tf-row">
              {TIMEFRAMES.map((t) => (
                <button
                  key={t}
                  type="button"
                  className={`tf-btn ${tf === t ? "active" : ""}`}
                  onClick={() => setTf(t)}
                >
                  {t}
                </button>
              ))}
            </div>
            <button type="button" className="v2-btn" onClick={() => setChartFullscreen((v) => !v)}>
              {chartFullscreen ? "Exit" : "Fullscreen"}
            </button>
          </div>
          <div className="v2-chart-body">
            <TradingViewEmbed
              symbol={symbol}
              exchange={exchange}
              tvSymbol={analysis?.tv_symbol || selectedMeta?.tv_symbol}
              interval={tf}
            />
          </div>
        </section>

        <div
          className="v2-splitter"
          role="separator"
          aria-orientation="vertical"
          aria-label="Resize panels"
          onMouseDown={() => {
            dragging.current = true;
            document.body.style.cursor = "col-resize";
            document.body.style.userSelect = "none";
          }}
        />

        <aside className="v2-ai">
          <div className="v2-ai-scroll">
            {loading && (
              <div className="card">
                <div className="skeleton" />
                <div className="skeleton" style={{ width: "65%" }} />
              </div>
            )}

            {!loading && !analysis && (
              <div className="empty">
                Press Analyze
                <br />
                Instant answer: Buy · Sell · Wait · Nothing
              </div>
            )}

            {analysis && !loading && intel && (
              <>
                {/* 1 HERO */}
                <section className="card hero">
                  <div className="lbl">Decision</div>
                  <p className={`val ${decisionClass(analysis.decision)}`}>
                    {decisionLabel(analysis.decision)}
                  </p>
                  <div className="hero-stats">
                    <div>
                      <span>Probability</span>
                      <strong>{confidenceView(analysis).value}</strong>
                    </div>
                    <div>
                      <span>Reliability</span>
                      <strong>{reliability ? `${Math.round(reliability)}%` : "…"}</strong>
                    </div>
                    <div>
                      <span>Quality</span>
                      <strong>
                        {tradeQuality(analysis.confidence_pct, reliability, analysis.decision)}
                      </strong>
                    </div>
                  </div>
                  {confidenceView(analysis).chips.length > 0 && (
                    <div className="warn-row">
                      {confidenceView(analysis).chips.map((c) => (
                        <span className="pill warn" key={c}>
                          {c}
                        </span>
                      ))}
                    </div>
                  )}
                </section>

                {/* 2 TRADE PLAN */}
                <section className="card">
                  <h3>Trade Plan</h3>
                  {!analysis.trade_plan_active ? (
                    <div className="plan-banner">NO ACTIVE TRADE</div>
                  ) : (
                    <div className="plan-grid">
                      <div className="plan-card entry">
                        <span>Entry</span>
                        <strong>{fmtNum(analysis.entry_zone) || "Waiting"}</strong>
                      </div>
                      <div className="plan-card sl">
                        <span>Stop Loss</span>
                        <strong>{fmtNum(analysis.stop_loss) || "Waiting"}</strong>
                      </div>
                      <div className="plan-card t1">
                        <span>Target 1</span>
                        <strong>{fmtNum(analysis.target) || "Waiting"}</strong>
                      </div>
                      <div className="plan-card t2">
                        <span>Target 2</span>
                        <strong>{fmtNum(analysis.target_2) || "Waiting"}</strong>
                      </div>
                      <div className="plan-card">
                        <span>RR</span>
                        <strong>{analysis.risk_reward ?? "Waiting"}</strong>
                      </div>
                      <div className="plan-card">
                        <span>Position Size</span>
                        <strong>{analysis.position_size_hint || "Waiting"}</strong>
                      </div>
                      <div className="plan-card">
                        <span>Hold Time</span>
                        <strong>{analysis.expected_hold || "Intraday"}</strong>
                      </div>
                    </div>
                  )}
                </section>

                {/* 3 EXIT */}
                {(() => {
                  const ex = buildExit(intel);
                  return (
                    <section className="card">
                      <h3>Exit Assistant</h3>
                      <div className="exit-box">
                        <div className="exit-kv">
                          <span>Position</span>
                          <strong>{ex.position}</strong>
                        </div>
                        <div className="exit-kv">
                          <span>Next Action</span>
                          <strong style={{ color: "var(--risk)" }}>{ex.next}</strong>
                        </div>
                        <div className="exit-kv">
                          <span>Strategy</span>
                          <strong>{ex.strategy}</strong>
                        </div>
                        <div className="exit-kv">
                          <span>Reason</span>
                          <strong>{ex.reason}</strong>
                        </div>
                        {ex.actions.length > 0 && (
                          <div className="exit-chips">
                            {ex.actions.map((a) => (
                              <i key={a.label} className={a.on ? "on" : ""}>
                                {a.label}
                              </i>
                            ))}
                          </div>
                        )}
                      </div>
                    </section>
                  );
                })()}

                {/* 4 STRUCTURE */}
                {(() => {
                  const st = structureParts(analysis);
                  return (
                    <section className="card">
                      <h3>Market Structure</h3>
                      <div className="struct">
                        <div className={`struct-col ${st.tone}`}>
                          <div>{st.left}</div>
                          <div className="arrow">{st.arrow}</div>
                        </div>
                        <div className={`struct-col ${st.tone}`}>
                          <div>{st.right}</div>
                          <div className="arrow">{st.arrow}</div>
                        </div>
                      </div>
                      <div className={`struct-trend ${st.tone}`}>Trend · {st.trend}</div>
                      <div className="warn-row" style={{ marginTop: 8 }}>
                        <span className="pill live">Support</span>
                        <span className="pill demo">Resistance</span>
                        {(analysis.market_structure || "").toLowerCase().includes("range") && (
                          <span className="pill">Range</span>
                        )}
                        {(analysis.market_structure || "").toLowerCase().includes("breakout") && (
                          <span className="pill live">Breakout</span>
                        )}
                        {(analysis.market_structure || "").toLowerCase().includes("breakdown") && (
                          <span className="pill demo">Breakdown</span>
                        )}
                      </div>
                      <div className="lvl-row">
                        <div className="lvl sup">
                          <span>Support</span>
                          <strong>{fmtNum(analysis.support_levels?.[0]) || "…"}</strong>
                        </div>
                        <div className="lvl res">
                          <span>Resistance</span>
                          <strong>{fmtNum(analysis.resistance_levels?.[0]) || "…"}</strong>
                        </div>
                      </div>
                    </section>
                  );
                })()}

                {/* 5 WHY scorecards */}
                <section className="card">
                  <h3>Why</h3>
                  <div className="score-grid">
                    {whyScorecards(analysis).map((s) => (
                      <div className={`score ${s.ok ? "ok" : "bad"}`} key={`${s.ok}-${s.label}`}>
                        <span className="mark">{s.ok ? "✔" : "✕"}</span>
                        <span>{s.label}</span>
                      </div>
                    ))}
                  </div>
                </section>

                {/* 6 DATA QUALITY */}
                <section className="card">
                  <h3>Data Quality</h3>
                  {(
                    [
                      ["Market", dq?.market_data],
                      ["Higher TF", dq?.higher_timeframes],
                      ["News", dq?.news],
                      ["History", dq?.indicators],
                    ] as const
                  ).map(([label, val]) => (
                    <div className="q-row" key={label}>
                      <span>{label}</span>
                      <div className="q-bar">
                        <i style={{ width: `${Math.max(0, Math.min(100, val ?? 0))}%` }} />
                      </div>
                      <strong>{Math.round(val ?? 0)}</strong>
                    </div>
                  ))}
                  <div className="q-row">
                    <span>Overall</span>
                    <div className="q-bar">
                      <i
                        style={{
                          width: `${Math.max(0, Math.min(100, reliability))}%`,
                          background: "linear-gradient(90deg, var(--risk), var(--buy))",
                        }}
                      />
                    </div>
                    <strong>{Math.round(reliability)}</strong>
                  </div>
                </section>

                {/* 7 GEMINI */}
                <section className="card">
                  <h3>
                    Gemini Research{" "}
                    {geminiDemo && <span className="pill demo">DEMO</span>}
                  </h3>
                  <div className="g-grid">
                    {researchCards.map((n) => (
                      <div className="g-card" key={`${n.cat}-${n.headline}`}>
                        <div className="top">
                          <span className="cat">{n.cat}</span>
                          <span className={`impact ${impactClass(n.impact)}`}>{n.impact}</span>
                        </div>
                        <strong>{n.headline}</strong>
                        <small>
                          {n.source} · {n.time}
                        </small>
                      </div>
                    ))}
                    {researchCards.length === 0 && (
                      <div className="pill warn">No research cards yet</div>
                    )}
                  </div>
                </section>

                {/* 8 AGREEMENT */}
                <section className="card">
                  <h3>Agreement</h3>
                  <div className="agree">
                    <div className="cell">
                      <span>Pure Trade</span>
                      <strong>{analysis.decision}</strong>
                    </div>
                    <div className="cell">
                      <span>Gemini</span>
                      <strong>{intel.gemini_research.research_stance}</strong>
                    </div>
                  </div>
                  <div className="agree-bar">
                    <i
                      style={{
                        width: `${Math.max(0, Math.min(100, intel.agreement.agreement_pct ?? 0))}%`,
                      }}
                    />
                  </div>
                  <div
                    className={`agree-final ${(intel.agreement.agreement_pct ?? 0) >= 60 ? "ok" : "conflict"}`}
                  >
                    {(intel.agreement.agreement_pct ?? 0) >= 60
                      ? `${Math.round(intel.agreement.agreement_pct ?? 0)}% Agreement`
                      : `Conflict · ${intel.gemini_research.research_stance} vs ${analysis.decision}`}
                  </div>
                </section>

                {/* 9 TIMELINE */}
                <section className="card">
                  <h3>Timeline</h3>
                  <div className="tl">
                    {buildTimeline(intel).map((ev, i) => (
                      <div className="tl-item" key={`${ev.t}-${ev.e}-${i}`}>
                        <div className="t">{ev.t}</div>
                        <div className="e">{ev.e}</div>
                      </div>
                    ))}
                  </div>
                </section>

                <textarea
                  className="notes-mini"
                  placeholder="Notes (optional)"
                  value={tvNotes}
                  onChange={(e) => setTvNotes(e.target.value)}
                />
              </>
            )}
          </div>
        </aside>
      </div>

      {/* Journal collapsed */}
      <section className="v2-bottom">
        <button type="button" className="v2-bottom-toggle" onClick={() => setJournalOpen((v) => !v)}>
          <div>
            <div className="title">Prediction History</div>
            <div className="mini-stats" style={{ marginTop: 6 }}>
              <span>Win {journalStats.win}%</span>
              <span>Loss {journalStats.loss}%</span>
              <span>Accuracy {journalStats.accuracy}%</span>
              <span>Trades {journalStats.total}</span>
              <span>Avg RR {journalStats.avgRr}</span>
              <span>Recent {journalStats.recent}</span>
            </div>
          </div>
          <span>{journalOpen ? "Hide ▴" : "Expand ▾"}</span>
        </button>
        {journalOpen && (
          <div className="v2-bottom-body">
            <div className="table-wrap">
              <table className="v2-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Symbol</th>
                    <th>Decision</th>
                    <th>Conf</th>
                    <th>Entry</th>
                    <th>Outcome</th>
                    <th>Replay</th>
                  </tr>
                </thead>
                <tbody>
                  {predictions.map((row) => (
                    <tr key={row.id}>
                      <td>{new Date(row.created_at).toLocaleString()}</td>
                      <td>{row.symbol}</td>
                      <td>{row.trend}</td>
                      <td>{Number(row.confidence_pct).toFixed(0)}%</td>
                      <td>{isEmpty(row.entry_zone) ? "NO ACTIVE TRADE" : row.entry_zone}</td>
                      <td>
                        <select
                          className="v2-select"
                          value={row.outcome_status}
                          onChange={(e) => onOutcome(row.id, e.target.value)}
                        >
                          <option value="pending">pending</option>
                          <option value="hit_target">hit_target</option>
                          <option value="hit_stop">hit_stop</option>
                          <option value="expired">expired</option>
                          <option value="skipped">skipped</option>
                          <option value="other">other</option>
                        </select>
                      </td>
                      <td>
                        <button type="button" className="v2-btn" onClick={() => replayPrediction(row)}>
                          Replay
                        </button>
                      </td>
                    </tr>
                  ))}
                  {predictions.length === 0 && (
                    <tr>
                      <td colSpan={7}>No journal entries yet.</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
