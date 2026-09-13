import pickle
from sklearn.ensemble import RandomForestClassifier
import numpy as np

# Example training data (age, heart_rate, bp, glucose, bmi)
X = np.array([
    [25, 70, 120, 90, 22],
    [45, 80, 140, 110, 28],
    [60, 90, 160, 130, 30],
    [35, 75, 130, 95, 25],
    [50, 85, 150, 120, 29]
])

# Example labels: 0 = Low Risk, 1 = High Risk
y = np.array([0, 1, 1, 0, 1])

# Train model
model = RandomForestClassifier()
model.fit(X, y)

# Save to file
with open('model/health_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("health_model.pkl created successfully!")
