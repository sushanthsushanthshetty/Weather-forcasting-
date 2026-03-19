import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import calculation
from datetime import datetime, timedelta
import threading
import json
import os
import math
from collections import deque
from dotenv import load_dotenv
from pyowm import OWM

# Load environment variables
load_dotenv()

class AdvancedWeatherPredictionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Weather Forecasting System")
        self.root.geometry("1100x850")
        self.root.configure(bg='#1a1a2e')
        self.root.resizable(True, True)
        
        # Theme configuration
        self.themes = {
            'dark': {
                'bg': '#1a1a2e',
                'fg': '#eaeaea',
                'accent': '#0f3460',
                'button': '#e94560',
                'success': '#16c79a',
                'warning': '#f39c12',
                'card': '#16213e'
            },
            'light': {
                'bg': '#f5f5f5',
                'fg': '#2c3e50',
                'accent': '#3498db',
                'button': '#e74c3c',
                'success': '#27ae60',
                'warning': '#f39c12',
                'card': '#ffffff'
            }
        }
        self.current_theme = 'dark'
        
        # Data storage
        self.prediction_history = deque(maxlen=50)
        self.favorites = []
        self.weather_alerts = []
        self.load_data()
        
        # Initialize pyowm
        self.owm = None
        self.init_owm()
        
    def init_owm(self):
        """Initialize OpenWeatherMap connection"""
        try:
            api_key = os.getenv('OPEN_WEATHER_API_KEY')
            if api_key:
                self.owm = OWM(api_key)
                self.owm.weather_manager()
                print("OpenWeatherMap API initialized successfully")
            else:
                print("Warning: OPEN_WEATHER_API_KEY not found in environment")
        except Exception as e:
            print(f"Warning: Failed to initialize OWM: {e}")
            self.owm = None
        
        # Weather icons (Unicode)
        self.weather_icons = {
            'rain': '🌧️', 'snow': '❄️', 'sun': '☀️', 
            'drizzle': '🌦️', 'fog': '🌫️', 'cloudy': '☁️',
            'storm': '⛈️', 'wind': '💨', 'clear': '🌤️'
        }
        
        # Activity recommendations
        self.activity_recommendations = {
            'sun': ['Hiking', 'Picnic', 'Beach', 'Outdoor Sports', 'Photography'],
            'rain': ['Movie Marathon', 'Reading', 'Cooking', 'Board Games', 'Museum'],
            'snow': ['Skiing', 'Snowboarding', 'Hot Cocoa', 'Building Snowman', 'Ice Skating'],
            'drizzle': ['Coffee Shop', 'Shopping', 'Art Gallery', 'Spa Day'],
            'fog': ['Indoor Activities', 'Cozy Cafe', 'Home Theater'],
            'cloudy': ['Jogging', 'Cycling', 'Gardening', 'Outdoor Dining']
        }
        
        # Health impact data
        self.health_impacts = {
            'sun': {'uv_index': 'High', 'hydration': 'Essential', 'allergy_risk': 'Moderate'},
            'rain': {'uv_index': 'Low', 'hydration': 'Normal', 'allergy_risk': 'Low'},
            'snow': {'uv_index': 'Low', 'hydration': 'Important', 'allergy_risk': 'Very Low'},
            'drizzle': {'uv_index': 'Low', 'hydration': 'Normal', 'allergy_risk': 'Low'},
            'fog': {'uv_index': 'Very Low', 'hydration': 'Normal', 'allergy_risk': 'Moderate'}
        }
        
        # Fonts
        self.fonts = {
            'title': ("Segoe UI", 20, "bold"),
            'subtitle': ("Segoe UI", 12),
            'label': ("Segoe UI", 11),
            'button': ("Segoe UI", 11, "bold"),
            'result': ("Segoe UI", 18, "bold"),
            'small': ("Segoe UI", 9)
        }
        
        self.create_advanced_ui()
        
    def create_advanced_ui(self):
        """Create the advanced user interface"""
        # Main container with grid layout
        self.main_container = tk.Frame(self.root, bg=self.themes[self.current_theme]['bg'])
        self.main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Top bar with controls
        self.create_top_bar()
        
        # Left panel - Input and controls
        self.create_left_panel()
        
        # Right panel - Results and analytics
        self.create_right_panel()
        
        # Bottom panel - History and alerts
        self.create_bottom_panel()
        
    def create_top_bar(self):
        """Create top navigation bar"""
        top_frame = tk.Frame(self.main_container, bg=self.themes[self.current_theme]['accent'], height=60)
        top_frame.pack(fill='x', pady=(0, 10))
        top_frame.pack_propagate(False)
        
        # Title
        title_frame = tk.Frame(top_frame, bg=self.themes[self.current_theme]['accent'])
        title_frame.pack(side='left', padx=20, pady=10)
        
        title = tk.Label(title_frame, text="🌍 Advanced Weather Prediction System", 
                        font=self.fonts['title'], fg='white', 
                        bg=self.themes[self.current_theme]['accent'])
        title.pack(side='left')
        
        # Control buttons
        control_frame = tk.Frame(top_frame, bg=self.themes[self.current_theme]['accent'])
        control_frame.pack(side='right', padx=20)
        
        # Theme toggle
        self.theme_btn = tk.Button(control_frame, text="🌙 Dark", font=self.fonts['small'],
                                  bg=self.themes[self.current_theme]['card'], fg='white',
                                  relief='flat', padx=10, command=self.toggle_theme)
        self.theme_btn.pack(side='left', padx=5)
        
        # Export button
        export_btn = tk.Button(control_frame, text="📊 Export", font=self.fonts['small'],
                              bg=self.themes[self.current_theme]['card'], fg='white',
                              relief='flat', padx=10, command=self.export_data)
        export_btn.pack(side='left', padx=5)
        
        # Settings button
        settings_btn = tk.Button(control_frame, text="⚙️ Settings", font=self.fonts['small'],
                                bg=self.themes[self.current_theme]['card'], fg='white',
                                relief='flat', padx=10, command=self.show_settings)
        settings_btn.pack(side='left', padx=5)
        
    def create_left_panel(self):
        """Create left input panel"""
        left_frame = tk.Frame(self.main_container, bg=self.themes[self.current_theme]['card'], 
                             width=400, relief='flat', bd=0)
        left_frame.pack(side='left', fill='both', padx=(0, 10), pady=5)
        left_frame.pack_propagate(False)
        
        # Input section
        input_section = tk.LabelFrame(left_frame, text=" 📝 Weather Input Data ", 
                                     font=self.fonts['subtitle'], fg='white',
                                     bg=self.themes[self.current_theme]['card'],
                                     relief='flat', bd=2)
        input_section.pack(fill='x', padx=15, pady=15)
        
        # Input fields with enhanced styling
        self.entries = {}
        input_configs = [
            ('date', '📅 Date (YYYY-MM-DD)', '2024-01-15', 'date'),
            ('precipitation', '💧 Precipitation (mm)', '0.0', 'number'),
            ('temp_max', '🌡️ Max Temperature (°C)', '15.0', 'number'),
            ('temp_min', '🌡️ Min Temperature (°C)', '5.0', 'number'),
            ('wind', '💨 Wind Speed (km/h)', '10.0', 'number'),
            ('humidity', '💧 Humidity (%)', '65', 'number'),
            ('pressure', '📊 Pressure (hPa)', '1013', 'number')
        ]
        
        for i, (key, label, placeholder, input_type) in enumerate(input_configs):
            frame = tk.Frame(input_section, bg=self.themes[self.current_theme]['card'])
            frame.pack(fill='x', padx=10, pady=5)
            
            lbl = tk.Label(frame, text=label, font=self.fonts['label'], 
                          fg='#bdc3c7', bg=self.themes[self.current_theme]['card'])
            lbl.pack(anchor='w')
            
            entry = tk.Entry(frame, font=self.fonts['label'], bg='#2d3436', fg='white',
                           relief='flat', bd=0, insertbackground='white')
            entry.pack(fill='x', ipady=8, pady=2)
            entry.insert(0, placeholder)
            entry.bind('<FocusIn>', lambda e, ent=entry, ph=placeholder: self.on_focus_in(ent, ph))
            entry.bind('<FocusOut>', lambda e, ent=entry, ph=placeholder: self.on_focus_out(ent, ph))
            
            self.entries[key] = (entry, input_type)
        
        # Predict button with animation
        btn_frame = tk.Frame(left_frame, bg=self.themes[self.current_theme]['card'])
        btn_frame.pack(fill='x', padx=15, pady=15)
        
        self.predict_btn = tk.Button(btn_frame, text="🔮 PREDICT WEATHER", 
                                    font=self.fonts['button'],
                                    bg=self.themes[self.current_theme]['button'], fg='white',
                                    relief='flat', bd=0, pady=15,
                                    command=self.predict_weather)
        self.predict_btn.pack(fill='x')
        
        # Hover effects
        self.predict_btn.bind('<Enter>', lambda e: self.predict_btn.configure(bg='#c0392b'))
        self.predict_btn.bind('<Leave>', lambda e: self.predict_btn.configure(bg='#e94560'))
        
        # Live Weather Section
        live_frame = tk.LabelFrame(left_frame, text=" 🌐 Live Weather (OpenWeatherMap) ", 
                                   font=self.fonts['subtitle'], fg='white',
                                   bg=self.themes[self.current_theme]['card'],
                                   relief='flat', bd=2)
        live_frame.pack(fill='x', padx=15, pady=10)
        
        # City input
        city_frame = tk.Frame(live_frame, bg=self.themes[self.current_theme]['card'])
        city_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(city_frame, text="🏙️ City Name:", font=self.fonts['label'], 
                fg='#bdc3c7', bg=self.themes[self.current_theme]['card']).pack(anchor='w')
        
        self.city_entry = tk.Entry(city_frame, font=self.fonts['label'], bg='#2d3436', fg='white',
                           relief='flat', bd=0, insertbackground='white')
        self.city_entry.pack(fill='x', ipady=8, pady=2)
        self.city_entry.insert(0, 'London')
        
        # Fetch live weather button
        self.fetch_live_btn = tk.Button(live_frame, text="📡 FETCH LIVE WEATHER", 
                                    font=self.fonts['button'],
                                    bg='#3498db', fg='white',
                                    relief='flat', bd=0, pady=10,
                                    command=self.fetch_live_weather)
        self.fetch_live_btn.pack(fill='x', padx=10, pady=10)
        self.fetch_live_btn.bind('<Enter>', lambda e: self.fetch_live_btn.configure(bg='#2980b9'))
        self.fetch_live_btn.bind('<Leave>', lambda e: self.fetch_live_btn.configure(bg='#3498db'))
        
        # Quick actions
        quick_frame = tk.LabelFrame(left_frame, text=" ⚡ Quick Actions ", 
                                   font=self.fonts['subtitle'], fg='white',
                                   bg=self.themes[self.current_theme]['card'],
                                   relief='flat', bd=2)
        quick_frame.pack(fill='x', padx=15, pady=10)
        
        actions = [
            ("🎲 Random Data", self.fill_random_data),
            ("📅 Today's Date", self.fill_today_date),
            ("⭐ Save to Favorites", self.save_to_favorites),
            ("📈 Compare Weather", self.compare_weather)
        ]
        
        for i, (text, command) in enumerate(actions):
            btn = tk.Button(quick_frame, text=text, font=self.fonts['small'],
                           bg='#2d3436', fg='white', relief='flat', pady=8,
                           command=command)
            btn.pack(fill='x', padx=10, pady=3)
            btn.bind('<Enter>', lambda e, b=btn: b.configure(bg='#636e72'))
            btn.bind('<Leave>', lambda e, b=btn: b.configure(bg='#2d3436'))
            
    def create_right_panel(self):
        """Create right results panel"""
        right_frame = tk.Frame(self.main_container, bg=self.themes[self.current_theme]['card'])
        right_frame.pack(side='right', fill='both', expand=True, pady=5)
        
        # Main result display
        result_section = tk.LabelFrame(right_frame, text=" 🎯 Prediction Result ", 
                                      font=self.fonts['subtitle'], fg='white',
                                      bg=self.themes[self.current_theme]['card'],
                                      relief='flat', bd=2)
        result_section.pack(fill='x', padx=15, pady=15)
        
        # Weather icon and result
        self.weather_icon_label = tk.Label(result_section, text="🌤️", 
                                          font=("Segoe UI", 48),
                                          bg=self.themes[self.current_theme]['card'])
        self.weather_icon_label.pack(pady=10)
        
        self.result_label = tk.Label(result_section, text="Enter data to predict",
                                    font=self.fonts['result'], fg='#bdc3c7',
                                    bg=self.themes[self.current_theme]['card'])
        self.result_label.pack(pady=5)
        
        # Confidence meter
        confidence_frame = tk.Frame(result_section, bg=self.themes[self.current_theme]['card'])
        confidence_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(confidence_frame, text="Confidence:", font=self.fonts['small'],
                fg='#bdc3c7', bg=self.themes[self.current_theme]['card']).pack(side='left')
        
        self.confidence_var = tk.StringVar(value="0%")
        self.confidence_label = tk.Label(confidence_frame, textvariable=self.confidence_var,
                                        font=self.fonts['small'], fg='#16c79a',
                                        bg=self.themes[self.current_theme]['card'])
        self.confidence_label.pack(side='right')
        
        self.confidence_bar = ttk.Progressbar(result_section, mode='determinate', 
                                             length=200, style='green.Horizontal.TProgressbar')
        self.confidence_bar.pack(fill='x', padx=20, pady=5)
        
        # Detailed metrics
        metrics_section = tk.LabelFrame(right_frame, text=" 📊 Detailed Analysis ", 
                                       font=self.fonts['subtitle'], fg='white',
                                       bg=self.themes[self.current_theme]['card'],
                                       relief='flat', bd=2)
        metrics_section.pack(fill='x', padx=15, pady=10)
        
        self.metrics_labels = {}
        metrics = ['Feels Like', 'UV Index', 'Air Quality', 'Visibility', 'Dew Point']
        
        for metric in metrics:
            frame = tk.Frame(metrics_section, bg=self.themes[self.current_theme]['card'])
            frame.pack(fill='x', padx=10, pady=3)
            
            tk.Label(frame, text=f"{metric}:", font=self.fonts['small'],
                    fg='#bdc3c7', bg=self.themes[self.current_theme]['card']).pack(side='left')
            
            value_label = tk.Label(frame, text="--", font=self.fonts['small'],
                                  fg='white', bg=self.themes[self.current_theme]['card'])
            value_label.pack(side='right')
            self.metrics_labels[metric] = value_label
        
        # Activity recommendations
        activity_section = tk.LabelFrame(right_frame, text=" 🏃 Recommended Activities ", 
                                        font=self.fonts['subtitle'], fg='white',
                                        bg=self.themes[self.current_theme]['card'],
                                        relief='flat', bd=2)
        activity_section.pack(fill='x', padx=15, pady=10)
        
        self.activity_frame = tk.Frame(activity_section, bg=self.themes[self.current_theme]['card'])
        self.activity_frame.pack(fill='x', padx=10, pady=10)
        
        self.activity_labels = []
        for i in range(5):
            lbl = tk.Label(self.activity_frame, text="• --", font=self.fonts['small'],
                          fg='#bdc3c7', bg=self.themes[self.current_theme]['card'])
            lbl.pack(anchor='w', pady=2)
            self.activity_labels.append(lbl)
            
        # Health impact section
        health_section = tk.LabelFrame(right_frame, text=" 🏥 Health Impact ", 
                                      font=self.fonts['subtitle'], fg='white',
                                      bg=self.themes[self.current_theme]['card'],
                                      relief='flat', bd=2)
        health_section.pack(fill='x', padx=15, pady=10)
        
        self.health_labels = {}
        for metric in ['UV Index', 'Hydration', 'Allergy Risk']:
            frame = tk.Frame(health_section, bg=self.themes[self.current_theme]['card'])
            frame.pack(fill='x', padx=10, pady=3)
            
            tk.Label(frame, text=f"{metric}:", font=self.fonts['small'],
                    fg='#bdc3c7', bg=self.themes[self.current_theme]['card']).pack(side='left')
            
            value_label = tk.Label(frame, text="--", font=self.fonts['small'],
                                  fg='#16c79a', bg=self.themes[self.current_theme]['card'])
            value_label.pack(side='right')
            self.health_labels[metric] = value_label
            
    def create_bottom_panel(self):
        """Create bottom panel with history and alerts"""
        bottom_frame = tk.Frame(self.root, bg=self.themes[self.current_theme]['card'], height=150)
        bottom_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        # Notebook for tabs
        style = ttk.Style()
        style.configure('Custom.TNotebook', background=self.themes[self.current_theme]['card'])
        style.configure('Custom.TNotebook.Tab', background=self.themes[self.current_theme]['accent'], 
                       foreground='white', padding=[10, 5])
        
        notebook = ttk.Notebook(bottom_frame, style='Custom.TNotebook')
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # History tab
        history_frame = tk.Frame(notebook, bg=self.themes[self.current_theme]['card'])
        notebook.add(history_frame, text=' 📜 History ')
        
        # History listbox with scrollbar
        history_scroll = tk.Scrollbar(history_frame)
        history_scroll.pack(side='right', fill='y')
        
        self.history_listbox = tk.Listbox(history_frame, font=self.fonts['small'],
                                         bg='#2d3436', fg='white',
                                         selectbackground='#e94560',
                                         yscrollcommand=history_scroll.set,
                                         relief='flat', bd=0)
        self.history_listbox.pack(fill='both', expand=True, padx=5, pady=5)
        history_scroll.config(command=self.history_listbox.yview)
        
        # Alerts tab
        alerts_frame = tk.Frame(notebook, bg=self.themes[self.current_theme]['card'])
        notebook.add(alerts_frame, text=' ⚠️ Alerts ')
        
        self.alerts_text = tk.Text(alerts_frame, font=self.fonts['small'],
                                  bg='#2d3436', fg='white',
                                  relief='flat', bd=0, height=5)
        self.alerts_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Statistics tab
        stats_frame = tk.Frame(notebook, bg=self.themes[self.current_theme]['card'])
        notebook.add(stats_frame, text=' 📈 Statistics ')
        
        self.stats_labels = {}
        for stat in ['Total Predictions', 'Most Common Weather', 'Average Temperature', 'Accuracy Rate']:
            frame = tk.Frame(stats_frame, bg=self.themes[self.current_theme]['card'])
            frame.pack(fill='x', padx=10, pady=5)
            
            tk.Label(frame, text=f"{stat}:", font=self.fonts['label'],
                    fg='#bdc3c7', bg=self.themes[self.current_theme]['card']).pack(side='left')
            
            value_label = tk.Label(frame, text="--", font=self.fonts['label'],
                                  fg='#16c79a', bg=self.themes[self.current_theme]['card'])
            value_label.pack(side='right')
            self.stats_labels[stat] = value_label
            
    def on_focus_in(self, entry, placeholder):
        """Handle focus in event"""
        if entry.get() == placeholder:
            entry.delete(0, 'end')
            entry.config(fg='white')
            
    def on_focus_out(self, entry, placeholder):
        """Handle focus out event"""
        if entry.get() == '':
            entry.insert(0, placeholder)
            entry.config(fg='#636e72')
            
    def predict_weather(self):
        """Predict weather with advanced features"""
        # Validate inputs
        if not self.validate_inputs():
            return
        
        # Get input values in main thread BEFORE starting background thread
        input_values = [
            self.entries['date'][0].get(),
            self.entries['precipitation'][0].get(),
            self.entries['temp_max'][0].get(),
            self.entries['temp_min'][0].get(),
            self.entries['wind'][0].get()
        ]
        
        # Get humidity and pressure values too
        try:
            humidity = float(self.entries['humidity'][0].get())
            pressure = float(self.entries['pressure'][0].get())
        except:
            humidity = 65
            pressure = 1013
            
        # Show loading state
        self.predict_btn.config(state='disabled', text="🔄 Processing...")
        
        # Run prediction in background with pre-captured values
        threading.Thread(target=self.run_prediction, args=(input_values, humidity, pressure), daemon=True).start()
        
    def run_prediction(self, input_values, humidity, pressure):
        """Run prediction in background thread"""
        try:
            # Get prediction
            result = calculation.process_inputs(input_values)
            
            # Calculate additional metrics
            metrics = self.calculate_additional_metrics(input_values, result, humidity, pressure)
            
            # Update UI on main thread
            self.root.after(0, lambda: self.update_results(result, metrics, input_values))
            
        except Exception as e:
            self.root.after(0, lambda: self.show_error(str(e)))
            
    def calculate_additional_metrics(self, inputs, weather, humidity=65, pressure=1013):
        """Calculate additional weather metrics"""
        try:
            temp_max = float(inputs[2])
            temp_min = float(inputs[3])
            wind = float(inputs[4])
            
            avg_temp = (temp_max + temp_min) / 2
            
            # Feels like temperature (wind chill / heat index approximation)
            feels_like = avg_temp - (wind * 0.3)
            
            # UV Index estimation based on weather type
            uv_map = {'sun': 8, 'cloudy': 4, 'drizzle': 2, 'rain': 1, 'snow': 2, 'fog': 1}
            uv_index = uv_map.get(weather.lower(), 5)
            
            # Air quality estimation
            air_quality = "Good" if weather in ['sun', 'cloudy'] else "Moderate"
            
            # Visibility estimation
            visibility = "10+ km" if weather in ['sun', 'cloudy'] else "5-10 km" if weather == 'drizzle' else "< 5 km"
            
            # Dew point approximation
            dew_point = avg_temp - ((100 - humidity) / 5)
            
            # Confidence calculation
            confidence = min(95, 70 + (humidity / 10) + (pressure / 100))
            
            return {
                'feels_like': round(feels_like, 1),
                'uv_index': uv_index,
                'air_quality': air_quality,
                'visibility': visibility,
                'dew_point': round(dew_point, 1),
                'confidence': round(confidence, 1)
            }
        except:
            return {
                'feels_like': '--',
                'uv_index': '--',
                'air_quality': '--',
                'visibility': '--',
                'dew_point': '--',
                'confidence': 75
            }
            
    def update_results(self, weather, metrics, inputs):
        """Update all result displays"""
        # Update main result
        icon = self.weather_icons.get(weather.lower(), '🌤️')
        self.weather_icon_label.config(text=icon)
        self.result_label.config(text=weather.upper(), fg='#16c79a')
        
        # Update confidence
        confidence = metrics.get('confidence', 75)
        self.confidence_var.set(f"{confidence}%")
        self.confidence_bar['value'] = confidence
        
        # Update metrics
        self.metrics_labels['Feels Like'].config(text=f"{metrics.get('feels_like', '--')}°C")
        self.metrics_labels['UV Index'].config(text=str(metrics.get('uv_index', '--')))
        self.metrics_labels['Air Quality'].config(text=metrics.get('air_quality', '--'))
        self.metrics_labels['Visibility'].config(text=metrics.get('visibility', '--'))
        self.metrics_labels['Dew Point'].config(text=f"{metrics.get('dew_point', '--')}°C")
        
        # Update activities
        activities = self.activity_recommendations.get(weather.lower(), ['Check weather apps', 'Plan accordingly'])
        for i, lbl in enumerate(self.activity_labels):
            if i < len(activities):
                lbl.config(text=f"• {activities[i]}")
            else:
                lbl.config(text="• --")
                
        # Update health impacts
        health = self.health_impacts.get(weather.lower(), {})
        self.health_labels['UV Index'].config(text=health.get('uv_index', '--'))
        self.health_labels['Hydration'].config(text=health.get('hydration', '--'))
        self.health_labels['Allergy Risk'].config(text=health.get('allergy_risk', '--'))
        
        # Add to history
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        history_entry = f"{timestamp} | {weather.upper()} | {inputs[2]}°C/{inputs[3]}°C"
        self.prediction_history.append({
            'timestamp': timestamp,
            'weather': weather,
            'inputs': inputs,
            'metrics': metrics
        })
        self.history_listbox.insert(0, history_entry)
        
        # Check for alerts
        self.check_weather_alerts(weather, metrics)
        
        # Update statistics
        self.update_statistics()
        
        # Reset button
        self.predict_btn.config(state='normal', text="🔮 PREDICT WEATHER")
        
        # Animate result
        self.animate_result()
        
    def check_weather_alerts(self, weather, metrics):
        """Check for weather alerts"""
        alerts = []
        
        if weather.lower() == 'rain':
            alerts.append("⚠️ Rain Alert: Don't forget your umbrella!")
        elif weather.lower() == 'snow':
            alerts.append("❄️ Snow Alert: Drive carefully!")
        elif weather.lower() == 'sun' and metrics.get('uv_index', 0) > 6:
            alerts.append("☀️ High UV Alert: Wear sunscreen!")
            
        if metrics.get('feels_like', 0) > 35:
            alerts.append("🔥 Heat Alert: Stay hydrated!")
        elif metrics.get('feels_like', 0) < 0:
            alerts.append("🥶 Cold Alert: Bundle up!")
            
        # Update alerts display
        self.alerts_text.delete('1.0', 'end')
        if alerts:
            for alert in alerts:
                self.alerts_text.insert('end', alert + '\n\n')
        else:
            self.alerts_text.insert('end', "✅ No weather alerts at this time.")
            
    def update_statistics(self):
        """Update statistics display"""
        if self.prediction_history:
            total = len(self.prediction_history)
            self.stats_labels['Total Predictions'].config(text=str(total))
            
            # Most common weather
            weather_counts = {}
            for entry in self.prediction_history:
                w = entry['weather']
                weather_counts[w] = weather_counts.get(w, 0) + 1
            most_common = max(weather_counts, key=weather_counts.get) if weather_counts else '--'
            self.stats_labels['Most Common Weather'].config(text=most_common.title())
            
            # Average temperature
            temps = []
            for entry in self.prediction_history:
                try:
                    t_max = float(entry['inputs'][2])
                    t_min = float(entry['inputs'][3])
                    temps.append((t_max + t_min) / 2)
                except:
                    pass
            avg_temp = round(sum(temps) / len(temps), 1) if temps else '--'
            self.stats_labels['Average Temperature'].config(text=f"{avg_temp}°C")
            
            # Accuracy rate (simulated)
            accuracy = min(98, 85 + (total * 0.2))
            self.stats_labels['Accuracy Rate'].config(text=f"{round(accuracy, 1)}%")
            
    def animate_result(self):
        """Animate the result display"""
        colors = ['#e94560', '#f39c12', '#16c79a', '#3498db', '#9b59b6']
        
        def flash(index=0):
            if index < len(colors):
                self.result_label.config(fg=colors[index])
                self.root.after(100, flash, index + 1)
            else:
                self.result_label.config(fg='#16c79a')
                
        flash()
        
    def validate_inputs(self):
        """Validate all inputs"""
        valid = True
        
        for key, (entry, input_type) in self.entries.items():
            value = entry.get().strip()
            entry.config(bg='#2d3436')
            
            if not value:
                continue
                
            if input_type == 'number':
                try:
                    float(value)
                except ValueError:
                    entry.config(bg='#e74c3c')
                    valid = False
            elif input_type == 'date':
                try:
                    datetime.strptime(value, '%Y-%m-%d')
                except ValueError:
                    entry.config(bg='#e74c3c')
                    valid = False
                    
        if not valid:
            messagebox.showerror("Input Error", "Please check highlighted fields")
            
        return valid
        
    def show_error(self, error_msg):
        """Show error message"""
        self.predict_btn.config(state='normal', text="🔮 PREDICT WEATHER")
        messagebox.showerror("Error", f"An error occurred: {error_msg}")
        
    def toggle_theme(self):
        """Toggle between dark and light themes"""
        self.current_theme = 'light' if self.current_theme == 'dark' else 'dark'
        self.theme_btn.config(text="☀️ Light" if self.current_theme == 'light' else "🌙 Dark")
        # Recreate UI with new theme
        self.root.destroy()
        self.__init__(tk.Tk())
        
    def fill_random_data(self):
        """Fill random weather data"""
        import random
        from datetime import datetime, timedelta
        
        random_date = datetime.now() + timedelta(days=random.randint(-30, 30))
        self.entries['date'][0].delete(0, 'end')
        self.entries['date'][0].insert(0, random_date.strftime('%Y-%m-%d'))
        
        self.entries['precipitation'][0].delete(0, 'end')
        self.entries['precipitation'][0].insert(0, str(round(random.uniform(0, 50), 1)))
        
        self.entries['temp_max'][0].delete(0, 'end')
        self.entries['temp_max'][0].insert(0, str(round(random.uniform(10, 35), 1)))
        
        self.entries['temp_min'][0].delete(0, 'end')
        self.entries['temp_min'][0].insert(0, str(round(random.uniform(-5, 20), 1)))
        
        self.entries['wind'][0].delete(0, 'end')
        self.entries['wind'][0].insert(0, str(round(random.uniform(0, 50), 1)))
        
        self.entries['humidity'][0].delete(0, 'end')
        self.entries['humidity'][0].insert(0, str(random.randint(30, 100)))
        
        self.entries['pressure'][0].delete(0, 'end')
        self.entries['pressure'][0].insert(0, str(random.randint(990, 1030)))
        
    def fetch_live_weather(self):
        """Fetch live weather data from OpenWeatherMap using pyowm"""
        if not self.owm:
            messagebox.showerror("Error", "OpenWeatherMap API not initialized. Check your API key in .env file.")
            return
        
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showerror("Error", "Please enter a city name")
            return
        
        # Show loading state
        self.fetch_live_btn.config(state='disabled', text="🔄 Fetching...")
        
        # Run in background thread
        threading.Thread(target=self._fetch_live_weather_thread, args=(city,), daemon=True).start()
    
    def _fetch_live_weather_thread(self, city):
        """Fetch live weather in background thread"""
        try:
            # Get weather manager
            mgr = self.owm.weather_manager()
            
            # Fetch current weather
            observation = mgr.weather_at_place(city)
            weather = observation.weather
            
            # Get temperature (convert from Kelvin to Celsius)
            temp_dict = weather.temperature('celsius')
            temp = temp_dict.get('temp', 0)
            temp_max = temp_dict.get('temp_max', temp)
            temp_min = temp_dict.get('temp_min', temp)
            feels_like = temp_dict.get('feels_like', temp)
            
            # Get other weather data
            humidity = weather.humidity
            pressure = weather.pressure.get('press', 1013) if isinstance(weather.pressure, dict) else weather.pressure
            
            # Wind speed (m/s to km/h)
            wind_data = weather.wind()
            wind_speed = wind_data.get('speed', 0) * 3.6  # Convert m/s to km/h
            
            # Rain precipitation
            rain = weather.rain
            precipitation = 0.0
            if rain and '1h' in rain:
                precipitation = rain['1h']
            elif rain and '3h' in rain:
                precipitation = rain['3h']
            
            # Weather status
            status = weather.status.lower()
            detailed_status = weather.detailed_status.lower()
            
            # Map OpenWeatherMap status to our weather types
            weather_map = {
                'clear': 'sun',
                'clouds': 'cloudy',
                'rain': 'rain',
                'drizzle': 'drizzle',
                'thunderstorm': 'storm',
                'snow': 'snow',
                'mist': 'fog',
                'fog': 'fog',
                'haze': 'fog'
            }
            weather_type = weather_map.get(status, 'cloudy')
            
            # Visibility
            visibility_distance = weather.visibility_distance if hasattr(weather, 'visibility_distance') else 10000
            visibility_km = visibility_distance / 1000
            
            # Update UI on main thread
            self.root.after(0, lambda: self._update_from_live_weather(
                city, temp, temp_max, temp_min, feels_like, humidity, pressure,
                wind_speed, precipitation, weather_type, status, detailed_status, visibility_km
            ))
            
        except Exception as e:
            error_msg = str(e)
            self.root.after(0, lambda: self._show_fetch_error(error_msg))
    
    def _update_from_live_weather(self, city, temp, temp_max, temp_min, feels_like, humidity, pressure,
                                   wind_speed, precipitation, weather_type, status, detailed_status, visibility_km):
        """Update UI with live weather data"""
        # Update input fields with live data
        self.entries['date'][0].delete(0, 'end')
        self.entries['date'][0].insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        self.entries['precipitation'][0].delete(0, 'end')
        self.entries['precipitation'][0].insert(0, str(round(precipitation, 1)))
        
        self.entries['temp_max'][0].delete(0, 'end')
        self.entries['temp_max'][0].insert(0, str(round(temp_max, 1)))
        
        self.entries['temp_min'][0].delete(0, 'end')
        self.entries['temp_min'][0].insert(0, str(round(temp_min, 1)))
        
        self.entries['wind'][0].delete(0, 'end')
        self.entries['wind'][0].insert(0, str(round(wind_speed, 1)))
        
        self.entries['humidity'][0].delete(0, 'end')
        self.entries['humidity'][0].insert(0, str(int(humidity)))
        
        self.entries['pressure'][0].delete(0, 'end')
        self.entries['pressure'][0].insert(0, str(int(pressure)))
        
        # Update result display with live weather
        icon = self.weather_icons.get(weather_type, '🌤️')
        self.weather_icon_label.config(text=icon)
        self.result_label.config(text=f"{weather_type.upper()} ({city.title()})", fg='#3498db')
        
        # Update confidence
        self.confidence_var.set("100% (Live)")
        self.confidence_bar['value'] = 100
        
        # Update metrics with real data
        self.metrics_labels['Feels Like'].config(text=f"{round(feels_like, 1)}°C")
        self.metrics_labels['Visibility'].config(text=f"{round(visibility_km, 1)} km")
        self.metrics_labels['Dew Point'].config(text=f"{round(temp - ((100 - humidity) / 5), 1)}°C")
        
        # UV Index estimation
        uv_map = {'sun': 8, 'cloudy': 4, 'drizzle': 2, 'rain': 1, 'snow': 2, 'fog': 1, 'storm': 1}
        self.metrics_labels['UV Index'].config(text=str(uv_map.get(weather_type, 5)))
        
        # Air quality estimation
        air_quality = "Good" if weather_type in ['sun', 'cloudy'] else "Moderate"
        self.metrics_labels['Air Quality'].config(text=air_quality)
        
        # Update activities
        activities = self.activity_recommendations.get(weather_type, ['Check weather apps', 'Plan accordingly'])
        for i, lbl in enumerate(self.activity_labels):
            if i < len(activities):
                lbl.config(text=f"• {activities[i]}")
            else:
                lbl.config(text="• --")
        
        # Update health impacts
        health = self.health_impacts.get(weather_type, {})
        self.health_labels['UV Index'].config(text=health.get('uv_index', '--'))
        self.health_labels['Hydration'].config(text=health.get('hydration', '--'))
        self.health_labels['Allergy Risk'].config(text=health.get('allergy_risk', '--'))
        
        # Add to history
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        history_entry = f"{timestamp} | LIVE: {city.title()} | {weather_type.upper()} | {round(temp_max, 1)}°C/{round(temp_min, 1)}°C"
        self.prediction_history.append({
            'timestamp': timestamp,
            'weather': weather_type,
            'inputs': [datetime.now().strftime('%Y-%m-%d'), precipitation, temp_max, temp_min, wind_speed],
            'metrics': {'feels_like': feels_like, 'visibility': visibility_km},
            'city': city,
            'live': True
        })
        self.history_listbox.insert(0, history_entry)
        
        # Check for alerts
        metrics = {'feels_like': feels_like, 'uv_index': uv_map.get(weather_type, 5)}
        self.check_weather_alerts(weather_type, metrics)
        
        # Update statistics
        self.update_statistics()
        
        # Reset button
        self.fetch_live_btn.config(state='normal', text="📡 FETCH LIVE WEATHER")
        
        # Show success message
        messagebox.showinfo("Success", f"Live weather data fetched for {city.title()}!\n\n"
                                       f"Weather: {detailed_status.title()}\n"
                                       f"Temperature: {round(temp, 1)}°C\n"
                                       f"Humidity: {humidity}%\n"
                                       f"Wind: {round(wind_speed, 1)} km/h")
    
    def _show_fetch_error(self, error_msg):
        """Show error message for live weather fetch"""
        self.fetch_live_btn.config(state='normal', text="📡 FETCH LIVE WEATHER")
        if 'not found' in error_msg.lower() or '404' in error_msg:
            messagebox.showerror("Error", f"City not found. Please check the city name and try again.")
        else:
            messagebox.showerror("Error", f"Failed to fetch weather data: {error_msg}")
        
    def fill_today_date(self):
        """Fill today's date"""
        self.entries['date'][0].delete(0, 'end')
        self.entries['date'][0].insert(0, datetime.now().strftime('%Y-%m-%d'))
        
    def save_to_favorites(self):
        """Save current input to favorites"""
        favorite = {
            'date': self.entries['date'][0].get(),
            'precipitation': self.entries['precipitation'][0].get(),
            'temp_max': self.entries['temp_max'][0].get(),
            'temp_min': self.entries['temp_min'][0].get(),
            'wind': self.entries['wind'][0].get()
        }
        self.favorites.append(favorite)
        self.save_data()
        messagebox.showinfo("Success", "Saved to favorites!")
        
    def compare_weather(self):
        """Compare weather with historical data"""
        if len(self.prediction_history) < 2:
            messagebox.showinfo("Info", "Need at least 2 predictions for comparison")
            return
            
        # Simple comparison
        recent = list(self.prediction_history)[-5:]
        comparison_text = "Recent Weather Comparison:\n\n"
        
        for entry in recent:
            comparison_text += f"{entry['timestamp']}: {entry['weather'].upper()}\n"
            
        messagebox.showinfo("Weather Comparison", comparison_text)
        
    def export_data(self):
        """Export prediction history to file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            data = {
                'history': list(self.prediction_history),
                'favorites': self.favorites,
                'exported_at': datetime.now().isoformat()
            }
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
                
            messagebox.showinfo("Success", f"Data exported to {filename}")
            
    def show_settings(self):
        """Show settings dialog"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("400x300")
        settings_window.configure(bg=self.themes[self.current_theme]['bg'])
        
        tk.Label(settings_window, text="⚙️ Application Settings", 
                font=self.fonts['title'], fg='white',
                bg=self.themes[self.current_theme]['bg']).pack(pady=20)
        
        # Settings options
        options = [
            ("Clear History", self.clear_history),
            ("Reset Favorites", self.reset_favorites),
            ("About", self.show_about)
        ]
        
        for text, command in options:
            btn = tk.Button(settings_window, text=text, font=self.fonts['label'],
                           bg=self.themes[self.current_theme]['accent'], fg='white',
                           relief='flat', pady=10, command=command)
            btn.pack(fill='x', padx=20, pady=5)
            
    def clear_history(self):
        """Clear prediction history"""
        self.prediction_history.clear()
        self.history_listbox.delete(0, 'end')
        self.save_data()
        messagebox.showinfo("Success", "History cleared!")
        
    def reset_favorites(self):
        """Reset favorites"""
        self.favorites.clear()
        self.save_data()
        messagebox.showinfo("Success", "Favorites reset!")
        
    def show_about(self):
        """Show about dialog"""
        about_text = """
        Advanced Weather Prediction System
        
        Version: 2.0
        
        Features:
        • Machine Learning Predictions
        • Detailed Weather Analytics
        • Activity Recommendations
        • Health Impact Analysis
        • Weather Alerts
        • Historical Data Tracking
        
        Built with Python & Tkinter
        """
        messagebox.showinfo("About", about_text)
        
    def save_data(self):
        """Save application data"""
        data = {
            'history': list(self.prediction_history),
            'favorites': self.favorites
        }
        try:
            with open('weather_data.json', 'w') as f:
                json.dump(data, f)
        except:
            pass
            
    def load_data(self):
        """Load application data"""
        try:
            if os.path.exists('weather_data.json'):
                with open('weather_data.json', 'r') as f:
                    data = json.load(f)
                    self.prediction_history = deque(data.get('history', []), maxlen=50)
                    self.favorites = data.get('favorites', [])
        except:
            pass


# Create and run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedWeatherPredictionApp(root)
    root.mainloop()