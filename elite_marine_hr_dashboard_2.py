import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import os

st.set_page_config(page_title="Elite Marine · HR Dashboard", page_icon="⚓", layout="wide", initial_sidebar_state="expanded")

P = {
    "bg":"#F0F4F8","surface":"#FFFFFF","surface2":"#EEF2F7","border":"#D6E0EC",
    "navy":"#1B3A6B","teal":"#0B7A5E","blue":"#1E5FA8","coral":"#C0392B",
    "gold":"#B8860B","purple":"#6B3FA0","success":"#1A7A4A","warning":"#C47D0E",
    "danger":"#B92D2D","text":"#0D1F3C","muted":"#5A6E85","grid":"#D6E0EC",
}
COMPANY_COLORS = {
    "Elite Marine A/C": P["navy"],
    "Spot Zero Reverse Osmosis": P["teal"],
    "Southern Marine Supply": P["blue"],
}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
html,body,[class*="css"]{{font-family:'Inter',sans-serif;background:{P['bg']};color:{P['text']};}}
.stApp{{background:{P['bg']};}}
.main .block-container{{padding:1.2rem 1.8rem 3rem;max-width:1700px;}}
[data-testid="stSidebar"]{{background:{P['surface']};border-right:1px solid {P['border']};}}
[data-testid="stSidebar"] p{{color:{P['muted']}!important;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.09em;font-weight:600;}}
.pg-eye{{font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:0.16em;color:{P['teal']};margin-bottom:0.2rem;}}
.pg-title{{font-family:'Space Grotesk',sans-serif;font-size:1.85rem;font-weight:700;color:{P['text']};margin:0;}}
.pg-sub{{font-size:0.86rem;color:{P['muted']};margin-top:0.18rem;}}
.sec-tag{{font-size:0.64rem;font-weight:700;text-transform:uppercase;letter-spacing:0.18em;color:{P['teal']};border-left:3px solid {P['teal']};padding:0.2rem 0 0.2rem 0.7rem;margin:1.4rem 0 0.35rem;}}
.sec-title{{font-family:'Space Grotesk',sans-serif;font-size:1.28rem;font-weight:600;color:{P['text']};margin:0 0 0.18rem;}}
.sec-sub{{font-size:0.8rem;color:{P['muted']};margin:0 0 1.1rem;}}
.kpi{{background:{P['surface']};border:1px solid {P['border']};border-radius:12px;padding:1rem 1.1rem;position:relative;overflow:hidden;min-height:105px;}}
.kpi::before{{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,{P['navy']},{P['teal']});}}
.kpi-lbl{{font-size:0.65rem;font-weight:700;text-transform:uppercase;letter-spacing:0.12em;color:{P['muted']};margin-bottom:0.45rem;}}
.kpi-val{{font-family:'Space Grotesk',sans-serif;font-size:1.8rem;font-weight:700;color:{P['text']};line-height:1;margin-bottom:0.28rem;}}
.kpi-sub{{font-size:0.72rem;color:{P['muted']};}}
.alrt{{background:{P['surface']};border:1px solid {P['border']};border-left-width:4px;border-radius:10px;padding:0.85rem 1rem;margin-bottom:0.55rem;}}
.alrt-c{{border-left-color:{P['danger']};}} .alrt-w{{border-left-color:{P['warning']};}} .alrt-i{{border-left-color:{P['teal']};}}
.alrt-t{{font-size:0.83rem;font-weight:600;color:{P['text']};margin-bottom:0.12rem;}}
.alrt-d{{font-size:0.75rem;color:{P['muted']};line-height:1.42;}}
.guide-box{{background:{P['surface']};border:1px solid {P['border']};border-radius:14px;padding:1.5rem 1.8rem;margin-bottom:1rem;}}
.guide-h{{font-family:'Space Grotesk',sans-serif;font-size:1.1rem;font-weight:600;color:{P['navy']};margin-bottom:0.6rem;border-bottom:2px solid {P['teal']};padding-bottom:0.4rem;}}
.guide-body{{font-size:0.85rem;color:{P['text']};line-height:1.7;}}
.pill{{display:inline-block;font-size:0.7rem;font-weight:600;padding:0.2rem 0.65rem;border-radius:999px;margin-right:0.35rem;margin-bottom:0.25rem;}}
.pill-r{{background:#FDECEA;color:{P['danger']};border:1px solid #F5C6C5;}}
.pill-y{{background:#FEF3E2;color:{P['gold']};border:1px solid #F5DFA0;}}
.pill-g{{background:#E6F4EE;color:{P['success']};border:1px solid #A8D9BE;}}
hr{{border:none;border-top:1px solid {P['border']};margin:1.5rem 0;}}
</style>
""", unsafe_allow_html=True)

CHART = dict(paper_bgcolor=P["surface"],plot_bgcolor=P["surface2"],
    font_family="Inter, sans-serif",font_color=P["text"],
    margin=dict(l=14,r=14,t=38,b=14),
    colorway=[P["navy"],P["teal"],P["blue"],P["warning"],P["danger"],P["purple"],P["gold"]])
GRID = dict(gridcolor=P["grid"],zerolinecolor=P["border"],tickfont=dict(size=10,color=P["muted"]))

def th(fig,h=320,leg=True):
    fig.update_layout(height=h,showlegend=leg,**CHART)
    fig.update_xaxes(**GRID); fig.update_yaxes(**GRID)
    return fig

def kpi(lbl,val,sub="",color=None):
    c=f"color:{color};" if color else ""
    return f"<div class='kpi'><div class='kpi-lbl'>{lbl}</div><div class='kpi-val' style='{c}'>{val}</div><div class='kpi-sub'>{sub}</div></div>"

def alrt(title,desc,lvl="w"):
    return f"<div class='alrt alrt-{lvl}'><div class='alrt-t'>{title}</div><div class='alrt-d'>{desc}</div></div>"

def sec(tag,title,sub=""):
    return f"<div class='sec-tag'>{tag}</div><div class='sec-title'>{title}</div><div class='sec-sub'>{sub}</div>"

@st.cache_data
def load():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),"elite_marine_employees.csv")
    df = pd.read_csv(path, parse_dates=["hire_date","exit_date"])
    today = pd.Timestamp("2026-04-10")
    df["tenure_days"]  = (today - df["hire_date"]).dt.days
    df["tenure_years"] = (df["tenure_days"]/365).round(1)
    df["comp_gap_pct"] = ((df["salary"]-df["market_salary"])/df["market_salary"]*100).round(1)
    df["eng_risk"]  = (1-((df["engagement"]-1)/4)).clip(0,1)
    df["comp_risk"] = np.where(df["comp_gap_pct"]<-5,(-df["comp_gap_pct"]/30).clip(0,1),0)
    df["et_risk"]   = np.where(df["tenure_days"]<365,1-(df["tenure_days"]/365),0)
    df["p_risk"]    = (df["years_since_promo"]/8).clip(0,1)
    df["pf_risk"]   = (1-((df["performance"]-1)/4)).clip(0,1)*0.3
    df["flight_risk_score"] = (100*(0.30*df["eng_risk"]+0.22*df["p_risk"]+0.20*df["comp_risk"]+0.18*df["et_risk"]+0.10*df["pf_risk"])).clip(5,97).round(1)
    def drv(r):
        d=[]
        if r["engagement"]<=2.8: d.append("Low engagement")
        if r["comp_gap_pct"]<=-8: d.append("Below market pay")
        if r["years_since_promo"]>=3.5: d.append("Promotion stagnation")
        if r["tenure_days"]<365: d.append("Early tenure")
        return ", ".join(d[:2]) if d else "General risk pattern"
    df["top_driver"] = df.apply(drv,axis=1)
    today_q = pd.Timestamp("2026-04-10").to_period("Q")
    quarters = pd.period_range(end=today_q,periods=6,freq="Q")
    trend=[]
    for q in quarters:
        exits_q = df[(df["status"]=="Exited")&(df["exit_date"]>=q.start_time)&(df["exit_date"]<=q.end_time)]
        base = df[df["hire_date"]<=q.end_time]
        trend.append({"quarter":str(q),"exits":len(exits_q),"rate":round(len(exits_q)/max(len(base),1)*100,1)})
    return df, df[df["status"]=="Active"].copy(), df[df["status"]=="Exited"].copy(), pd.DataFrame(trend)

df, df_a, df_x, df_trend = load()
companies = ["Elite Marine A/C","Spot Zero Reverse Osmosis","Southern Marine Supply"]

# SIDEBAR
with st.sidebar:
    st.markdown("""<div style='padding:0.4rem 0 1rem;'>
        <div style='font-family:Space Grotesk,sans-serif;font-size:1rem;font-weight:700;color:#0D1F3C;'>⚓ Elite Marine Group</div>
        <div style='font-size:0.66rem;color:#5A6E85;text-transform:uppercase;letter-spacing:0.1em;'>HR Executive Dashboard</div>
    </div>""",unsafe_allow_html=True)
    st.markdown("---")
    sel_co   = st.multiselect("Company", companies, default=companies)
    all_dept = sorted(df_a[df_a["company"].isin(sel_co)]["department"].unique())
    sel_dept = st.multiselect("Department", all_dept, default=all_dept)
    risk_thr = st.slider("High-risk threshold", 30, 80, 40)
    show_n   = st.slider("Table rows", 10, 30, 15, 5)

ma = df_a["company"].isin(sel_co) & df_a["department"].isin(sel_dept)
mx = df_x["company"].isin(sel_co) & df_x["department"].isin(sel_dept)
df_f  = df_a[ma].copy()
df_xf = df_x[mx].copy()

active_hc  = len(df_f)
exit_cnt   = len(df_xf)
total_hc   = active_hc + exit_cnt
attr_rate  = round(exit_cnt/max(total_hc,1)*100,1)

df_xf_dated = df_xf.copy()
df_xf_dated["days_to_exit"] = (df_xf_dated["exit_date"] - df_xf_dated["hire_date"]).dt.days
early_exits  = int((df_xf_dated["days_to_exit"]<365).sum())
early_share  = round(early_exits/max(exit_cnt,1)*100,1)
avg_eng      = round(df_f["engagement"].mean(),2) if active_hc else 0
avg_sal      = int(df_f["salary"].mean()) if active_hc else 0
high_risk    = int((df_f["flight_risk_score"]>=risk_thr).sum())
below_mkt    = int((df_f["comp_gap_pct"]<-8).sum())
stagnant     = int((df_f["years_since_promo"]>3.5).sum())

# HEADER
L,R = st.columns([3,1])
with L:
    st.markdown("""<div class='pg-eye'>People Operations · Executive View</div>
    <div class='pg-title'>HR Dashboard — Elite Marine Group</div>
    <div class='pg-sub'>Elite Marine A/C &nbsp;·&nbsp; Spot Zero Reverse Osmosis &nbsp;·&nbsp; Southern Marine Supply</div>""",unsafe_allow_html=True)
with R:
    st.markdown(f"""<div style='text-align:right;padding-top:0.4rem;'>
        <div style='display:inline-block;background:{P["surface2"]};border:1px solid {P["border"]};border-radius:999px;padding:0.28rem 0.75rem;font-size:0.7rem;color:{P["muted"]};'>⚓ {active_hc} ACTIVE EMPLOYEES</div>
        <div style='margin-top:0.45rem;'><span style='background:{P["danger"]}18;border:1px solid {P["danger"]}33;border-radius:8px;padding:0.28rem 0.65rem;font-size:0.74rem;color:{P["danger"]};font-weight:700;'>⚠ {high_risk} HIGH-RISK</span></div>
    </div>""",unsafe_allow_html=True)
st.markdown("---")

tabs = st.tabs(["⚓ Snapshot","🏢 By Company","👥 Workforce","⚠ Retention Risk","💰 Compensation","📋 Signals","📖 How to Read This"])

# ── TAB 1: SNAPSHOT ──
with tabs[0]:
    st.markdown(sec("01 / SNAPSHOT","Organization Health at a Glance","Key metrics across all three companies."),unsafe_allow_html=True)
    c1,c2,c3,c4,c5 = st.columns(5)
    with c1: st.markdown(kpi("👥 Active Headcount",f"{active_hc}","Across all companies"),unsafe_allow_html=True)
    with c2: st.markdown(kpi("📉 Attrition Rate",f"{attr_rate}%","Active + exited",P["danger"] if attr_rate>18 else None),unsafe_allow_html=True)
    with c3: st.markdown(kpi("🚨 Year-1 Exit Share",f"{early_share}%","Exits within first 12 months",P["warning"] if early_share>40 else None),unsafe_allow_html=True)
    with c4: st.markdown(kpi("💬 Avg Engagement",f"{avg_eng}/5.0","Active employees"),unsafe_allow_html=True)
    with c5: st.markdown(kpi("💰 Avg Salary",f"${avg_sal:,.0f}","Active workforce"),unsafe_allow_html=True)
    st.markdown("<br>",unsafe_allow_html=True)
    a,b = st.columns([3,2])
    with a:
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=df_trend["quarter"],y=df_trend["rate"],mode="lines+markers",name="Attrition %",
            line=dict(color=P["navy"],width=2.5),marker=dict(size=8,color=P["navy"])))
        fig.add_hline(y=15,line_dash="dot",line_color=P["warning"],annotation_text="Watch 15%")
        th(fig,280); fig.update_layout(title="Attrition Trend by Quarter")
        st.plotly_chart(fig,use_container_width=True)
    with b:
        fig=go.Figure(go.Histogram(x=df_f["engagement"],nbinsx=14,marker_color=P["teal"],opacity=0.85))
        fig.add_vline(x=avg_eng,line_dash="solid",line_color=P["warning"],annotation_text=f"Avg {avg_eng}")
        fig.add_vline(x=3.5,line_dash="dot",line_color=P["success"],annotation_text="Target")
        th(fig,280,False); fig.update_layout(title="Engagement Distribution")
        st.plotly_chart(fig,use_container_width=True)
    d1,d2,d3 = st.columns(3)
    with d1: st.markdown(kpi("🔺 High Flight Risk",f"{high_risk}",f"Score ≥ {risk_thr}",P["danger"]),unsafe_allow_html=True)
    with d2: st.markdown(kpi("📉 Below Market",f"{below_mkt}",">8% below market salary",P["warning"]),unsafe_allow_html=True)
    with d3: st.markdown(kpi("⏳ Promotion Stagnation",f"{stagnant}","3.5+ years without promotion",P["purple"]),unsafe_allow_html=True)

# ── TAB 2: BY COMPANY ──
with tabs[1]:
    st.markdown(sec("02 / COMPANY VIEW","Side-by-Side Comparison","Headcount, attrition, engagement, and pay gap per entity."),unsafe_allow_html=True)
    rows_co=[]
    for co in companies:
        ac=df_a[df_a["company"]==co]; ex=df_x[df_x["company"]==co]
        tot=len(ac)+len(ex)
        rows_co.append({"Company":co,"Active":len(ac),"Exits":len(ex),
            "Attrition %":round(len(ex)/max(tot,1)*100,1),
            "Avg Engagement":round(ac["engagement"].mean(),2) if len(ac) else 0,
            "Avg Salary":int(ac["salary"].mean()) if len(ac) else 0,
            "Avg Comp Gap %":round(ac["comp_gap_pct"].mean(),1) if len(ac) else 0,
            "High Risk":int((ac["flight_risk_score"]>=risk_thr).sum())})
    st.dataframe(pd.DataFrame(rows_co),use_container_width=True,hide_index=True)
    st.markdown("<br>",unsafe_allow_html=True)
    col_map=[P["navy"],P["teal"],P["blue"]]
    c1,c2=st.columns(2)
    with c1:
        fig=go.Figure()
        for co,col in zip(companies,col_map):
            sub=df_f[df_f["company"]==co]["engagement"]
            if len(sub): fig.add_trace(go.Box(y=sub,name=co.split()[0],marker_color=col,boxmean=True))
        th(fig,320); fig.update_layout(title="Engagement by Company",yaxis_title="Score (1–5)")
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        df_co2=pd.DataFrame(rows_co)
        fig=go.Figure(go.Bar(x=df_co2["Company"].str.split().str[0],y=df_co2["Attrition %"],
            marker_color=[P["danger"] if x>20 else P["warning"] if x>12 else P["success"] for x in df_co2["Attrition %"]],
            text=[f"{x}%" for x in df_co2["Attrition %"]],textposition="outside"))
        fig.add_hline(y=15,line_dash="dot",line_color=P["warning"],annotation_text="Target ≤15%")
        th(fig,320,False); fig.update_layout(title="Attrition Rate by Company",yaxis_title="%")
        st.plotly_chart(fig,use_container_width=True)
    c3,c4=st.columns(2)
    with c3:
        fig=go.Figure()
        for co,col in zip(companies,col_map):
            sub=df_xf[df_xf["company"]==co].copy()
            sub["dte"]=(sub["exit_date"]-sub["hire_date"]).dt.days/365
            if len(sub): fig.add_trace(go.Histogram(x=sub["dte"],name=co.split()[0],marker_color=col,opacity=0.72,nbinsx=8))
        th(fig,300); fig.update_layout(title="Exit Tenure Distribution by Company",xaxis_title="Tenure at Exit (Years)",barmode="overlay")
        st.plotly_chart(fig,use_container_width=True)
    with c4:
        fig=go.Figure()
        for co,col in zip(companies,col_map):
            sub=df_a[df_a["company"]==co]
            depts=sub["department"].value_counts()
            if len(depts): fig.add_trace(go.Bar(name=co.split()[0],x=depts.index,y=depts.values,marker_color=col))
        th(fig,300); fig.update_layout(title="Headcount by Department × Company",barmode="group",xaxis_tickangle=-30)
        st.plotly_chart(fig,use_container_width=True)

# ── TAB 3: WORKFORCE ──
with tabs[2]:
    st.markdown(sec("03 / WORKFORCE","Composition & Tenure","Role mix, level distribution, and tenure patterns."),unsafe_allow_html=True)
    c1,c2=st.columns(2)
    with c1:
        dept_hc=df_f.groupby("department").size().reset_index(name="n").sort_values("n")
        fig=go.Figure(go.Bar(x=dept_hc["n"],y=dept_hc["department"],orientation="h",
            marker_color=P["navy"],text=dept_hc["n"],textposition="outside"))
        th(fig,380,False); fig.update_layout(title="Headcount by Department")
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        lvl_order=["Operations","Admin","Sales","Technical","Technician I","Technician II","Lead","Senior","Manager"]
        lc=df_f["level"].value_counts().reindex(lvl_order).dropna()
        fig=go.Figure(go.Bar(x=lc.values,y=lc.index,orientation="h",
            marker_color=[P["navy"] if any(x in l for x in ["Manager","Senior","Lead"]) else P["teal"] for l in lc.index],
            text=lc.astype(int),textposition="outside"))
        th(fig,380,False); fig.update_layout(title="Level Distribution")
        st.plotly_chart(fig,use_container_width=True)
    c3,c4=st.columns(2)
    with c3:
        fig=go.Figure(go.Histogram(x=df_f["salary"]/1000,nbinsx=18,marker_color=P["blue"],opacity=0.85))
        fig.add_vline(x=df_f["salary"].median()/1000,line_dash="dot",line_color=P["warning"],annotation_text="Median")
        th(fig,300,False); fig.update_layout(title="Salary Distribution ($K)",xaxis_title="Annual Salary ($K)")
        st.plotly_chart(fig,use_container_width=True)
    with c4:
        fig=go.Figure()
        for co,col in zip(companies,col_map):
            sub=df_f[df_f["company"]==co]["tenure_years"]
            if len(sub): fig.add_trace(go.Box(y=sub,name=co.split()[0],marker_color=col,boxmean=True))
        th(fig,300); fig.update_layout(title="Tenure by Company (Years)",yaxis_title="Years")
        st.plotly_chart(fig,use_container_width=True)
    st.markdown(sec("","Manager Scorecard","Team size, engagement, and risk by manager."),unsafe_allow_html=True)
    mgr=df_f.groupby(["manager","company"]).agg(team_size=("emp_id","count"),
        avg_eng=("engagement","mean"),avg_risk=("flight_risk_score","mean"),
        hr=("flight_risk_score",lambda x:int((x>=risk_thr).sum())),
        avg_gap=("comp_gap_pct","mean")).reset_index()
    em=df_xf.groupby("manager").size().reset_index(name="exits")
    mgr=mgr.merge(em,on="manager",how="left").fillna({"exits":0})
    mgr["exits"]=mgr["exits"].astype(int)
    mgr["attr_%"]=(mgr["exits"]/(mgr["team_size"]+mgr["exits"])*100).round(1)
    mgr=mgr.rename(columns={"manager":"Manager","company":"Company","team_size":"Team","avg_eng":"Engagement",
        "avg_risk":"Avg Risk","hr":"High-Risk HC","exits":"Exits","attr_%":"Attrition %","avg_gap":"Comp Gap %"})
    mgr["Engagement"]=mgr["Engagement"].round(2); mgr["Avg Risk"]=mgr["Avg Risk"].round(1); mgr["Comp Gap %"]=mgr["Comp Gap %"].round(1)
    st.dataframe(mgr.sort_values("Avg Risk",ascending=False).head(show_n),use_container_width=True,hide_index=True)

# ── TAB 4: RETENTION RISK ──
with tabs[3]:
    st.markdown(sec("04 / RETENTION RISK","Flight Risk & Attrition Patterns","Where active risk is pooling and why people are leaving."),unsafe_allow_html=True)
    c1,c2=st.columns([3,2])
    with c1:
        df_f["tenure_bucket"]=pd.cut(df_f["tenure_days"],bins=[0,90,180,365,730,1460,9999],
            labels=["<3m","3–6m","6–12m","1–2y","2–4y","4y+"],include_lowest=True)
        hc=["<3m","3–6m","6–12m","1–2y","2–4y","4y+"]
        rh=(df_f.groupby(["department","tenure_bucket"],observed=True)["flight_risk_score"]
            .mean().round(1).unstack(fill_value=0).reindex(columns=hc))
        fig=go.Figure(go.Heatmap(z=rh.values,x=rh.columns,y=rh.index,text=rh.values,texttemplate="%{text}",
            colorscale=[[0,"#EEF2F7"],[0.4,P["warning"]],[1,P["danger"]]],colorbar=dict(title="Avg Risk")))
        th(fig,400,False); fig.update_layout(title="Flight Risk Heatmap — Dept × Tenure")
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        df_xf_dated2=df_xf.copy()
        df_xf_dated2["dte"]=(df_xf_dated2["exit_date"]-df_xf_dated2["hire_date"]).dt.days
        early=df_xf_dated2[df_xf_dated2["dte"]<365].groupby("department").size().reset_index(name="n").sort_values("n")
        fig=go.Figure(go.Bar(x=early["n"],y=early["department"],orientation="h",
            marker_color=[P["danger"] if x>=3 else P["warning"] for x in early["n"]],
            text=early["n"],textposition="outside"))
        th(fig,400,False); fig.update_layout(title="Year-1 Exits by Department",xaxis_title="# Exits")
        st.plotly_chart(fig,use_container_width=True)
    c3,c4=st.columns(2)
    with c3:
        fig=go.Figure(go.Histogram(x=df_f["flight_risk_score"],nbinsx=18,marker_color=P["navy"]))
        fig.add_vrect(x0=risk_thr,x1=100,fillcolor=P["danger"],opacity=0.07,line_width=0,annotation_text="High-risk zone")
        th(fig,300,False); fig.update_layout(title="Flight Risk Score Distribution")
        st.plotly_chart(fig,use_container_width=True)
    with c4:
        dr=df_f.groupby("department")["flight_risk_score"].mean().reset_index().sort_values("flight_risk_score")
        fig=go.Figure(go.Bar(x=dr["flight_risk_score"],y=dr["department"],orientation="h",
            marker_color=dr["flight_risk_score"],
            marker_colorscale=[[0,P["success"]],[0.45,P["warning"]],[1,P["danger"]]],
            text=dr["flight_risk_score"].round(1),textposition="outside"))
        th(fig,300,False); fig.update_layout(title="Avg Flight Risk by Department")
        st.plotly_chart(fig,use_container_width=True)
    st.markdown(sec("","High-Risk Employee Detail",f"Employees scoring ≥ {risk_thr} — sorted by risk."),unsafe_allow_html=True)
    hr_tbl=(df_f[df_f["flight_risk_score"]>=risk_thr].sort_values("flight_risk_score",ascending=False)
        [["emp_id","company","department","job_title","manager","tenure_years","engagement","years_since_promo","comp_gap_pct","flight_risk_score","top_driver"]]
        .rename(columns={"emp_id":"ID","company":"Company","department":"Dept","job_title":"Role",
            "manager":"Manager","tenure_years":"Tenure (Yrs)","engagement":"Engagement",
            "years_since_promo":"Yrs Since Promo","comp_gap_pct":"Comp Gap %",
            "flight_risk_score":"Risk Score","top_driver":"Primary Driver"}))
    st.dataframe(hr_tbl.head(show_n),use_container_width=True,hide_index=True)

# ── TAB 5: COMPENSATION ──
with tabs[4]:
    st.markdown(sec("05 / COMPENSATION","Market Alignment","Where pay pressure is driving flight risk."),unsafe_allow_html=True)
    c1,c2=st.columns(2)
    with c1:
        lc2=df_f.groupby("level").agg(avg_sal=("salary","mean"),avg_mkt=("market_salary","mean")).reset_index()
        lc2["gap"]=((lc2["avg_sal"]-lc2["avg_mkt"])/lc2["avg_mkt"]*100).round(1)
        fig=go.Figure()
        fig.add_trace(go.Bar(name="Actual Avg",x=lc2["level"],y=lc2["avg_sal"]/1000,marker_color=P["navy"]))
        fig.add_trace(go.Scatter(name="Market",x=lc2["level"],y=lc2["avg_mkt"]/1000,mode="lines+markers",line=dict(color=P["warning"],dash="dot")))
        th(fig,340); fig.update_layout(title="Salary vs Market by Level",yaxis_title="$K",barmode="group")
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        dg=df_f.groupby("department")["comp_gap_pct"].mean().reset_index().sort_values("comp_gap_pct")
        fig=go.Figure(go.Bar(x=dg["comp_gap_pct"],y=dg["department"],orientation="h",
            marker_color=[P["danger"] if x<-8 else P["warning"] if x<0 else P["success"] for x in dg["comp_gap_pct"]],
            text=[f"{x:+.1f}%" for x in dg["comp_gap_pct"]],textposition="outside"))
        fig.add_vline(x=0,line_color=P["muted"]); fig.add_vline(x=-8,line_dash="dot",line_color=P["danger"],annotation_text="-8% alert")
        th(fig,340,False); fig.update_layout(title="Avg Comp Gap by Department")
        st.plotly_chart(fig,use_container_width=True)
    c3,c4=st.columns(2)
    with c3:
        co_gap=pd.DataFrame(rows_co)[["Company","Avg Comp Gap %"]]
        fig=go.Figure(go.Bar(x=co_gap["Company"].str.split().str[0],y=co_gap["Avg Comp Gap %"],
            marker_color=[P["danger"] if x<-8 else P["warning"] if x<0 else P["success"] for x in co_gap["Avg Comp Gap %"]],
            text=[f"{x:+.1f}%" for x in co_gap["Avg Comp Gap %"]],textposition="outside"))
        fig.add_hline(y=-8,line_dash="dot",line_color=P["danger"],annotation_text="-8%")
        th(fig,300,False); fig.update_layout(title="Avg Comp Gap by Company",yaxis_title="% vs Market")
        st.plotly_chart(fig,use_container_width=True)
    with c4:
        fig=go.Figure(go.Scatter(x=df_f["comp_gap_pct"],y=df_f["flight_risk_score"],mode="markers",
            marker=dict(color=[COMPANY_COLORS.get(c,P["blue"]) for c in df_f["company"]],size=9,opacity=0.75),
            text=df_f["company"],
            hovertemplate="Comp Gap: %{x:.1f}%<br>Risk: %{y:.1f}<br>%{text}<extra></extra>"))
        fig.add_vline(x=-8,line_dash="dot",line_color=P["danger"],annotation_text="-8%")
        th(fig,300,False); fig.update_layout(title="Comp Gap vs Flight Risk",xaxis_title="Comp Gap %",yaxis_title="Flight Risk Score")
        st.plotly_chart(fig,use_container_width=True)
    st.markdown(sec("","Employees Below Market","Roles most at risk from pay pressure."),unsafe_allow_html=True)
    bm=(df_f[df_f["comp_gap_pct"]<-8].sort_values("comp_gap_pct")
        [["emp_id","company","department","job_title","level","salary","market_salary","comp_gap_pct","flight_risk_score"]]
        .rename(columns={"emp_id":"ID","company":"Company","department":"Dept","job_title":"Role",
            "level":"Level","salary":"Salary","market_salary":"Market","comp_gap_pct":"Gap %","flight_risk_score":"Risk Score"}))
    st.dataframe(bm.head(show_n),use_container_width=True,hide_index=True)

# ── TAB 6: SIGNALS ──
with tabs[5]:
    st.markdown(sec("06 / SIGNALS","Executive Alerts & Action Plan","The most important people issues right now."),unsafe_allow_html=True)
    signals=[]
    if attr_rate>18: signals.append(("c",f"Overall attrition is {attr_rate}% — above acceptable range","At this rate the business is replacing nearly 1 in 5 people per year. That has a direct cost in recruiting, training, and operational disruption. Fix hiring quality and early onboarding first."))
    if early_share>35: signals.append(("c",f"{early_share}% of exits happen in the first 12 months","This is a new-hire failure pattern — not a general morale issue. It points to role clarity problems, onboarding gaps, or manager fit issues. The problem starts before the employee fully lands."))
    low_eng=[co for co in companies if df_a[df_a["company"]==co]["engagement"].mean()<3.2]
    if low_eng: signals.append(("c",f"Low engagement in: {', '.join([c.split()[0] for c in low_eng])}","Engagement below 3.2 is an operational risk. It shows up as lower productivity, more callouts, and more exits. Start with skip-level conversations to find what managers are missing."))
    if below_mkt>5: signals.append(("w",f"{below_mkt} active employees are more than 8% below market","Below-market pay is the easiest problem to identify and one of the hardest to recover from once someone is already looking. Prioritize field technicians and logistics roles where the market is moving fast."))
    stag_d=df_f.groupby("department")["years_since_promo"].mean()
    stag_d=stag_d[stag_d>3.5]
    if not stag_d.empty: signals.append(("w",f"Promotion stagnation in: {', '.join(stag_d.index.tolist())}","When people stop moving, they start looking. Run a quick review for anyone 3+ years without a change in role or title."))
    hi_exit=df_xf_dated2[df_xf_dated2["dte"]<365].groupby("department").size()
    hi_exit=hi_exit[hi_exit>=3]
    if not hi_exit.empty: signals.append(("w",f"High year-1 exit concentration in: {', '.join(hi_exit.index.tolist())}","Check if exits are tied to a specific manager, a pay issue, or a role setup that isn't working."))
    for co in companies:
        sub=df_a[df_a["company"]==co]
        if len(sub)>0 and sub["engagement"].mean()>=3.8:
            signals.append(("i",f"{co.split()[0]} has strong engagement — protect it","High engagement is fragile. Understand what's driving it and make sure it doesn't get disrupted during growth."))
            break
    signals.sort(key=lambda x:{"c":0,"w":1,"i":2}[x[0]])
    L2,R2=st.columns([3,1])
    with L2:
        for lvl,title,desc in signals:
            st.markdown(alrt(title,desc,lvl),unsafe_allow_html=True)
    with R2:
        crit=sum(1 for s in signals if s[0]=="c")
        warn=sum(1 for s in signals if s[0]=="w")
        info=sum(1 for s in signals if s[0]=="i")
        st.markdown(kpi("🔴 Critical",str(crit),"Act now",P["danger"]),unsafe_allow_html=True)
        st.markdown("<br>",unsafe_allow_html=True)
        st.markdown(kpi("🟡 Warning",str(warn),"Monitor & intervene",P["warning"]),unsafe_allow_html=True)
        st.markdown("<br>",unsafe_allow_html=True)
        st.markdown(kpi("🔵 Info",str(info),"Strengths to protect",P["teal"]),unsafe_allow_html=True)
    st.markdown("---")
    st.markdown(sec("","Action Plan","Priority actions for the next 90 days."),unsafe_allow_html=True)
    actions=pd.DataFrame([
        ["P0","HR + Operations","Fix payroll accuracy and ownership across all three companies","Week 1","Critical"],
        ["P0","HR + Hiring Managers","Stop reactive hiring — define what each open role needs in 90 days","Week 1–2","High"],
        ["P0","HR + Managers","Address year-1 exit pattern — improve onboarding structure","Days 1–30","High"],
        ["P1","HR + Leadership","Comp review for employees >8% below market — prioritize field roles","Days 30–60","High"],
        ["P1","HR + Dept Heads","Promotion review for anyone 3+ years without movement","Days 30–60","High"],
        ["P1","HR","Build hiring pipelines: trade schools, referrals, industry networks","Days 30–60","Medium"],
        ["P2","HR + All Managers","Standardize onboarding across all three companies","Days 60–90","Medium"],
        ["P2","HR","Establish weekly hiring review and monthly people snapshot","Days 60–90","Medium"],
    ],columns=["Priority","Owner","Action","Timeline","Impact"])
    st.dataframe(actions,use_container_width=True,hide_index=True)

# ── TAB 7: HOW TO READ THIS ──
with tabs[6]:
    st.markdown(sec("07 / EXECUTIVE GUIDE","How to Read This Dashboard","One-page overview for leadership."),unsafe_allow_html=True)
    st.markdown("""
    <div class='guide-box'>
        <div class='guide-h'>⚓ What This Dashboard Is</div>
        <div class='guide-body'>
        This dashboard gives leadership a real-time view of people health across all three companies —
        <strong>Elite Marine A/C</strong>, <strong>Spot Zero Reverse Osmosis</strong>, and <strong>Southern Marine Supply</strong>.
        It was built to answer the questions that matter most during a period of fast growth:
        Are we losing people? Are we paying competitively? Are we hiring the right way?
        And where do we need to act right now?
        <br><br>
        The data covers <strong>active employees and recent exits</strong>. All metrics update automatically
        when filters are applied in the sidebar.
        </div>
    </div>
    """,unsafe_allow_html=True)

    c1,c2=st.columns(2)
    with c1:
        st.markdown("""
        <div class='guide-box'>
            <div class='guide-h'>📊 The Six Sections</div>
            <div class='guide-body'>
            <strong>Snapshot</strong> — The one-page view. Start here. Five KPIs and two charts that tell you if the business is healthy or under stress.<br><br>
            <strong>By Company</strong> — Compares all three companies side by side. Useful for spotting which entity needs the most attention.<br><br>
            <strong>Workforce</strong> — Who we have, what roles, how long they've been here, and how managers are performing.<br><br>
            <strong>Retention Risk</strong> — Where are we most likely to lose people? The heatmap shows risk by department and tenure. The detail table names the individuals.<br><br>
            <strong>Compensation</strong> — Are we paying competitively? Every department and company shown against market benchmarks.<br><br>
            <strong>Signals</strong> — The dashboard's conclusions. Automated alerts ranked by urgency, plus a 90-day action plan.
            </div>
        </div>
        """,unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class='guide-box'>
            <div class='guide-h'>🔢 Key Metrics Explained</div>
            <div class='guide-body'>
            <strong>Flight Risk Score (0–100)</strong><br>
            A composite score calculated from four factors:
            engagement level (30%), time since last promotion (22%),
            how far below market pay (20%), and tenure in role (18%).
            <span class='pill pill-r'>≥ 60 Critical</span>
            <span class='pill pill-y'>40–59 Watch</span>
            <span class='pill pill-g'>&lt; 40 Healthy</span>
            <br><br>
            <strong>Attrition Rate</strong><br>
            Total exits ÷ total headcount (active + exited). A healthy rate for operational companies in the marine industry is <strong>12–15%</strong>. Above 20% signals a systemic problem.<br><br>
            <strong>Year-1 Exit Share</strong><br>
            The % of all exits that happen within the first 12 months. If this is above 40%, the problem is onboarding and hiring fit — not general morale.<br><br>
            <strong>Comp Gap %</strong><br>
            How much above or below market each role is paid. Below <strong>–8%</strong> is a retention risk. Below <strong>–15%</strong> is urgent.
            </div>
        </div>
        """,unsafe_allow_html=True)

    st.markdown("""
    <div class='guide-box'>
        <div class='guide-h'>🎛️ How to Use the Filters</div>
        <div class='guide-body'>
        The sidebar on the left controls everything you see. You can filter by <strong>Company</strong>,
        <strong>Department</strong>, and adjust the <strong>High-Risk Threshold</strong> (default: 40).
        <br><br>
        <strong>To view one company only:</strong> deselect the other two in the Company filter.
        Every chart and metric will update to show only that entity.<br><br>
        <strong>To find your most urgent retention problems:</strong> go to the Retention Risk tab,
        lower the threshold slider to 35, and review the High-Risk Employee Detail table.
        Each row includes the primary reason for that person's risk score.<br><br>
        <strong>To review pay competitiveness:</strong> go to the Compensation tab and look at the
        Comp Gap by Department chart. Any bar extending past –8% needs attention.
        </div>
    </div>
    """,unsafe_allow_html=True)

    st.markdown(f"""
    <div class='guide-box'>
        <div class='guide-h'>⚠️ How to Read the Signals Tab</div>
        <div class='guide-body'>
        The Signals tab is the dashboard's most actionable section. It automatically identifies the
        most important issues based on the data and ranks them by urgency:<br><br>
        <span class='pill pill-r'>🔴 Critical</span> Requires immediate leadership attention — these are issues that are already costing the business.<br><br>
        <span class='pill pill-y'>🟡 Warning</span> Trending in the wrong direction — act within 30 days before they become critical.<br><br>
        <span class='pill pill-g'>🔵 Info</span> Positive signals worth protecting — usually strong engagement in a specific team or company.<br><br>
        Below the alerts is a prioritized <strong>Action Plan</strong> tied directly to the signals —
        each action has a clear owner, timeline, and priority level.
        </div>
    </div>
    """,unsafe_allow_html=True)

    st.markdown(f"""
    <div style='text-align:center;padding:1rem 0 0.5rem;font-size:0.78rem;color:{P["muted"]};'>
        Built for Elite Marine Group · HR Executive Dashboard · {datetime.today().strftime('%B %d, %Y')}
    </div>
    """,unsafe_allow_html=True)

st.markdown(f"""<hr><div style='text-align:center;padding:0.7rem 0;'>
    <div style='font-size:0.68rem;color:{P["muted"]};font-family:monospace;'>
        ⚓ Elite Marine Group · HR Dashboard · {datetime.today().strftime('%B %d, %Y')}
    </div></div>""",unsafe_allow_html=True)
