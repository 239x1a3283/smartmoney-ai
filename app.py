import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------- PAGE CONFIG --------------------
st.set_page_config(page_title="SmartMoney AI 🚀", layout="wide")

# -------------------- FIXED CSS --------------------
st.markdown("""
<style>

/* GLOBAL */
html, body, [class*="css"] {
    font-family: 'Segoe UI', sans-serif;
}

/* BACKGROUND */
.stApp {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    color: white;
}

/* METRIC CARDS */
div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.08);
    padding: 15px;
    border-radius: 15px;
    border: 1px solid rgba(255,255,255,0.1);
    backdrop-filter: blur(12px);
    transition: 0.3s;
}
div[data-testid="stMetric"]:hover {
    transform: scale(1.05);
    box-shadow: 0px 0px 20px rgba(0,255,200,0.3);
}

/* HEADINGS */
h1 {
    text-align: center;
    color: #00ffd5;
}
h2, h3 {
    color: #00ffcc;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: rgba(0,0,0,0.7);
    backdrop-filter: blur(10px);
}

/* BUTTON */
.stButton>button {
    width: 100%;
    border-radius: 10px;
    height: 3em;
    font-weight: bold;
    background: linear-gradient(90deg,#00ffcc,#00b3ff);
    color: black;
    border: none;
}
.stButton>button:hover {
    transform: scale(1.05);
    background: linear-gradient(90deg,#00b3ff,#00ffcc);
}

/* PROGRESS BAR */
.stProgress > div > div {
    background-image: linear-gradient(to right,#00ffcc,#00b3ff);
}

/* SPACING */
.block-container {
    padding-top: 2rem;
}

</style>
""", unsafe_allow_html=True)

# -------------------- CALCULATION --------------------
@st.cache_data
def calculate(age, salary, expenses, savings, horizon, growth, loan):

    if salary <= 0 or expenses >= salary:
        return None

    monthly = salary - expenses - (loan/12)
    rate = (monthly / salary) * 100

    equity = max(30, min(90, 110 - age * 0.8))
    debt = 100 - equity

    annual_return = (equity*0.12 + debt*0.072)/100

    current = savings
    monthly_save = monthly
    history = []

    for year in range(horizon):
        for m in range(12):
            current = current * (1 + annual_return/12) + monthly_save
        history.append(current)
        monthly_save *= (1 + growth/100)

    return monthly, rate, equity, debt, annual_return, current, history

# -------------------- HEADER --------------------
st.markdown("<h1>💰 SmartMoney AI PRO</h1>", unsafe_allow_html=True)
st.caption("🚀 Financial Decision Engine")

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.header("👤 User Profile")

    age = st.number_input("Age",18,80)
    salary = st.number_input("Monthly Salary ₹",0.0)
    expenses = st.number_input("Expenses ₹",0.0)
    savings = st.number_input("Savings ₹",0.0)

    horizon = st.slider("Years",1,40,10)
    growth = st.slider("Income Growth %",0,15,5)

    st.divider()
    goal = st.number_input("Goal Amount ₹",0.0)
    inflation = st.slider("Inflation %",3,10,6)

    loan = st.number_input("Loan ₹",0.0)
    emergency = st.slider("Emergency (months)",0,12,3)

    run = st.button("🚀 Analyze")

# -------------------- MAIN --------------------
if run:

    result = calculate(age,salary,expenses,savings,horizon,growth,loan)

    if not result:
        st.error("❌ Invalid inputs")
    else:

        monthly, rate, equity, debt, ret, corpus, history = result

        # METRICS
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Health",f"{round(rate*2,1)}%")
        c2.metric("Savings",f"₹{monthly:,.0f}")
        c3.metric("Return",f"{round(ret*100,1)}%")
        c4.metric("Future Corpus",f"₹{corpus:,.0f}")

        # GOAL
        future_goal = goal*((1+inflation/100)**horizon)
        progress = (corpus/future_goal)*100 if future_goal>0 else 0

        st.subheader("🎯 Goal Tracker")
        st.progress(min(progress/100,1.0))
        st.write(f"{round(progress,1)}% achieved")

        # ALERTS
        if rate < 20:
            st.warning("⚠️ Increase savings")
        if loan > salary*6:
            st.error("🚨 High debt")

        # PIE
        st.subheader("📊 Portfolio")
        df = pd.DataFrame({"Type":["Equity","Debt"],"Value":[equity,debt]})
        st.plotly_chart(px.pie(df,values="Value",names="Type"))

        # GROWTH
        st.subheader("📈 Wealth Growth")
        df2 = pd.DataFrame({"Year":list(range(1,horizon+1)),"Wealth":history})
        st.plotly_chart(px.line(df2,x="Year",y="Wealth",markers=True))

        # EXPENSE
        st.subheader("💸 Expense Breakdown")
        df3 = pd.DataFrame({
            "Category":["Expenses","Savings","Loan"],
            "Amount":[expenses,monthly,loan/12]
        })
        st.plotly_chart(px.bar(df3,x="Category",y="Amount"))

        # EMERGENCY
        st.subheader("🚨 Emergency Fund")
        need = expenses*emergency
        if savings >= need:
            st.success("Good emergency fund")
        else:
            st.error(f"Need ₹{round(need-savings,0):,} more")

        # SCENARIO
        st.subheader("⚡ Scenario Simulation")
        inc = st.slider("Increase Savings %",0,100,20)

        sim = savings
        new_m = monthly*(1+inc/100)

        for y in range(horizon):
            for m in range(12):
                sim = sim*(1+ret/12)+new_m

        st.write(f"Future: ₹{round(sim,0):,}")

        # FIRE
        st.subheader("🔥 FIRE")
        fire = expenses*12*25
        years = (fire-savings)/(monthly*12) if monthly>0 else 0
        st.write(f"Target ₹{round(fire,0):,}")
        st.write(f"{round(years,1)} years")

        # NET
        st.subheader("💰 Net Worth")
        st.write(f"₹{savings-loan:,.0f}")

        # RATING
        st.subheader("🏆 Rating")
        if rate*2 > 80:
            st.success("A+")
        elif rate*2 > 60:
            st.info("B")
        else:
            st.warning("C")

st.caption("⚠️ Educational purpose only")