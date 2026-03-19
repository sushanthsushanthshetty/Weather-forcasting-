#!/usr/bin/env python3
"""
Generate a comprehensive weather dataset from 2012 to January 2026
with realistic weather patterns matching the example format
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Start date and end date
start_date = datetime(2012, 1, 1)
end_date = datetime(2026, 1, 31)

# Generate dates
dates = []
current_date = start_date
while current_date <= end_date:
    dates.append(current_date.strftime('%Y-%m-%d'))
    current_date += timedelta(days=1)

print(f"Generating data for {len(dates)} days...")
print(f"Date range: {dates[0]} to {dates[-1]}")

def get_season(month):
    """Get season from month"""
    if month in [12, 1, 2]:
        return 'winter'
    elif month in [3, 4, 5]:
        return 'spring'
    elif month in [6, 7, 8]:
        return 'summer'
    else:
        return 'fall'

def generate_realistic_weather(date_str):
    """Generate realistic weather data matching the example format"""
    date = datetime.strptime(date_str, '%Y-%m-%d')
    month = date.month
    season = get_season(month)
    
    # Base temperatures by season (realistic ranges)
    if season == 'winter':
        temp_max_base = random.uniform(0, 12)
        temp_min_base = temp_max_base - random.uniform(5, 12)
    elif season == 'spring':
        temp_max_base = random.uniform(10, 20)
        temp_min_base = temp_max_base - random.uniform(5, 10)
    elif season == 'summer':
        temp_max_base = random.uniform(22, 32)
        temp_min_base = temp_max_base - random.uniform(8, 15)
    else:  # fall
        temp_max_base = random.uniform(8, 18)
        temp_min_base = temp_max_base - random.uniform(5, 10)
    
    # Determine weather type based on season and random factors
    weather_prob = random.random()
    
    if season == 'winter':
        if weather_prob < 0.35:
            weather = 'rain'
            precipitation = round(random.uniform(5, 25), 1)
            humidity = random.randint(80, 95)
            pressure = random.randint(990, 1008)
        elif weather_prob < 0.55:
            weather = 'snow'
            precipitation = round(random.uniform(5, 30), 1)
            humidity = random.randint(85, 98)
            pressure = random.randint(985, 1000)
        elif weather_prob < 0.75:
            weather = 'sun'
            precipitation = 0.0
            humidity = random.randint(35, 55)
            pressure = random.randint(1015, 1028)
        elif weather_prob < 0.88:
            weather = 'drizzle'
            precipitation = round(random.uniform(0.5, 5), 1)
            humidity = random.randint(70, 85)
            pressure = random.randint(1005, 1015)
        else:
            weather = 'fog'
            precipitation = 0.0
            humidity = random.randint(85, 100)
            pressure = random.randint(1008, 1020)
            
    elif season == 'spring':
        if weather_prob < 0.30:
            weather = 'rain'
            precipitation = round(random.uniform(2, 20), 1)
            humidity = random.randint(75, 92)
            pressure = random.randint(995, 1010)
        elif weather_prob < 0.65:
            weather = 'sun'
            precipitation = 0.0
            humidity = random.randint(35, 55)
            pressure = random.randint(1015, 1025)
        elif weather_prob < 0.82:
            weather = 'drizzle'
            precipitation = round(random.uniform(0.5, 4), 1)
            humidity = random.randint(70, 85)
            pressure = random.randint(1005, 1018)
        elif weather_prob < 0.92:
            weather = 'fog'
            precipitation = 0.0
            humidity = random.randint(80, 95)
            pressure = random.randint(1010, 1022)
        else:
            weather = 'snow'
            precipitation = round(random.uniform(1, 8), 1)
            humidity = random.randint(80, 95)
            pressure = random.randint(990, 1005)
            
    elif season == 'summer':
        if weather_prob < 0.15:
            weather = 'rain'
            precipitation = round(random.uniform(1, 15), 1)
            humidity = random.randint(70, 90)
            pressure = random.randint(1000, 1012)
        elif weather_prob < 0.70:
            weather = 'sun'
            precipitation = 0.0
            humidity = random.randint(30, 50)
            pressure = random.randint(1015, 1028)
        elif weather_prob < 0.88:
            weather = 'drizzle'
            precipitation = round(random.uniform(0.2, 3), 1)
            humidity = random.randint(65, 80)
            pressure = random.randint(1008, 1020)
        else:
            weather = 'fog'
            precipitation = 0.0
            humidity = random.randint(75, 90)
            pressure = random.randint(1012, 1022)
            
    else:  # fall
        if weather_prob < 0.40:
            weather = 'rain'
            precipitation = round(random.uniform(3, 25), 1)
            humidity = random.randint(78, 95)
            pressure = random.randint(992, 1010)
        elif weather_prob < 0.65:
            weather = 'sun'
            precipitation = 0.0
            humidity = random.randint(38, 58)
            pressure = random.randint(1015, 1026)
        elif weather_prob < 0.82:
            weather = 'drizzle'
            precipitation = round(random.uniform(0.5, 5), 1)
            humidity = random.randint(72, 88)
            pressure = random.randint(1005, 1018)
        elif weather_prob < 0.92:
            weather = 'fog'
            precipitation = 0.0
            humidity = random.randint(82, 98)
            pressure = random.randint(1008, 1020)
        else:
            weather = 'snow'
            precipitation = round(random.uniform(1, 10), 1)
            humidity = random.randint(80, 95)
            pressure = random.randint(988, 1005)
    
    # Adjust temperature based on weather
    if weather == 'sun':
        temp_max_base += random.uniform(1, 4)
        temp_min_base += random.uniform(0, 2)
    elif weather == 'rain':
        temp_max_base -= random.uniform(1, 3)
        temp_min_base -= random.uniform(0, 2)
    elif weather == 'snow':
        temp_max_base -= random.uniform(3, 8)
        temp_min_base -= random.uniform(2, 6)
    elif weather == 'fog':
        temp_max_base -= random.uniform(0, 2)
    
    # Generate wind speed based on weather
    if weather in ['rain', 'snow']:
        wind = round(random.uniform(10, 30), 1)
    elif weather == 'drizzle':
        wind = round(random.uniform(5, 18), 1)
    else:
        wind = round(random.uniform(3, 15), 1)
    
    # Round temperatures
    temp_max = round(temp_max_base, 1)
    temp_min = round(temp_min_base, 1)
    
    return {
        'date': date_str,
        'precipitation': precipitation,
        'temp_max': temp_max,
        'temp_min': temp_min,
        'wind': wind,
        'humidity': humidity,
        'pressure': pressure,
        'weather': weather
    }

# Generate data for all dates
data = []
for date in dates:
    data.append(generate_realistic_weather(date))

# Create DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv('dataset.csv', index=False)

print(f'\nDataset created with {len(df)} records')
print(f'Date range: {df["date"].min()} to {df["date"].max()}')
print(f'Columns: {list(df.columns)}')
print(f'\nWeather distribution:')
print(df['weather'].value_counts())
print(f'\nFirst 10 rows:')
print(df.head(10).to_string())
print(f'\nLast 5 rows:')
print(df.tail(5).to_string())
print(f'\nDataset saved to dataset.csv')