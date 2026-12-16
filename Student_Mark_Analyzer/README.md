# Student Marks Analyzer

A Python-based interactive dashboard built using Streamlit to manage student academic records, analyze performance, and visualize student results.

## Project Overview

The Student Marks Analyzer is a web-based application designed to simplify student performance tracking. It allows users to enter student details and subject marks, store records, and analyze academic performance through interactive dashboards and visualizations.

## Features

- **Student Data Entry:** Add student details, course information, attendance, and subject-wise marks.
- **Automatic Calculations:** Calculate total marks, percentage, grade, and pass/fail status.
- **Student Records:** View and manage saved student records.
- **Overall Performance Dashboard:** Analyze class performance using interactive charts and summary statistics.
- **Individual Student Dashboard:** View the academic performance of an individual student.
- **Record Management:** Delete individual student records or clear existing records.
- **CSV Data Storage:** Store student records locally in a CSV file.

## Technologies Used

- Python
- Streamlit
- Pandas
- Plotly

## Subjects

The application tracks performance in the following subjects:

- Python
- Java
- C
- R
- Statistics
- HTML

## Project Structure

```text
Student_Mark_Analyzer/
│
├── app.py
├── main.py
├── requirements.txt
└── README.md
```

The `students.csv` file is generated automatically when student records are added.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/kuppilisharmila2367-cloud/BCA-Data-Science-Portfolio.git
```

### 2. Navigate to the Project Folder

```bash
cd BCA-Data-Science-Portfolio/Student_Mark_Analyzer
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your browser at:

`http://localhost:8501`

## Data Storage

Student records are stored locally in `students.csv`. This file is generated automatically by the application.

**Note:** Student data is excluded from the GitHub repository to protect privacy.

## Learning Outcomes

Through this project, I gained practical experience in:

- Python application development
- Data handling and manipulation using Pandas
- Building interactive dashboards with Streamlit
- Data visualization using Plotly
- CSV file handling and data management
- Analyzing and interpreting student performance

## Author

**Sharmila Kuppili**

BCA Data Science Student