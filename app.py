
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Wholewise",
    page_icon="🌿",
    layout="wide"
)


from firebase_helpers import firebase_auth, save_checkin, load_checkins, save_daily_activity, load_daily_activities

# ---------- USER AUTHENTICATION ----------

if "user" not in st.session_state:
    st.title("Welcome to Wholewise 🌿")
    st.write("Sign in or create an account to begin your weekly check-in.")

    auth_choice = st.radio(
        "Choose an option",
        ["Log in", "Create account"],
        horizontal=True
    )

    with st.form("authentication_form"):
        email = st.text_input("Email address")
        password = st.text_input("Password", type="password")

        auth_submit = st.form_submit_button(
            auth_choice,
            use_container_width=True
        )

    if auth_submit:
        if not email or not password:
            st.warning("Please enter both your email and password.")
        elif len(password) < 6:
            st.warning("Your password must be at least 6 characters.")
        else:
            try:
                action = "login" if auth_choice == "Log in" else "signup"

                with st.spinner("Connecting to Wholewise..."):
                    user = firebase_auth(action, email, password)

                st.session_state["user"] = user
                st.success("Account connected successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Authentication failed: {e}")

    st.stop()

st.sidebar.write(f"Signed in as {st.session_state['user']['email']}")

if st.sidebar.button("Log out"):
    del st.session_state["user"]
    st.rerun()


# ---------- DAILY ACTIVITY JOURNAL ----------

st.divider()
st.header("Your Daily Activity Journal")
st.write("Keep track of the activities that make up your day.")

with st.form("daily_activity_form", clear_on_submit=True):

    activity_name = st.text_input(
        "What did you do?",
        placeholder="e.g. Studied economics"
    )

    duration = st.number_input(
        "How long did it take? (hours)",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    activity_category = st.selectbox(
        "Which area does this activity belong to?",
        [
            "Education & Career",
            "Health & Wellbeing",
            "Relationships",
            "Personal Development",
            "Recreation & Creativity",
            "Spirituality & Purpose"
        ]
    )

    activity_date = st.date_input("Date")

    daily_submitted = st.form_submit_button("Save activity")

if daily_submitted:
    if not activity_name.strip() or duration <= 0:
        st.error("Please enter an activity and a duration greater than zero.")
    else:
        try:
            save_daily_activity(
                st.session_state["user"],
                activity_name,
                duration,
                activity_category,
                activity_date
            )
            st.success("Activity saved!")
        except Exception as e:
            st.error(f"Could not save activity: {e}")

st.subheader("Your saved activities")

try:
    activities = load_daily_activities(st.session_state["user"])

    if activities:
        for activity in activities:
            fields = activity.get("fields", {})
            name = fields.get("activityName", {}).get("stringValue", "")
            hours = fields.get("duration", {}).get("doubleValue", 0)
            category = fields.get("category", {}).get("stringValue", "")
            date = fields.get("activityDate", {}).get("stringValue", "")

            st.write(f"**{name}** — {hours} hours")
            st.caption(f"{category} · {date}")
            st.divider()
    else:
        st.info("No activities recorded yet.")

except Exception as e:
    st.error(f"Could not load activities: {e}")


# ---------- COLOURS ----------
BG = "#F8F5EF"
GREEN = "#365747"
SAGE = "#DCE8D9"
PEACH = "#F6DDD0"
LAVENDER = "#E8E0F2"
YELLOW = "#F4E8BC"
PINK = "#F2DCE1"
TEXT = "#34483D"

categories = [
    ("Education & Career", "📚", PEACH),
    ("Health & Wellbeing", "🌱", SAGE),
    ("Relationships", "💗", PINK),
    ("Personal Development", "✨", LAVENDER),
    ("Recreation & Creativity", "🎨", YELLOW),
    ("Spirituality & Purpose", "☀️", "#DDE5F2")
]

# ---------- CSS ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: #F8F5EF;
    color: #34483D;
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #365747 !important;
}

