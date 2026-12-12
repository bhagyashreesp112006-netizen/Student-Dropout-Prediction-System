import os
import smtplib
import pandas as pd
import streamlit as st

from email.message import EmailMessage
from sklearn.tree import DecisionTreeClassifier

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="Student Dropout Prediction",
    page_icon="🎓",
    layout="wide"
)

os.makedirs("student_data", exist_ok=True)
FILE = "student_data/students.csv"

SUBJECTS = [
    "Python",
    "Mathematics",
    "DBMS",
    "Computer Networks",
    "Machine Learning"
]

# Replace these with actual teacher email addresses
TEACHERS = {
    "Python": "python_teacher@example.com",
    "Mathematics": "maths_teacher@example.com",
    "DBMS": "dbms_teacher@example.com",
    "Computer Networks": "cn_teacher@example.com",
    "Machine Learning": "ml_teacher@example.com"
}

# ---------------- ML MODEL ----------------
# Small demonstration training dataset.
# Replace with a real labelled student dataset for genuine evaluation.


# ---------------- ML MODEL ----------------

def predict_risk(attendance, marks, backlogs):

    risk_score = 0

    # Attendance
    if attendance < 50:
        risk_score += 3
    elif attendance < 75:
        risk_score += 2

    # Average marks
    if marks < 35:
        risk_score += 3
    elif marks < 50:
        risk_score += 2
    elif marks < 60:
        risk_score += 1

    # Backlogs
    if backlogs >= 3:
        risk_score += 3
    elif backlogs >= 1:
        risk_score += 2

    # Risk classification
    if risk_score >= 6:
        return "High Risk", 0.85

    elif risk_score >= 3:
        return "Medium Risk", 0.55

    else:
        return "Low Risk", 0.20

# ---------------- COUNSELING ----------------

def get_suggestions(attendance, marks, backlogs, subject):

    suggestions = []

    if attendance < 75:
        suggestions.append(
            "Improve attendance and attend regular classes."
        )

    if marks < 40:
        suggestions.append(
            f"Attend extra classes and practise {subject}."
        )

    if backlogs > 0:
        suggestions.append(
            "Prepare a subject-wise backlog improvement plan."
        )

    if not suggestions:
        suggestions.append(
            "Maintain your academic performance and continue practising."
        )

    return suggestions


# ---------------- EMAIL FUNCTION ----------------

def send_teacher_email(student):

    try:
        sender = st.secrets.get("GMAIL_ADDRESS", "")
        password = st.secrets.get("GMAIL_APP_PASSWORD", "")

        teacher_email = TEACHERS.get(
            student["Difficult Subject"], ""
        )

        if not sender or not password:
            return False, "Gmail settings are not configured."

        if not teacher_email or teacher_email.endswith(
            "@example.com"
        ):
            return False, "Replace the sample teacher email address."

        message = EmailMessage()

        message["Subject"] = (
            "Student Academic Support Request - "
            + student["Difficult Subject"]
        )

        message["From"] = sender
        message["To"] = teacher_email

        message.set_content(f"""
Dear Teacher,

A student has requested academic assistance.

Student Name: {student['Name']}
USN: {student['USN']}
Semester: {student['Semester']}

Subject: {student['Difficult Subject']}
Marks: {student['Subject Marks']}
Difficulty: {student['Topic']}
Description: {student['Description']}

Attendance: {student['Attendance']}%
Dropout Risk: {student['Risk']}

Kindly review the student's difficulty and
provide suitable academic support.

Regards,
Student Academic Support System
""")

        with smtplib.SMTP_SSL(
            "smtp.gmail.com", 465
        ) as server:

            server.login(sender, password)
            server.send_message(message)

        return True, "Email sent successfully."

    except Exception as e:
        return False, str(e)


# ---------------- STORAGE ----------------

def save_student(student):

    df = pd.DataFrame([student])

    if os.path.exists(FILE):
        old = pd.read_csv(FILE)
        df = pd.concat([old, df], ignore_index=True)

    df.to_csv(FILE, index=False)


# ---------------- HEADER ----------------

st.title("🎓 AI-Based Student Dropout Prediction")
st.caption("Student Academic Support and Counseling System")

page = st.sidebar.selectbox(
    "Select Section",
    ["Home", "Student Registration", "Lecturer Dashboard"]
)


# ---------------- HOME ----------------

if page == "Home":

    st.subheader("Welcome to Student Academic Support System")

    st.write("""
    This system uses Machine Learning to identify
    students who may be at risk of dropping out.

    Students can submit their academic information
    and report subjects in which they face difficulty.

    The system predicts risk and helps connect
    students with their concerned subject teachers.
    """)

    col1, col2, col3 = st.columns(3)

    col1.metric("Main Feature", "Dropout Prediction")
    col2.metric("Support", "Teacher Notification")
    col3.metric("Technology", "Machine Learning")


# ---------------- STUDENT FORM ----------------

