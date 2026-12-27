from datetime import timedelta
from html import escape
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

COLORS = ["#7153ec", "#14b8a6", "#ff906a", "#e868ad", "#408cef", "#ecb12e", "#9779ff"]


def duration(minutes):
    hours, rest = divmod(int(minutes), 60)
    return f"{hours}h {rest:02d}m" if rest else f"{hours}h"


def render(fig, height=215):
    margin = dict(l=2, r=2, t=5, b=5) if fig.data[0].type == "pie" else dict(l=38, r=22, t=10, b=30)
    fig.update_layout(height=height, margin=margin,
                      plot_bgcolor="white", paper_bgcolor="white",
                      font=dict(color="#656682", family="Arial", size=12),
                      showlegend=False, hoverlabel=dict(bgcolor="#272553", font_color="white"),
                      dragmode=False)
    fig.update_yaxes(automargin=True, gridcolor="#ececf7", zeroline=False, fixedrange=True)
    fig.update_xaxes(automargin=True, showgrid=False, fixedrange=True)
    st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False})


def study_charts(study, today):
    with st.container(key="range"):
        heading, period = st.columns([1.45, 1], vertical_alignment="center")
        heading.html('<div class="section-title">Study insights</div>')
        window = period.radio("Study period", [7,14,30], horizontal=True,
                    format_func=lambda n: f"{n} days", label_visibility="collapsed", width="stretch") or 7
    start = today - timedelta(days=window-1)
    data = study[study.SessionDate >= start]
    dates = pd.date_range(start, today)
    totals = data.groupby("SessionDate").Minutes.sum()
    values = [int(totals.get(day.date(), 0)) for day in dates]
    courses = data.groupby("CourseName").Minutes.sum().sort_values(ascending=False)
    total = sum(values)
    left, right = st.columns([1.35,1])
    with left.container(key="panel_time"):
        st.html(f'<div class="chart-name">Daily focus</div><div class="chart-meta">{duration(total)} studied &nbsp; · &nbsp; {start:%b %d} – {today:%b %d}</div>')
        if total:
            fig = go.Figure(go.Bar(
                x=dates, y=[v/60 for v in values], customdata=[duration(v) for v in values],
                marker_color=["#8265ee" if v != max(values) else "#13b7a6" for v in values],
                hovertemplate="<b>%{x|%a, %b %d}</b><br>%{customdata}<extra></extra>"))
            fig.update_layout(barcornerradius=9, bargap=.4 if window==7 else .25)
            fig.update_yaxes(ticksuffix="h", rangemode="tozero", nticks=5)
            fig.update_xaxes(tickvals=dates[::1 if window==7 else 2 if window==14 else 5],
                             tickformat="%a" if window==7 else "%b %d")
            render(fig, 212)
            peak = dates[values.index(max(values))]
            st.html(f'<div class="peak">● &nbsp; Most study time &nbsp; <b>{peak:%a, %b %d} · {duration(max(values))}</b></div>')
        else:
            st.caption("Log a study session to see your daily totals here.")
    with right.container(key="panel_mix"):
        st.html(f'<div class="chart-name">Course split</div><div class="chart-meta">Share of study time · last {window} days</div>')
        if total:
            if len(courses)>7:
                courses = pd.concat([courses.iloc[:6], pd.Series([courses.iloc[6:].sum()], index=["Remaining courses"])])
            labels = [escape(str(label)) for label in courses.index]
            fig = go.Figure(go.Pie(labels=labels, values=courses.values, hole=.74, sort=False,
                direction="clockwise", textinfo="none", marker=dict(colors=COLORS,line=dict(width=3,color="white")),
                customdata=[duration(v) for v in courses],
                hovertemplate="<b>%{label}</b><br>%{customdata} · %{percent}<extra></extra>"))
            fig.add_annotation(text=f"<b>{duration(total)}</b>", font=dict(size=17,color="#28274b"),showarrow=False,x=.5,y=.5)
            render(fig, 160)
            rows = "".join(f'<div class="legend-row"><i style="background:{COLORS[i]}"></i><span>{name}</span><b>{duration(v)}</b><small>{v/total:.0%}</small></div>'
                           for i,(name,v) in enumerate(zip(labels,courses)))
            st.html(rows)
        else:
            st.caption("Choose a course when you log time to see its share here.")


def wellness_chart(logs):
    with st.container(key="panel_wellness"):
        st.html('<div class="chart-name">Wellness trends</div><div class="chart-meta">Last 30 days · recorded check-ins</div>')
        if logs.empty:
            st.caption("Log your mood, stress and sleep in Wellness to see your trend.")
            return
        metric = st.radio("Wellness measure", ["Stress", "Sleep"], horizontal=True,
                                      label_visibility="collapsed") or "Stress"
        stress = metric == "Stress"
        values = logs.StressLevel if stress else logs.SleepHours.astype(float)
        color, fill = ("#ed718a", "rgba(237,113,138,.15)") if stress else ("#5b73df","rgba(91,115,223,.16)")
        fig = go.Figure(go.Scatter(x=logs.LogDate, y=values, mode="lines+markers",
            line=dict(color=color, width=3, shape="spline", smoothing=.65),
            marker=dict(size=7, line=dict(color="white",width=1.5)),
            fill="tozeroy",fillcolor=fill,
            hovertemplate="%{x|%b %d}<br>%{y}"+("/10" if stress else " hours")+"<extra></extra>"))
        fig.update_yaxes(range=[0,10.5] if stress else None, rangemode="tozero", nticks=5,
                         ticksuffix="" if stress else "h")
        fig.update_xaxes(tickformat="%b %d",nticks=5, tickvals=list(logs.LogDate) if len(logs)<4 else None)
        render(fig,195)
