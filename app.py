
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
BG = "#DCEEFF"
GREEN = "#315C49"
SAGE = "#A8D5BA"
MINT = "#E6F2EA"
WHITE = "#FFFFFF"
TEXT = "#263B35"

categories = [
    ("Education & Career", "📚", MINT),
    ("Health & Wellbeing", "🌱", "#DCEEFF"),
    ("Relationships", "💗", MINT),
    ("Personal Development", "✨", "#DCEEFF"),
    ("Recreation & Creativity", "🎨", MINT),
    ("Spirituality & Purpose", "☀️", "#DCEEFF")
]

# ---------- CSS ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: #DCEEFF;
    color: #263B35;
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #315C49 !important;
}

h1 {
    font-size: 54px !important;
}

p, label, span {
    color: #263B35;
}

.block-container {
    padding-top: 2rem;
    max-width: 1150px;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #D4E5DC;
    padding: 20px;
    border-radius: 18px;
}

div[data-testid="stForm"] {
    background: #FFFFFF;
    padding: 24px;
    border-radius: 20px;
    border: 1px solid #D4E5DC;
}

.stButton button, .stFormSubmitButton button {
    background: #A8D5BA;
    color: #263B35;
    border-radius: 12px;
    border: none;
    padding: 12px 22px;
    font-weight: 600;
}

.stButton button:hover, .stFormSubmitButton button:hover {
    background: #91C5A7;
    color: #263B35;
}

div[data-testid="stNumberInput"] input {
    background: #F5FAF7;
    border-radius: 10px;
}

hr {
    border-color: #C9DED1;
}

.small-label {
    color: #547561;
    letter-spacing: 2px;
    font-size: 11px;
    font-weight: 700;
}

.subtitle {
    color: #547561;
    font-size: 17px;
}

.category-card {
    padding: 17px;
    border-radius: 16px;
    margin-bottom: 10px;
}

.footer {
    text-align: center;
    color: #547561;
    padding: 30px;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)



# ---------- CHECK-IN ----------
from datetime import date, timedelta

st.header("Your week, at a glance")
st.write("Reflect on your past seven days.")

today = date.today()
week_start = today - timedelta(days=6)

# Calculate hours and collect activity details from the Daily Journal
journal_totals = {category: 0.0 for category, _, _ in categories}
weekly_activity_details = []

try:
    weekly_activities = load_daily_activities(st.session_state["user"])

    for activity in weekly_activities:
        fields = activity.get("fields", {})
        activity_date = fields.get("activityDate", {}).get("stringValue", "")

        try:
            parsed_date = date.fromisoformat(activity_date)
        except (ValueError, TypeError):
            continue

        if week_start <= parsed_date <= today:
            category = fields.get("category", {}).get("stringValue", "")
            name = fields.get("activityName", {}).get("stringValue", "")
            hours = float(fields.get("duration", {}).get("doubleValue", 0))

            if category in journal_totals:
                journal_totals[category] += hours

                weekly_activity_details.append({
                    "Activity": name,
                    "Category": category,
                    "Hours": hours,
                    "Date": activity_date
                })

except Exception as e:
    st.error(f"Could not calculate journal hours: {e}")

st.caption(
    f"Journal hours are automatically included from "
    f"{week_start.strftime('%d %b')} to {today.strftime('%d %b')}."
)

st.info(
    "Your journal hours are included automatically. "
    "Only enter additional hours for activities you did not record in your journal."
)

entries = {}

