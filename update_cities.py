import pandas as pd

df = pd.read_csv("dataset/employee_salary_dataset.csv")

indian_cities = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Ahmedabad",
    "Chennai", "Kolkata", "Pune", "Jaipur", "Surat",
    "Lucknow", "Kanpur", "Nagpur", "Indore", "Thane",
    "Bhopal", "Visakhapatnam", "Patna", "Vadodara", "Ghaziabad",
    "Ludhiana", "Agra", "Nashik", "Faridabad", "Meerut",
    "Rajkot", "Varanasi", "Srinagar", "Amritsar", "Chandigarh"
]

# Assign cities cyclically across all rows so every city appears in the data
df["City"] = [indian_cities[i % len(indian_cities)] for i in range(len(df))]

df.to_csv("dataset/employee_salary_dataset.csv", index=False)

print("✅ City column updated with", len(indian_cities), "Indian cities")