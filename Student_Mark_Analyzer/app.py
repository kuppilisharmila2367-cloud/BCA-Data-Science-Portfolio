
import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="Student Marks Analyzer",
    page_icon="🎓",
    layout="wide"
)

FILE = "students.csv"

subjects = [
    "Python",
    "Java",
    "C",
    "R",
    "Statistics",
    "HTML"
]

columns = [
    "Student_ID", "Student_Name", "Gender",
    "Class", "Section", "Attendance",
    *subjects, "Total", "Percentage", "Grade", "Result"
]

if os.path.exists(FILE):
    df = pd.read_csv(FILE)
else:
    df = pd.DataFrame(columns=columns)


def get_grade(percentage):
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    else:
        return "F"


st.sidebar.title("🎓 Student Management")
page = st.sidebar.radio(
    "Navigation",
    [
        "Enter Student Data",
        "Student Records",
        "Overall Dashboard",
        "Individual Dashboard",
        "Manage Records"
    ]
)

if page == "Enter Student Data":

    st.title("📝 Student Registration & Marks Entry")
    st.write("Enter student information and examination marks.")

    with st.form("student_form"):

        name = st.text_input("Student Name")

        col1, col2, col3 = st.columns(3)

        with col1:
            gender = st.selectbox(
                "Gender", ["Male", "Female", "Other"]
            )

        with col2:
            student_class = st.selectbox(
                 "Degree Course",
                 ["BCA", "B.Sc", "B.Com", "BBA", "BA", "Other"]
                 )

        with col3:
            section = st.selectbox(
                "Section", ["DS", "CS", "Cloud", "Other"]
            )

        attendance = st.number_input(
            "Attendance (%)", min_value=0, max_value=100, value=80
        )

        st.subheader("Enter Subject Marks")

        marks = {}

        col1, col2 = st.columns(2)

        for i, subject in enumerate(subjects):
            with (col1 if i % 2 == 0 else col2):
                marks[subject] = st.number_input(
                    subject,
                    min_value=0,
                    max_value=100,
                    value=0
                )

        save = st.form_submit_button("Save Student Record")

        if save:

            if not name.strip():
                st.error("Please enter the student name.")

            elif df["Student_Name"].astype(str).str.lower().eq(
                name.strip().lower()
            ).any():
                st.error("This student name already exists.")

            else:
                total = sum(marks.values())
                percentage = total / len(subjects)
                grade = get_grade(percentage)

                result = (
                    "Pass"
                    if all(mark >= 35 for mark in marks.values())
                    else "Fail"
                )

                new_id = (
                    int(pd.to_numeric(df["Student_ID"]).max()) + 1
                    if not df.empty else 1001
                )

                record = {
                    "Student_ID": new_id,
                    "Student_Name": name.strip(),
                    "Gender": gender,
                    "Class": student_class,
                    "Section": section,
                    "Attendance": attendance,
                    **marks,
                    "Total": total,
                    "Percentage": round(percentage, 2),
                    "Grade": grade,
                    "Result": result
                }

                updated_df = pd.concat(
                    [df, pd.DataFrame([record])],
                    ignore_index=True
                )

                updated_df.to_csv(FILE, index=False)

                st.success("Student record saved successfully!")
                st.write("### Saved Student Details")
                st.dataframe(
                    pd.DataFrame([record]),
                    use_container_width=True
                )


elif page == "Student Records":

    st.title("📋 Student Records")

    if df.empty:
        st.info("No student records available. Enter student data first.")
    else:
        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download CSV",
            df.to_csv(index=False),
            "students.csv",
            "text/csv"
        )



elif page == "Overall Dashboard":

    st.title("📊 Student Performance Analytics")

    if df.empty:
        st.info("Add student records to generate visualizations.")

    else:
        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Students", len(df))
        c2.metric("Class Average", f"{df['Percentage'].mean():.2f}%")
        c3.metric("Highest Percentage", f"{df['Percentage'].max():.2f}%")
        c4.metric(
            "Pass Percentage",
            f"{(df['Result'].eq('Pass').mean() * 100):.2f}%"
        )

        st.divider()

        st.subheader("📈 Student Performance Comparison")

        ranking = df.sort_values(
            "Percentage", ascending=False
        )

        fig = px.bar(
            ranking,
            x="Student_Name",
            y="Percentage",
            color="Grade",
            hover_data=["Total", "Result"],
            title="Student-wise Performance",
            range_y=[0, 100]
        )

        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📚 Subject-wise Average")

            subject_avg = df[subjects].mean().reset_index()
            subject_avg.columns = ["Subject", "Average Marks"]

            fig = px.bar(
                subject_avg,
                x="Subject",
                y="Average Marks",
                color="Average Marks",
                range_y=[0, 100],
                title="Average Marks by Subject"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("🏆 Grade Distribution")

            fig = px.pie(
                df,
                names="Grade",
                hole=0.4,
                title="Student Grade Distribution"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.subheader("✅ Pass and Fail Analysis")

        result_count = df["Result"].value_counts().reset_index()
        result_count.columns = ["Result", "Students"]

        fig = px.bar(
            result_count,
            x="Result",
            y="Students",
            color="Result",
            title="Pass vs Fail Students"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("📊 Marks Distribution")

        fig = px.box(
            df,
            y="Percentage",
            points="all",
            title="Overall Marks Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("🥇 Top 5 Students")

        st.dataframe(
            ranking[
                ["Student_ID", "Student_Name", "Total",
                 "Percentage", "Grade", "Result"]
            ].head(5),
            use_container_width=True
        )

elif page == "Individual Dashboard":

    st.title("👤 Individual Student Dashboard")

    if df.empty:
        st.info("Add student records first.")
    else:
        selected = st.selectbox(
            "Search Student",
            df["Student_Name"].tolist()
        )

        student = df[
            df["Student_Name"] == selected
        ].iloc[0]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Percentage", f"{student['Percentage']}%")
        c2.metric("Grade", student["Grade"])
        c3.metric("Attendance", f"{student['Attendance']}%")
        c4.metric("Result", student["Result"])

        st.subheader("Subject Performance")

        marks_df = pd.DataFrame({
            "Subject": subjects,
            "Marks": [student[s] for s in subjects]
        })

        fig = px.bar(
            marks_df,
            x="Subject",
            y="Marks",
            range_y=[0, 100],
            title=f"Performance of {selected}"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Student Information")
        st.dataframe(
            student.to_frame("Details"),
            use_container_width=True
        )

elif page == "Manage Records":

    st.title("🗑️ Manage Student Records")

    if df.empty:
        st.info("There are no student records to delete.")

    else:
        st.subheader("Delete Individual Student")

        selected_id = st.selectbox(
            "Select Student",
            df["Student_ID"].tolist(),
            format_func=lambda x: (
                f"{x} - "
                f"{df.loc[df['Student_ID'] == x, 'Student_Name'].iloc[0]}"
            )
        )

        if st.button("Delete Selected Student", type="primary"):

            df = df[df["Student_ID"] != selected_id]
            df.to_csv(FILE, index=False)

            st.success("Student record deleted successfully!")
            st.rerun()

        st.divider()

        st.subheader("Clear All Student Records")

        confirm = st.checkbox(
            "I understand that this will delete ALL student records."
        )

        if st.button("Delete All Records", type="primary"):

            if confirm:
                empty_df = pd.DataFrame(columns=columns)
                empty_df.to_csv(FILE, index=False)

                st.success("All student records deleted!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting all records.")