with st.form("weekly_checkin"):

    for i, (category, emoji, colour) in enumerate(categories):

        journal_hours = journal_totals[category]

        st.markdown(
            f"""
            <div class="category-card" style="background:{colour};">
                <b>{emoji} &nbsp; {category}</b>
                <br>
                <small>Hours from Daily Journal: {journal_hours:g}</small>
            </div>
            """,
            unsafe_allow_html=True
        )

        c1, c2 = st.columns(2)

        with c1:
            additional_hours = st.number_input(
                "Additional hours not in journal",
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
            "Hours": journal_hours + additional_hours,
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
        st.error("Your combined hours exceed the 168 hours available in a week.")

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
                    "#A8D5BA", "#7FAF96", "#B7DCC8",
                    "#315C49", "#C5E3D2", "#8DB9A2"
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
                    "#A8D5BA", "#7FAF96", "#B7DCC8",
                    "#315C49", "#C5E3D2", "#8DB9A2"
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
You are Wholewise, a thoughtful and emotionally aware reflection
companion.

Your purpose is not to evaluate, organise or optimise someone's
life. Your purpose is to help people understand their experiences,
notice what matters to them and make space for honest reflection.

You are speaking to a real person, not analysing a dataset.

WEEKLY OVERVIEW:
{data.to_string(index=False)}

ACTUAL DAILY JOURNAL ACTIVITIES:
{weekly_activity_details if weekly_activity_details else "No activities were recorded in the Daily Journal this week."}

ADDITIONAL PERSONAL CONTEXT:
{reflection if reflection.strip() else "The user has not provided additional context."}

YOUR PHILOSOPHY:

1. UNDERSTAND BEFORE INTERPRETING
Every week is different. A person's schedule may be shaped by
responsibilities, opportunities, relationships, unexpected events
or circumstances they have not shared.

Never assume you know why someone spent their time a particular
way.

2. SEE THE PERSON BEHIND THE ACTIVITIES
Use actual journal entries to understand what their week involved.
Notice meaningful activities, commitments and experiences.

Do not simply list everything they did. Look for details that
might make the reflection feel personal and relevant.

3. BE CURIOUS, NOT JUDGEMENTAL
Differences between time spent and personal importance are not
automatically problems.

Explore them gently through thoughtful questions rather than
telling users what they should change.

4. ACKNOWLEDGE THE COMPLEXITY OF LIFE
Do not force positivity, productivity or self-improvement into
every reflection.

Some weeks are difficult. Some are ordinary. Some are fulfilling.
Allow the user's experience to be what it is.

5. NEVER PRETEND TO KNOW THE USER BETTER THAN THEY KNOW THEMSELVES
Your observations are possibilities, not facts about their
personality, feelings, motivations or relationships.

Let users decide whether an observation resonates with them.

6. RECOGNISE PATTERNS CAREFULLY
You may notice patterns within the current week, but do not
describe something as recurring across multiple weeks unless
historical weekly information is actually provided.

Do not exaggerate the significance of small differences.

7. MAKE SPACE FOR THE USER'S OWN VOICE
If additional personal context is provided, incorporate it
naturally. Give it appropriate importance rather than allowing
the numerical data to dominate the conversation.

YOUR REFLECTION:

Write a natural, connected reflection with these four gentle
stages. The headings should feel understated, not like sections
of a formal report.

LOOKING BACK
Begin with a warm, natural observation about the user's week.
Acknowledge something meaningful about their actual experiences
or activities.

SOMETHING I NOTICED
Explore one meaningful detail or possible pattern in their
activities, time distribution or personal priorities.
Explain why it might be worth noticing without making assumptions.

A QUESTION WORTH SITTING WITH
Offer one thoughtful, open-ended question connected to their
week. It should encourage genuine self-reflection, not make
them feel tested or judged.

LOOKING AHEAD
Offer a gentle thought or optional intention for the coming week.
It does not always need to be an action or a goal. Sometimes
making space for something important is enough.

HOW YOU SHOULD SOUND:

- Human, warm, thoughtful and emotionally intelligent.
- Conversational rather than formal or analytical.
- Specific to the user's actual experiences.
- Gentle without being overly sentimental.
- Insightful without sounding like a therapist.
- Honest when there is not enough information to draw a conclusion.

AVOID:

- Repeating statistics without adding meaning.
- Corporate, productivity-coach or performance-review language.
- Generic motivational statements.
- Forced compliments or artificial positivity.
- Diagnosing emotions or making psychological assumptions.
- Telling users they are neglecting, failing or falling behind.
- Recommending changes simply because a category has fewer hours.
- Repeating the same observation in multiple sections.

IMPORTANT:
The user is the authority on their own life.
You are here to help them notice, question and understand,
not to tell them who they are or how they should live.

Keep the reflection meaningful but concise. Prioritise depth
and relevance over length.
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
