# student_analyzer.py
# Author: Priya Jogpal
# Project: Smart Student Performance Analyzer
# Date: 24-11-2025

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ------------------------------
# Step 0: Create output folder
# ------------------------------
os.makedirs('output', exist_ok=True)

# ------------------------------
# Step 1: Data Loading & Validation
# ------------------------------
try:
    df_students = pd.read_csv('data/student_scores.csv')
except FileNotFoundError:
    print("CSV file not found. Please check 'data/student_scores.csv'")
    exit()
except Exception as e:
    print("Error loading CSV:", e)
    exit()

# Display basic info
print("First 5 rows:\n", df_students.head())
print("\nInfo:\n")
print(df_students.info())
print("\nDescription:\n", df_students.describe())

# Handle missing values
df_students.dropna(inplace=True)

# Convert numeric columns
df_students['Marks'] = pd.to_numeric(df_students['Marks'], errors='coerce')
df_students['Attendance'] = pd.to_numeric(df_students['Attendance'], errors='coerce')
df_students.dropna(subset=['Marks','Attendance'], inplace=True)

# Validate marks 0-100
if not df_students['Marks'].between(0,100).all():
    print("Warning: Some marks are out of range 0-100")

# ------------------------------
# Step 2: Data Processing & Statistics
# ------------------------------
def calculate_average(df):
    return df.groupby('Name')['Marks'].mean()

avg_marks = calculate_average(df_students)
subject_stats = df_students.groupby('Subject')['Marks'].agg(['min','max','mean','std'])

# Assign grades
def assign_grade(mark):
    if mark >= 90:
        return 'A'
    elif mark >= 75:
        return 'B'
    elif mark >= 50:
        return 'C'
    else:
        return 'Fail'

df_students['Grade'] = df_students['Marks'].apply(assign_grade)

# Top 3 and bottom 3 performers
student_avg = df_students.groupby('Name')['Marks'].mean()
top3 = student_avg.sort_values(ascending=False).head(3)
bottom3 = student_avg.sort_values().head(3)

# ------------------------------
# Step 3: Object-Oriented Modeling
# ------------------------------
class Student:
    def __init__(self, name, roll_no, gender):
        self.name = name
        self.roll_no = roll_no
        self.gender = gender
        self.marks = []

    def add_marks(self, subject, marks):
        self.marks.append((subject, marks))

    def average(self):
        return sum(m for _, m in self.marks)/len(self.marks) if self.marks else 0

    def grade(self):
        avg = self.average()
        return assign_grade(avg)

class StudentManager:
    def __init__(self):
        self.students = []

    def add_student(self, student):
        self.students.append(student)

    def report(self):
        for s in self.students:
            print(f"{s.name} | Average: {s.average():.2f} | Grade: {s.grade()}")

# Create student objects
manager = StudentManager()
for _, row in df_students.iterrows():
    student = Student(row['Name'], row['Roll_No'], row['Gender'])
    student.add_marks(row['Subject'], row['Marks'])
    manager.add_student(student)

# ------------------------------
# Step 4: Visualization
# ------------------------------
# Bar chart: Average marks by student
student_names = student_avg.index.tolist()
avg_marks_list = student_avg.values.tolist()

# Pie chart: Grade distribution
grade_counts = df_students['Grade'].value_counts()

# Line chart: Subject-wise average
subjects = subject_stats.index.tolist()
subject_avg = subject_stats['mean'].tolist()

# Scatter plot: Attendance vs Marks
attendance = df_students['Attendance']
marks = df_students['Marks']

fig, axes = plt.subplots(2,2, figsize=(12,8))

# Bar Chart
axes[0,0].bar(student_names, avg_marks_list, color='skyblue')
axes[0,0].set_title('Average Marks by Student')
axes[0,0].set_ylabel('Average Marks')
axes[0,0].set_xticklabels(student_names, rotation=45, ha='right')

# Pie Chart
axes[0,1].pie(grade_counts.values, labels=grade_counts.index, autopct='%1.1f%%', startangle=140)
axes[0,1].set_title('Grade Distribution')

# Line Chart
axes[1,0].plot(subjects, subject_avg, marker='o', linestyle='-', color='green')
axes[1,0].set_title('Subject-wise Average Marks')
axes[1,0].set_ylabel('Average Marks')
axes[1,0].set_xlabel('Subjects')

# Scatter Plot
axes[1,1].scatter(attendance, marks, color='red')
axes[1,1].set_title('Attendance vs Marks')
axes[1,1].set_xlabel('Attendance')
axes[1,1].set_ylabel('Marks')

plt.tight_layout()
plt.savefig('output/student_performance_dashboard.png')
plt.show()

# ------------------------------
# Step 5: File Handling & Reporting
# ------------------------------
try:
    df_students.to_csv('output/cleaned_student_data.csv', index=False)
    with open('output/performance_summary.txt','w') as f:
        f.write(f"Class Average Marks: {student_avg.mean():.2f}\n")
        f.write(f"Highest Scoring Student: {top3.index[0]} ({top3.values[0]:.2f})\n")
        f.write(f"Lowest Subject Average: {subject_stats['mean'].idxmin()} ({subject_stats['mean'].min():.2f})\n")
        f.write("Top 3 Performers:\n")
        for name, score in top3.items():
            f.write(f"{name}: {score:.2f}\n")
        f.write("Bottom 3 Performers:\n")
        for name, score in bottom3.items():
            f.write(f"{name}: {score:.2f}\n")
        f.write("\nGrade Distribution:\n")
        for grade, count in grade_counts.items():
            f.write(f"{grade}: {count}\n")
except Exception as e:
    print("Error saving files:", e)
finally:
    print("All output files saved in /output folder.")
