import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import joblib

# Load dataset
df = pd.read_csv("dataset/employee_salary_dataset.csv")

# Convert categorical columns to numbers
df["Education_Level"] = df["Education_Level"].astype("category").cat.codes
df["Gender"] = df["Gender"].astype("category").cat.codes
df["Department"] = df["Department"].astype("category").cat.codes
df["City"] = df["City"].astype("category").cat.codes

# Features
X = df[[
    "Age",
    "Experience_Years",
    "Education_Level",
    "Gender",
    "Department",
    "City"
]]

# Target
y = df["Monthly_Salary"]

# Split the data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train the model
model = LinearRegression()
model.fit(X_train, y_train)

# Save the model
joblib.dump(model, "models/salary_model.pkl")

print("✅ AI Salary Model Trained Successfully!")