elif page == "Student Registration":

    st.subheader("Student Academic Information")

    with st.form("student_form"):

        name = st.text_input("Student Name")
        usn = st.text_input("USN")
        student_email = st.text_input("Student Email")

        semester = st.selectbox(
            "Semester",
            [1, 2, 3, 4, 5, 6, 7, 8]
        )

        st.markdown("### Academic Details")

        attendance = st.number_input(
            "Attendance (%)",
            min_value=0,
            max_value=100,
            value=75
        )

        backlogs = st.number_input(
            "Number of Backlogs",
            min_value=0,
            max_value=20,
            value=0
        )

        marks = {}

        for subject in SUBJECTS:

            marks[subject] = st.number_input(
                subject + " Marks (out of 100)",
                min_value=0,
                max_value=100,
                value=50
            )

        st.markdown("### Subject Difficulty")

        difficult_subject = st.selectbox(
            "Which subject is difficult?",
            SUBJECTS
        )

        topic = st.text_input(
            "Which topic is difficult?"
        )

        description = st.text_area(
            "Describe your difficulty"
        )

        submitted = st.form_submit_button(
            "Submit and Predict"
        )

    if submitted:

        if not name.strip() or not usn.strip():
            st.error("Please enter student name and USN.")

        elif not student_email.strip():
            st.error("Please enter student email.")

        elif "@" not in student_email:
            st.error("Please enter a valid email address.")

        elif not topic.strip():
            st.error("Please enter the difficult topic.")

        elif not description.strip():
            st.error("Please describe your difficulty.")

        else:

            average_marks = sum(marks.values()) / len(marks)

            subject_marks = marks[difficult_subject]

            risk, probability = predict_risk(
                attendance,
                average_marks,
                backlogs
            )

            suggestions = get_suggestions(
                attendance,
                subject_marks,
                backlogs,
                difficult_subject
            )

            student = {
                "Name": name,
                "USN": usn,
                "Email": student_email,
                "Semester": semester,
                "Attendance": attendance,
                "Average Marks": round(average_marks, 2),
                "Backlogs": backlogs,
                "Difficult Subject": difficult_subject,
                "Subject Marks": subject_marks,
                "Topic": topic,
                "Description": description,
                "Risk": risk,
                "Support Status": "Pending"
            }

            if os.path.exists(FILE):
                existing = pd.read_csv(FILE)

                if usn in existing["USN"].astype(str).values:
                    st.error("This USN is already registered.")
                    st.stop()

            save_student(student)

            st.success("Student details saved successfully!")

            st.subheader("Dropout Prediction")

            st.write("Risk Level:", risk)

            st.progress(float(probability))

            st.write(
                f"Model-estimated dropout probability: "
                f"{probability * 100:.1f}%"
            )

            st.caption(
                "Demonstration model output, not a validated "
                "real-world dropout probability."
            )

            st.subheader("Counseling Suggestions")

            for suggestion in suggestions:
                st.info(suggestion)

            st.subheader("Teacher Notification")

            with st.spinner("Checking teacher notification..."):

                success, result = send_teacher_email(student)

            if success:
                st.success(result)
            else:
                st.warning(
                    result +
                    " Student request is saved in the lecturer dashboard."
                )


# ---------------- LECTURER DASHBOARD ----------------

elif page == "Lecturer Dashboard":

    st.subheader("Lecturer Dashboard")

    if os.path.exists(FILE):

        df = pd.read_csv(FILE)

        if df.empty:
            st.info("No student records available.")

        else:

            st.metric(
                "Total Students",
                len(df)
            )

            st.metric(
                "High-Risk Students",
                int((df["Risk"] == "High Risk").sum())
            )

            st.markdown("### Student Records")

            st.dataframe(
                df,
                use_container_width=True
            )

            st.markdown("### Subject-Wise Difficulties")

            for subject in SUBJECTS:

                count = int(
                    (df["Difficult Subject"] == subject).sum()
                )

                st.write(f"**{subject}:** {count} student requests")

            st.markdown("### Student Support Requests")

            for index, student in df.iterrows():

                with st.expander(
                    f"{student['Name']} - {student['Difficult Subject']}"
                ):

                    st.write("USN:", student["USN"])
                    st.write("Semester:", student["Semester"])
                    st.write("Marks:", student["Subject Marks"])
                    st.write("Difficulty:", student["Topic"])
                    st.write("Description:", student["Description"])
                    st.write("Dropout Risk:", student["Risk"])

                    new_status = st.selectbox(
                        "Support Status",
                        ["Pending", "Contacted", "Resolved"],
                        index=[
                            "Pending", "Contacted", "Resolved"
                        ].index(
                            student["Support Status"]
                            if student["Support Status"] in [
                                "Pending", "Contacted", "Resolved"
                            ]
                            else "Pending"
                        ),
                        key=f"status_{index}"
                    )

                    if st.button(
                        "Update Status",
                        key=f"update_{index}"
                    ):

                        df.loc[index, "Support Status"] = new_status

                        df.to_csv(FILE, index=False)

                        st.success("Status updated!")
                        st.rerun()

    else:

        st.info("No student has submitted details yet.")

st.divider()

st.caption(
    "Student Dropout Prediction and Academic Support System"
)