h1 {
    font-size: 54px !important;
}

p, label, span {
    color: #34483D;
}

.block-container {
    padding-top: 2rem;
    max-width: 1150px;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E9E4DA;
    padding: 20px;
    border-radius: 18px;
}

div[data-testid="stForm"] {
    background: #FFFFFF;
    padding: 24px;
    border-radius: 20px;
    border: 1px solid #E9E4DA;
}

.stButton button, .stFormSubmitButton button {
    background: #365747;
    color: white;
    border-radius: 12px;
    border: none;
    padding: 12px 22px;
    font-weight: 600;
}

.stButton button:hover, .stFormSubmitButton button:hover {
    background: #547561;
    color: white;
}

div[data-testid="stNumberInput"] input {
    background: #FAF8F3;
    border-radius: 10px;
}

hr {
    border-color: #E9E4DA;
}

.small-label {
    color: #718477;
    letter-spacing: 2px;
    font-size: 11px;
    font-weight: 700;
}

.subtitle {
    color: #718477;
    font-size: 17px;
}

.category-card {
    padding: 17px;
    border-radius: 16px;
    margin-bottom: 10px;
}

.footer {
    text-align: center;
    color: #829087;
    padding: 30px;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown('<div class="small-label">YOUR PERSONAL WEEKLY CHECK-IN</div>',
            unsafe_allow_html=True)

st.title("Wholewise")
st.markdown(
    '<div class="subtitle">Understand your week. Reconnect with what matters.</div>',
    unsafe_allow_html=True
)

st.write("")
st.write(
    "Life is made up of many different parts. "
    "Wholewise helps you pause, notice where your time goes, "
    "and reconnect with what you value."
)

st.divider()

# ---------- CHECK-IN ----------
st.header("Your week, at a glance")
st.write("Reflect on your past seven days.")

st.info(
    "Rate how important each area is to you personally, from 0 to 10. "
    "0 = Not important to me right now. 10 = Extremely important to me. "
    "There are no right or wrong answers."
)

with st.form("weekly_checkin"):

    entries = {}

    for i, (category, emoji, colour) in enumerate(categories):

        st.markdown(
            f"""
            <div class="category-card" style="background:{colour};">
                <b>{emoji} &nbsp; {category}</b>
            </div>
            """,
            unsafe_allow_html=True
        )

        c1, c2 = st.columns(2)

        with c1:
            hours = st.number_input(
                "Hours spent this week",
                min_value=0.0,
                max_value=168.0,
                value=0.0,
                step=0.5,
                key=f"hours_{i}"
            )

        with c2:
            points = st.number_input(
                "How important is this area to you?",
                min_value=0,
                max_value=10,
                value=5,
                step=1,
                key=f"points_{i}"
            )

        entries[category] = {
            "Hours": hours,
            "Importance": points
        }

    submitted = st.form_submit_button(
        "Explore my weekly overview →",
        use_container_width=True
    )

if submitted:

    data = pd.DataFrame.from_dict(entries, orient="index")
    data.index.name = "Life Area"
    data = data.reset_index()

    if data["Hours"].sum() > 168:
        st.error("Your hours exceed the 168 hours available in a week.")

    else:
        try:
            with st.spinner("Saving your weekly check-in..."):
                save_checkin(
                    st.session_state["user"],
                    data
                )

            st.session_state["weekly_data"] = data
            st.success("Your weekly check-in has been saved!")

        except Exception as e:
            st.error(f"Could not save your check-in: {e}")

# ---------- DASHBOARD ----------
if "weekly_data" in st.session_state:

    data = st.session_state["weekly_data"]

    st.divider()

    st.markdown('<div class="small-label">YOUR PERSONAL DASHBOARD</div>',
                unsafe_allow_html=True)
    st.header("A little perspective.")

    c1, c2, c3 = st.columns(3)

    c1.metric("Hours recorded", f"{data['Hours'].sum():g}")
    c2.metric("Areas explored", f"{(data['Hours'] > 0).sum()} / 6")
    c3.metric("Highest importance", data.loc[
        data["Importance"].idxmax(), "Life Area"
    ])

    st.write("")

    # TIME CHART
    left, right = st.columns(2)

    with left:
        st.subheader("Where your time goes")

        time_data = data[data["Hours"] > 0]

        if not time_data.empty:
            fig1 = px.pie(
                time_data,
                values="Hours",
                names="Life Area",
                hole=0.62,
                color_discrete_sequence=[
                    "#D9A58D", "#86A68D", "#D99EAD",
                    "#B5A1CE", "#E6C878", "#91A8C8"
                ]
            )

            fig1.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(font=dict(size=10)),
                margin=dict(t=10, b=10, l=5, r=5),
                height=340
            )

            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("Add some hours to see your time distribution.")

    with right:
        st.subheader("What matters to you")

        importance_data = data[data["Importance"] > 0]

        if not importance_data.empty:
            fig2 = px.bar(
                importance_data,
                x="Importance",
                y="Life Area",
                orientation="h",
                color="Life Area",
                color_discrete_sequence=[
                    "#D9A58D", "#86A68D", "#D99EAD",
                    "#B5A1CE", "#E6C878", "#91A8C8"
                ]
            )

            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                height=340,
                margin=dict(t=10, b=10, l=5, r=5)
            )

            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Add importance points to see your priorities.")

    # BREAKDOWN
    st.divider()
    st.subheader("Your weekly breakdown")

    display_data = data.copy()
    display_data.columns = [
        "Life Area", "Hours This Week", "Importance"
    ]

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

    
# AI REFLECTION
st.divider()

