import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

# Global variables to store the trained model and label encoder
model = None
lc = None

def train_model():
    """Train the model once when the module is imported"""
    global model, lc
    
    # Load the CSV file into a DataFrame
    df = pd.read_csv("dataset.csv")
    
    print(f"Dataset loaded: {len(df)} records")
    print(f"Weather distribution:\n{df['weather'].value_counts()}")

    # Handling skewed distributions
    df["precipitation"] = np.sqrt(df["precipitation"])
    df["wind"] = np.sqrt(df["wind"])

    # Label encoding the "weather" column
    lc = LabelEncoder()
    df["weather"] = lc.fit_transform(df["weather"])
    
    print(f"Weather classes: {lc.classes_}")

    # Convert "date" column to datetime format
    df["date"] = pd.to_datetime(df["date"])

    # Convert the "date" column to numeric (days since epoch)
    df["date"] = (df["date"] - pd.Timestamp("1970-01-01")) // pd.Timedelta('1d')

    # Create X by excluding "weather" column
    feature_cols = ["date", "precipitation", "temp_max", "temp_min", "wind", "humidity", "pressure"]
    X = df[feature_cols].values
    
    # Create y
    y = df["weather"].values

    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Use Random Forest for better predictions (more robust)
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42
    )

    # Train the model
    model.fit(X_train, y_train)
    
    # Print accuracy
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)
    print(f"Model trained with {X.shape[1]} features")
    print(f"Training accuracy: {train_score:.2%}")
    print(f"Testing accuracy: {test_score:.2%}")

def process_inputs(inputs, humidity=65, pressure=1013):
    """Process inputs and make predictions using the pre-trained model
    
    Args:
        inputs: List of [date, precipitation, temp_max, temp_min, wind]
        humidity: Humidity value (default 65)
        pressure: Pressure value (default 1013)
    """
    global model, lc
    
    # Initialize model if not already trained
    if model is None:
        train_model()
    
    # Process the inputs - now with 7 features to match training data
    date_str = inputs[0]
    precipitation = float(inputs[1])
    temp_max = float(inputs[2])
    temp_min = float(inputs[3])
    wind = float(inputs[4])
    
    # Convert date to numeric (days since epoch)
    try:
        date_dt = pd.to_datetime(date_str)
        date_numeric = (date_dt - pd.Timestamp("1970-01-01")) // pd.Timedelta('1d')
    except:
        date_numeric = 19000  # Default value if date parsing fails
    
    # Apply same transformations as training
    precipitation_transformed = np.sqrt(precipitation)
    wind_transformed = np.sqrt(wind)
    
    # Create feature array with all 7 features
    X_new = np.array([[
        date_numeric,
        precipitation_transformed,
        temp_max,
        temp_min,
        wind_transformed,
        float(humidity),
        float(pressure)
    ]])
    
    # Make prediction
    prediction = model.predict(X_new)
    
    # Get prediction probabilities
    probabilities = model.predict_proba(X_new)[0]
    
    # Decode the predicted label
    predicted_weather = lc.inverse_transform(prediction)[0]
    
    # Print debug info
    print(f"\nPrediction Debug:")
    print(f"  Input: date={date_str}, precip={precipitation}, temp_max={temp_max}, temp_min={temp_min}, wind={wind}")
    print(f"  Humidity={humidity}, Pressure={pressure}")
    print(f"  Predicted: {predicted_weather}")
    print(f"  Probabilities: {dict(zip(lc.classes_, probabilities.round(3)))}")

    return predicted_weather

# Train the model when the module is imported
train_model()