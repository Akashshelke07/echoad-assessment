import pandas as pd
import joblib
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

np.random.seed(42)
N = 50000

site_categories = ['news','sports','entertainment','technology','finance','health','travel']
device_types    = ['mobile','desktop','tablet']
user_regions    = ['north','south','east','west','central']
ad_positions    = ['top','middle','bottom','sidebar']

site_category = np.random.choice(site_categories, N)
device_type   = np.random.choice(device_types, N, p=[0.55,0.35,0.10])
user_region   = np.random.choice(user_regions, N)
ad_position   = np.random.choice(ad_positions, N, p=[0.30,0.25,0.25,0.20])
user_age      = np.random.randint(18, 65, N)
bid_price     = np.round(np.random.uniform(0.10, 5.00, N), 2)

# Much stronger CTR signals so model learns clear high/low patterns
ctr_prob = np.zeros(N)

# Position is the strongest signal
ctr_prob += np.where(ad_position == 'top',     0.55, 0)
ctr_prob += np.where(ad_position == 'middle',  0.35, 0)
ctr_prob += np.where(ad_position == 'bottom',  0.15, 0)
ctr_prob += np.where(ad_position == 'sidebar', 0.05, 0)

# Device signal
ctr_prob += np.where(device_type == 'mobile',  0.20, 0)
ctr_prob += np.where(device_type == 'tablet',  0.10, 0)
ctr_prob += np.where(device_type == 'desktop', 0.00, 0)

# Category signal
ctr_prob += np.where(site_category == 'technology',   0.15, 0)
ctr_prob += np.where(site_category == 'finance',      0.12, 0)
ctr_prob += np.where(site_category == 'health',       0.10, 0)
ctr_prob += np.where(site_category == 'sports',       0.08, 0)
ctr_prob += np.where(site_category == 'entertainment',0.05, 0)
ctr_prob += np.where(site_category == 'travel',       0.03, 0)
ctr_prob += np.where(site_category == 'news',         0.01, 0)

# Age signal — younger users click more
ctr_prob += np.where(user_age <= 25, 0.10, 0)
ctr_prob += np.where((user_age > 25) & (user_age <= 35), 0.05, 0)

ctr_prob = np.clip(ctr_prob, 0.01, 0.99)
click = np.random.binomial(1, ctr_prob)

df = pd.DataFrame({
    'site_category': site_category,
    'device_type':   device_type,
    'user_region':   user_region,
    'user_age':      user_age,
    'bid_price':     bid_price,
    'ad_position':   ad_position,
    'click':         click
})

X = df[['site_category','device_type','user_region','user_age','bid_price','ad_position']]
y = df['click']

preprocessor = ColumnTransformer(transformers=[
    ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False),
     ['site_category','device_type','user_region','ad_position']),
    ('num', StandardScaler(), ['user_age','bid_price']),
])

pipeline = Pipeline([
    ('preprocessor', preprocessor),
    ('classifier', LogisticRegression(max_iter=1000, random_state=42, C=0.01))
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
pipeline.fit(X_train, y_train)
print(f"Accuracy: {accuracy_score(y_test, pipeline.predict(X_test)):.3f}")

# Verify high scores are now possible
test_high = pd.DataFrame([{
    'site_category': 'technology', 'device_type': 'mobile',
    'user_region': 'west', 'user_age': 22,
    'bid_price': 4.50, 'ad_position': 'top'
}])
prob = pipeline.predict_proba(test_high)[0][1]
print(f"Sample high-value prediction: {prob:.3f} (should be > 0.70)")

joblib.dump(pipeline, 'models/ctr_pipeline.pkl')
print("✅ Model retrained and saved!")