# Import required libraries
import pandas as pd
import numpy as np

# Load the dataset
from datasets import load_dataset

ds = load_dataset(
    "Priyo-05/bangladesh_student_performance_100k_labeled-1.csv"
)

# Convert Hugging Face dataset into Pandas DataFrame
df = ds["train"].to_pandas()

# Display first five rows
print(df.head())

# Display dataset information
df.info()

#Problem 1– Dataset Inspection.
# 1. Display first 10 rows
print("First 10 Rows:")
print(df.head(10))

# 2. Number of rows and columns
print("\nDataset Shape:")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# 3. Display all column names
print("\nColumn Names:")
print(df.columns.tolist())

# 4. Display data types
print("\nData Types:")
print(df.dtypes)

# 5. Descriptive statistics
print("\nDescriptive Statistics:")
print(df.describe())

# 6. Identify numerical and categorical columns
numerical_columns = df.select_dtypes(
    include=["int64", "float64"]
).columns.tolist()

categorical_columns = df.select_dtypes(
    include=["object", "string", "category"]
).columns.tolist()

print("\nNumerical Attributes:")
print(numerical_columns)

print("\nCategorical Attributes:")
print(categorical_columns)

#Problem 2– Data Filtering.
# 1. Select individual columns
print("Student Age:")
print(df["age"])

print("\nStudent Gender:")
print(df["gender"])


# 2. Select multiple columns
print("\nSelected Columns:")
print(df[
    ["student_id", "age", "gender",
     "average_score", "final_gpa"]
].head())


# 3. Select rows using loc
print("\nUsing loc:")
print(df.loc[0:9, ["student_id", "age", "average_score"]])


# 4. Select rows using iloc
print("\nUsing iloc:")
print(df.iloc[0:10, 0:5])


# 5. Filter numerical data
print("\nStudents with attendance above 80%:")
high_attendance = df[
    df["attendance_percentage"] > 80
]
print(high_attendance.head())


# 6. Filter categorical data
print("\nFemale Students:")
female_students = df[
    df["gender"] == "Female"
]
print(female_students.head())


# 7. Multiple filtering conditions
print("\nStudents with high attendance and good scores:")
filtered_students = df[
    (df["attendance_percentage"] >= 80) &
    (df["average_score"] >= 70)
]

print(filtered_students.head())

#Problem 3– Sorting and Aggregation.
# 1. Sort by average_score (ascending)
print("Ascending Order:")
print(
    df.sort_values(
        by="average_score",
        ascending=True
    ).head(10)
)


# 2. Sort by average_score (descending)
print("\nDescending Order:")
print(
    df.sort_values(
        by="average_score",
        ascending=False
    ).head(10)
)


# 3. Top 10 students
print("\nTop 10 Students:")
top_10 = df.nlargest(10, "average_score")

print(
    top_10[
        ["student_id", "average_score", "final_gpa"]
    ]
)


# 4. Calculate average and median
print("\nAverage Score:")
print(df["average_score"].mean())

print("\nMedian Score:")
print(df["average_score"].median())


# 5. Maximum and minimum
print("\nMaximum Score:")
print(df["average_score"].max())

print("\nMinimum Score:")
print(df["average_score"].min())


# 6. Count categorical values
print("\nGender Distribution:")
print(df["gender"].value_counts())


# 7. Group data and calculate average
print("\nAverage Score by Division:")
print(
    df.groupby("division")["average_score"].mean()
)


