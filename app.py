import pandas as pd
import plotly.express as px
import streamlit as st

from src.cost_analysis import scenario
from src.data_loader import load
from src.database import queries, query
from src.risk_engine import decide

st.set_page_config(page_title="FraudLens · Risk desk", layout="wide")


@st.cache_resource
def report():
    return load()


def cards(items):
    for col, (label, value) in zip(st.columns(len(items)), items.items(), strict=True):
        col.metric(label, value, border=True)


def chart(fig, title):
    with st.container(border=True):
        st.subheader(title)
        fig.update_layout(
            height=345, margin=dict(t=15, b=10, l=10, r=10), legend_title_text=""
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def table(df, name):
    st.dataframe(df, width="stretch")
    st.download_button(
        "Download " + name, df.to_csv(index=False), name + ".csv", "text/csv"
    )


pages = [
    "Executive Risk Overview",
    "Transaction Intelligence",
    "Fraud Pattern Analysis",
    "Model Performance",
    "Risk Scoring",
    "Anomaly Detection",
    "Explainable Predictions",
    "Investigation Queue",
    "Threshold Simulator",
    "Financial Impact Analysis",
    "SQL Analytics Explorer",
    "Data Quality & Model Limitations",
]
with st.sidebar:
    st.title("FraudLens")
    st.caption("PAYMENTS  /  INVESTIGATIONS")
    page = st.radio("Workspace", pages)
    st.divider()
    st.caption("Synthetic portfolio study · USD")
i = pages.index(page)
st.title(page)
with st.spinner("Preparing the chronological experiment…"):
    r = report()
d = r["test"]
m = r["metrics"]
st.caption(
    "SQL includes full history. Scores cover the final 20,000 payments. Outcomes are retrospective simulation labels."
)
with st.sidebar:
    low, high = st.slider(
        "Review and escalation floors (%)", 0.0, 100.0, (100 * r["low"], 25.0), 0.5
    )
    low /= 100
    high /= 100
    k = st.number_input("Cases per batch", 0, len(d), 200, 50)
q = decide(d, low, high, k)
active = q[q.action.isin(["Escalate", "Review"])]
if i == 0:
    cards(
        {
            "Payments": f"{len(d):,}",
            "Labeled fraud": f"{d.fraud.mean():.2%}",
            "Worked cases": len(active),
            "Overflow": int(q.action.eq("Overflow").sum()),
        }
    )
    daily = (
        d.assign(exposure=d.amount * d.fraud)
        .groupby(d.ts.dt.date)
        .exposure.sum()
        .reset_index()
    )
    chart(
        px.area(
            daily, x="ts", y="exposure", labels={"ts": "UTC date", "exposure": "USD"}
        ),
        "Daily labeled fraud exposure",
    )
    st.info(
        f"The queue reaches {active.fraud.sum()} of {d.fraud.sum()} labeled frauds. Partial days can depress exposure at the edges."
    )
elif i in [1, 2]:
    a, b = st.columns(2)
    channels = a.multiselect(
        "Channels", sorted(d.channel.unique()), default=sorted(d.channel.unique())
    )
    methods = b.multiselect(
        "Payment methods", sorted(d.method.unique()), default=sorted(d.method.unique())
    )
    part = d[d.channel.isin(channels) & d.method.isin(methods)]
    if part.empty:
        st.info("Select at least one channel and method.")
        st.stop()
    if i == 1:
        chart(
            px.histogram(part, x="amount", color="channel", log_y=True, nbins=60),
            "Ticket size · logarithmic count",
        )
        table(part.reset_index(drop=True), "payments")
    else:
        rates = (
            part.groupby([part.ts.dt.hour.rename("hour"), "channel"])
            .fraud.agg(["mean", "size"])
            .reset_index()
        )
        chart(
            px.line(
                rates,
                x="hour",
                y="mean",
                color="channel",
                hover_data=["size"],
                markers=True,
            ),
            "Fraud share by UTC hour",
        )
        st.caption("Check cohort sizes before interpreting spikes.")
        table(rates, "hourly rates")
elif i == 3:
    st.write(
        f"Selected {r['winner']} · validation AP first · sigmoid retained {r['cal'] is not None}"
    )
    cards({key: f"{m[key]:.4f}" for key in ["AP", "ROC", "Brier", "precision_K"]})
    st.subheader("Validation · raw scores at 5% · K = 200")
    table(r["comparison"].rename_axis("candidate").reset_index(), "comparison")
    st.subheader(f"Holdout · uncapped at {r['low']:.1%}")
    st.dataframe(pd.DataFrame([m]))
    rel = pd.DataFrame(r["reliability"])
    fig = px.line(rel, x="score", y="observed", markers=True)
    fig.add_scatter(x=[0, rel.score.max()], y=[0, rel.score.max()], name="Ideal")
    chart(fig, "Reliability by score decile")
elif i == 4:
    chart(
        px.histogram(q, x="risk", color="action", nbins=70, log_y=True),
        "Risk distribution by proposed action",
    )
    st.caption(
        "Scores estimate risk. The action depends on both cutoffs and available slots."
    )
    table(q[["id", "risk", "action", "reason"]], "risk scores")
elif i == 5:
    overlap = len(set(d.nlargest(200, "anomaly").id) & set(q.head(200).id))
    cards(
        {
            "Anomaly AP": f"{r['anomaly_metrics']:.3f}",
            "Supervised AP": f"{m['AP']:.3f}",
            "Shared top 200": overlap,
        }
    )
    chart(
        px.scatter(
            d.sample(3000, random_state=42),
            x="anomaly",
            y="risk",
            opacity=0.45,
            hover_data=["id"],
        ),
        "Isolation versus predicted risk · sample",
    )
    st.info(
        "Higher isolation scores indicate unusual behavior. They have no probability interpretation."
    )
elif i == 6:
    case = st.number_input(
        "Holdout payment ID", int(d.id.min()), int(d.id.max()), int(q.id.iloc[0])
    )
    row = d[d.id == case].iloc[0]
    st.write(f"Estimated risk {row.risk:.2%} · USD {row.amount:,.2f}")
    for col, values, title in zip(
        st.columns(2),
        [r["importance"], r["effects"].loc[row.name]],
        ["Mean absolute shift", "Selected payment · signed shift"],
        strict=True,
    ):
        with col:
            chart(
                px.bar(
                    values.sort_values().rename("shift").reset_index(),
                    x="shift",
                    y="index",
                    orientation="h",
                ),
                title,
            )
    st.caption(
        "Score minus score with one feature replaced by its training median. Shifts are non-additive model sensitivities and cannot establish cause."
    )
elif i == 7:
    st.write(
        f"{len(active)} assigned · {q.action.eq('Overflow').sum()} waiting beyond capacity"
    )
    st.caption(
        "Ordered by risk, then earlier ID. Reason gives the largest positive shift versus a training median."
    )
    table(
        active[
            ["id", "ts", "amount", "channel", "risk", "action", "reason"]
        ].reset_index(drop=True),
        "investigations",
    )
elif i == 8:
    grid = pd.DataFrame(
        [
            scenario(d, floor, high, k)
            for floor in sorted(
                set([low, high] + [j / 100 for j in range(0, int(high * 100) + 1)])
            )
        ]
    )
    chart(
        px.line(grid, x="low", y=["worked", "hits", "overflow"], markers=True),
        "Sensitivity to review floor",
    )
    st.caption(
        "Plateaus occur when the same cases fill capacity. Changes here are exploratory and leave the frozen evaluation intact."
    )
    table(grid, "thresholds")
else:
    if i == 9:
        a, b, c, e = st.columns(4)
        inputs = dict(
            loss=a.number_input("Loss multiple", 0.0, 5.0, 1.0),
            review=b.number_input("Review USD", 0.0, 100.0, 4.0),
            friction=c.number_input("Friction USD", 0.0, 500.0, 8.0),
            effect=e.slider("Prevention", 0.0, 1.0, 0.7),
        )
        costs = pd.DataFrame(
            [scenario(d, low, high, n, **inputs) for n in sorted({0, k, 100, 200, 500})]
        )
        current = costs[costs.capacity == k].iloc[0]
        cards(
            {
                "Residual": f"${current.residual:,.0f}",
                "Policy cost": f"${current.total:,.0f}",
                "Modeled reduction": f"${costs.total.iloc[0] - current.total:,.0f}",
            }
        )
        chart(
            px.bar(
                costs.assign(slots=costs.capacity.astype(str)),
                x="slots",
                y=["residual", "operations", "friction"],
            ),
            "Modeled USD by batch capacity",
        )
        st.caption(
            "Only worked fraud receives assumed recovery. Review and escalation have identical economics. Real recovery is unknown."
        )
        table(costs, "policy costs")
    elif i == 10:
        name = st.selectbox("Business query", list(queries))
        st.code(queries[name], language="sql")
        table(query(name, st.slider("Row limit", 10, 500, 100)), name)
    else:
        cards(
            {
                "Missing fields": int(d.isna().sum().sum()),
                "Duplicate IDs": int(d.id.duplicated().sum()),
                "Holdout rows": len(d),
            }
        )
        st.subheader("Before using these scores")
        st.markdown("""- Synthetic history has uniform timing and programmed risk patterns. No live performance has been measured.
- Outcomes are assumed mature. Delayed disputes require new split boundaries.
- Review capacity applies to a batch. A live service needs time-aware scheduling.
- Monitor score drift, group error rates, recovery and complaints before expanding a pilot.""")
        st.dataframe(d[["amount", "risk", "anomaly"]].describe())
