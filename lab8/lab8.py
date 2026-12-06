
# Problem 1: Load and inspect dataset


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("bangladesh_student_performance.csv")

# Display first five rows
print("First Five Rows:")
print(df.head())

# Display last five rows
print("\nLast Five Rows:")
print(df.tail())

# Dataset shape
print("\nDataset Shape:")
print(df.shape)

# Dataset information
print("\nDataset Information:")
df.info()

# Statistical summary
print("\nStatistical Summary:")
print(df.describe())

# Identify numerical columns
numerical_columns = df.select_dtypes(
    include=np.number
).columns

print("\nNumerical Attributes:")
print(list(numerical_columns))

# Identify categorical columns
categorical_columns = df.select_dtypes(
    include="object"
).columns

print("\nCategorical Attributes:")
print(list(categorical_columns))

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())



# Problem 2: Line Plot

import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("bangladesh_student_performance.csv")

# Calculate average score for each academic year
yearly_scores = df.groupby(
    "academic_year"
)["average_score"].mean().sort_index()

# Create line plot
plt.figure(figsize=(10, 5))

plt.plot(
    yearly_scores.index,
    yearly_scores.values,
    marker="o",
    linestyle="-"
)

# Add title and labels
plt.title("Average Student Score Across Academic Years")
plt.xlabel("Academic Year")
plt.ylabel("Average Score")

plt.grid(True)
plt.xticks(yearly_scores.index)

# Display plot
plt.show()



# Problem 3: Scatter Plot

import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("bangladesh_student_performance.csv")

# Remove missing values
data = df[
    ["study_hours_per_day", "average_score"]
].dropna()

# Create scatter plot
plt.figure(figsize=(10, 6))

plt.scatter(
    data["study_hours_per_day"],
    data["average_score"],
    alpha=0.4
)

# Add title and labels
plt.title("Study Hours vs Average Student Score")
plt.xlabel("Study Hours Per Day")
plt.ylabel("Average Score")

plt.grid(True)

# Display plot
plt.show()


# Problem 4: Bar Chart

import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("bangladesh_student_performance.csv")

# Count students by school type
school_counts = df["school_type"].value_counts()

# Create bar chart
plt.figure(figsize=(10, 6))

plt.bar(
    school_counts.index,
    school_counts.values
)

# Add title and labels
plt.title("Number of Students by School Type")
plt.xlabel("School Type")
plt.ylabel("Number of Students")

plt.xticks(rotation=30)

# Display plot
plt.tight_layout()
plt.show()



# Problem 5: Histogram

import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("bangladesh_student_performance.csv")

# Remove missing values
scores = df["average_score"].dropna()

# Create histogram
plt.figure(figsize=(10, 6))

plt.hist(
    scores,
    bins=20,
    edgecolor="black"
)

# Add title and labels
plt.title("Distribution of Student Average Scores")
plt.xlabel("Average Score")
plt.ylabel("Frequency")

# Display plot
plt.show()


# Problem 6: Pie Chart

import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("bangladesh_student_performance.csv")

# Count students by school type
school_counts = df["school_type"].value_counts()

# Create pie chart
plt.figure(figsize=(8, 8))

plt.pie(
    school_counts.values,
    labels=school_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

# Add title
plt.title("Percentage of Students by School Type")

# Display plot
plt.show()



# Problem 7: Two Subplots

import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("bangladesh_student_performance.csv")

# Create two subplots
fig, ax = plt.subplots(1, 2, figsize=(14, 5))

# First subplot: Histogram
ax[0].hist(
    df["average_score"].dropna(),
    bins=20,
    edgecolor="black"
)

ax[0].set_title("Distribution of Average Scores")
ax[0].set_xlabel("Average Score")
ax[0].set_ylabel("Frequency")

# Second subplot: Bar Chart
gender_counts = df["gender"].value_counts()

ax[1].bar(
    gender_counts.index,
    gender_counts.values
)

ax[1].set_title("Number of Students by Gender")
ax[1].set_xlabel("Gender")
ax[1].set_ylabel("Number of Students")

# Adjust spacing
plt.tight_layout()

# Display figure
plt.show()



# Problem 8: Three Subplots

import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("bangladesh_student_performance.csv")

# Create three subplots
fig, ax = plt.subplots(1, 3, figsize=(18, 6))

# First subplot: Bar Chart
division_counts = df["division"].value_counts()

ax[0].bar(
    division_counts.index,
    division_counts.values
)

ax[0].set_title("Students by Division")
ax[0].set_xlabel("Division")
ax[0].set_ylabel("Number of Students")
ax[0].tick_params(axis="x", rotation=45)

# Second subplot: Histogram
ax[1].hist(
    df["final_gpa"].dropna(),
    bins=20,
    edgecolor="black"
)

ax[1].set_title("Distribution of Final GPA")
ax[1].set_xlabel("Final GPA")
ax[1].set_ylabel("Frequency")

# Third subplot: Pie Chart
performance_counts = df[
    "performance_label"
].dropna().value_counts()

ax[2].pie(
    performance_counts.values,
    labels=performance_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

ax[2].set_title("Student Performance Categories")

# Adjust layout
plt.tight_layout()

# Display all three plots
plt.show()

