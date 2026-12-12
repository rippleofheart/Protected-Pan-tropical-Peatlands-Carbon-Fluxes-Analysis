# Analyze the importance of ERA5-L and GFAS fire data for methane and carbon emissions
import numpy as np
import matplotlib.pyplot as plt
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import plot_partial_dependence
from sklearn.model_selection import train_test_split, learning_curve
from sklearn.preprocessing import StandardScaler
import time
import os
# ================== Configuration ==================
# Set the working directory
os.chdir('~path')
# Input data path
input_data_path = '~path/samples_20250120.npy'
# Model output path
model_save_path = 'random_forest_model_co2.pkl'

# Feature importance plot output path
feature_importance_plot_path = 'feature_importance_20250120.png'

# Partial dependence plot output path
partial_dependence_plot_path = 'partial_dependence_20250120.png'

# Learning curve plot output path
learning_curve_plot_path = '~path/learning_curve.png'

# Random forest model parameters
rf_params = {
    'n_estimators': 1000,           # Number of trees
    'max_depth': 10,               # Maximum depth of each tree
    'min_samples_split': 2,        # Minimum samples required to split an internal node
    'min_samples_leaf': 1,         # Minimum samples required at a leaf node
    'max_features': 'sqrt',        # Number of features considered for the best split
    'bootstrap': True,              # Whether to use bootstrap sampling
    'oob_score': False,             # Whether to use out-of-bag samples to estimate generalization performance
    'random_state': 42,            # Random seed
    'n_jobs': -1,                  # Number of cores used for parallel training
    'verbose': 0                    # Verbosity during training
}

# Test set fraction (e.g., 0.2 means 20% of the data is used for testing)
test_size = 0.3

# ================== Load data ==================
data = np.load(input_data_path)
data = data.reshape(-1, 40)
# Assume the last column is the target variable and preceding columns are features
X = data[:, :-2]  # First 38 columns are features
y = data[:, -2]   # Last column is the target, CO2 and CH4


# Split the dataset
# Split the dataset (without standardization)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)

print("Training set shape:", X_train.shape)
print("Test set shape:", X_test.shape)


# ================== Model training ==================
# Initialize the random forest
rf = RandomForestRegressor(**rf_params)
print('Training started at: {}'.format(time.asctime()[4:]))
# Train the model
rf.fit(X_train, y_train)
print('Training finished at: {}'.format(time.asctime()[4:]))
# Save the trained model
joblib.dump(rf, model_save_path)
print(f"Model saved to {model_save_path}")

# ================== Feature importance analysis ==================
# Obtain feature importance
importances = rf.feature_importances_
indices = np.argsort(importances)[::-1]
feature_names = ["frp", "t2m", "skt", "stl1", "stl2", "stl3", "stl4", "src", "swvl1", "swvl2", "swvl3", "swvl4", "ssrd", "evavt", "ro", "e", "tp", "lai_hv", "lai_lv", "ALSA", "CFRAG", "SDTO", "STPC", "CLPC", "BULK", "TAWC",
                 "ORGC", "TOTN", "CNrt", "PHAQ", "CECS", "ECEC", "CECc", "TEB", "BSAT", "ESP", "TCEQ", "GYPS","CO2", "CH4"]
# Plot feature importance
plt.figure(figsize=(10, 6))
plt.title("Feature Importance")
plt.bar(range(X.shape[1]), importances[indices], align='center')
plt.xticks(range(X.shape[1]), [feature_names[i] for i in indices], rotation=45)
plt.tight_layout()
plt.savefig(feature_importance_plot_path)
print(f"Feature importance plot saved to {feature_importance_plot_path}")

# ================== Partial dependence plots ==================
features_to_plot = [indices[0], indices[1]]  # Select the two most important features for plotting

fig, ax = plt.subplots(figsize=(10, 6))
plot_partial_dependence(rf, X_train, features_to_plot, ax=ax, feature_names=feature_names)
plt.tight_layout()
plt.savefig(partial_dependence_plot_path)
print(f"Partial dependence plot saved to {partial_dependence_plot_path}")

# ================== Learning curve ==================
train_sizes, train_scores, test_scores = learning_curve(rf, X, y, cv=5, scoring='r2', n_jobs=-1)
train_scores_mean = np.mean(train_scores, axis=1)
test_scores_mean = np.mean(test_scores, axis=1)

plt.figure(figsize=(10, 6))
plt.plot(train_sizes, train_scores_mean, 'o-', color="r", label="Training score")
plt.plot(train_sizes, test_scores_mean, 'o-', color="g", label="Cross-validation score")
plt.xlabel("Training examples")
plt.ylabel("Score")
plt.title("Learning Curve")
plt.legend(loc="best")
plt.tight_layout()
plt.savefig(learning_curve_plot_path)
print(f"Learning curve plot saved to {learning_curve_plot_path}")

