import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
import joblib

# CSV has ONLY 5 columns
columns = ["voltage", "current", "power", "energy", "pf"]

# Read CSV safely
data = pd.read_csv(
    "energy_data.csv",
    names=columns,
    header=0,
    on_bad_lines="skip"
)

print("Columns:", data.columns)
print("Total rows before cleaning:", len(data))

# Convert all values to numeric
data = data.apply(pd.to_numeric, errors="coerce")

# Drop rows with missing values
data = data.dropna()

print("Rows after cleaning:", len(data))

# Features and target
X = data[["voltage", "current", "power", "energy"]]
y = data["pf"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = LinearRegression()
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
mse = mean_squared_error(y_test, y_pred)
print("MSE:", mse)

# Save model
joblib.dump(model, "energy_model.pkl")
print("Model saved as energy_model.pkl")