st.markdown(
    '<div class="small-label">A MOMENT TO REFLECT</div>',
    unsafe_allow_html=True
)

st.header("Pause. Reflect. Reconnect.")

st.write(
    "Your week tells a story. Let's explore what your "
    "time and personal priorities might be saying."
)

reflection = st.text_area(
    "Anything you would like the AI to consider? (Optional)",
    placeholder="For example, I had exams this week, so I spent more time studying.",
    height=100
)

if st.button("Generate my AI reflection", use_container_width=True):

    try:
        from groq import Groq

        client = Groq(api_key=st.secrets["GROQ_API_KEY"])

        prompt = f"""
        You are the reflective AI assistant inside Wholewise.

        Weekly information:
        {data.to_string(index=False)}

        Additional context:
        {reflection if reflection else "None provided."}

        Give a concise response with four sections:

        1. YOUR WEEK AT A GLANCE
        One neutral observation.

        2. TIME AND PRIORITIES
        One observation about alignment or differences.

        3. SOMETHING TO CONSIDER
        One meaningful reflection question.

        4. A SMALL INTENTION
        One realistic optional intention for next week.

        Never judge or shame the user.
        Do not assume differences are automatically problems.
        Treat importance ratings as personal values, not scores.
        """

        with st.spinner("Reflecting on your week..."):
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a thoughtful, non-judgmental reflection assistant."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=700
            )

        st.session_state["ai_reflection"] = (
            response.choices[0].message.content
        )

    except Exception as e:
        st.error(f"AI reflection could not be generated: {e}")



if "ai_reflection" in st.session_state:

    st.markdown(
        '<div class="small-label">YOUR PERSONAL INSIGHTS</div>',
        unsafe_allow_html=True
    )

    st.header("A moment of clarity.")

    st.write(
        "Here is what your weekly check-in reveals. "
        "Take what resonates and leave what doesn't."
    )

    with st.container(border=True):
        st.markdown("### 🌿 Your AI reflection")
        st.markdown(st.session_state["ai_reflection"])

    st.caption(
        "Wholewise encourages reflection, not judgement. "
        "Your weekly experience is yours to interpret."
    )

st.markdown(
    '<div class="footer">WHOLEWISE · A LITTLE MORE AWARENESS, EVERY WEEK.</div>',
    unsafe_allow_html=True
)
