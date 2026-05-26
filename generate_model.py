import numpy as np
from sklearn.linear_model import LinearRegression
import joblib

# Sample training data: study hours → exam score
X = np.array([[1],[2],[3],[4],[5],[6],[7],[8],[9],[10],[11],[12]])
y = np.array([20, 28, 38, 48, 57, 65, 72, 78, 83, 88, 93, 97])

model = LinearRegression()
model.fit(X, y)

joblib.dump(model, "model.pkl")
print("✅ model.pkl created successfully!")
