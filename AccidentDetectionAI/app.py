from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import pickle
import numpy as np
import pandas as pd
from datetime import datetime
import os
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'

# MySQL CONNECTION - Updated for MySQL Workbench
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:jennet123@localhost:3306/accident_detection'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Optional: Better connection handling
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'pool_recycle': 300,
}

db = SQLAlchemy(app)

# Database Models
class AccidentPrediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    speed = db.Column(db.Float, nullable=False)
    brake_status = db.Column(db.Integer, nullable=False)
    vehicle_tilt = db.Column(db.Float, nullable=False)
    weather_condition = db.Column(db.String(50), default='Clear')
    road_condition = db.Column(db.String(50), default='Dry')
    time_of_day = db.Column(db.String(20), default='Day')
    driver_fatigue = db.Column(db.Integer, default=0)
    prediction_result = db.Column(db.String(100), nullable=False)
    risk_probability = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    location = db.Column(db.String(200))

    def to_dict(self):
        return {
            'id': self.id,
            'speed': self.speed,
            'brake_status': self.brake_status,
            'vehicle_tilt': self.vehicle_tilt,
            'weather_condition': self.weather_condition,
            'road_condition': self.road_condition,
            'time_of_day': self.time_of_day,
            'driver_fatigue': self.driver_fatigue,
            'prediction_result': self.prediction_result,
            'risk_probability': self.risk_probability,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'location': self.location
        }

# Load the machine learning model
try:
    model = pickle.load(open("models/accident_model.pkl", "rb"))
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

def predict_accident_risk(features):
    """Make prediction with the loaded model"""
    try:
        if model is None:
            return 0, 0.5
        
        prediction = model.predict([features])[0]
        
        # Get probability if available
        if hasattr(model, 'predict_proba'):
            probability = model.predict_proba([features])[0][1]
        else:
            probability = float(prediction)
        
        return int(prediction), float(probability)
    except Exception as e:
        print(f"Prediction error: {e}")
        return 0, 0.5

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Extract form data
        speed = float(request.form['speed'])
        brake = int(request.form['brake'])
        tilt = float(request.form['tilt'])
        weather = request.form.get('weather', 'Clear')
        road_condition = request.form.get('road_condition', 'Dry')
        time_of_day = request.form.get('time_of_day', 'Day')
        driver_fatigue = int(request.form.get('driver_fatigue', 0))
        location = request.form.get('location', '')
        
        # Encode categorical variables
        weather_encoded = {'Clear': 0, 'Rain': 1, 'Snow': 2, 'Fog': 3}.get(weather, 0)
        road_encoded = {'Dry': 0, 'Wet': 1, 'Icy': 2}.get(road_condition, 0)
        time_encoded = {'Day': 0, 'Night': 1, 'Dawn': 2, 'Dusk': 3}.get(time_of_day, 0)
        
        # Create feature vector
        features = [speed, brake, tilt, weather_encoded, road_encoded, time_encoded, driver_fatigue]
        
        # Make prediction
        prediction, probability = predict_accident_risk(features)
        
        # Determine risk level
        if probability < 0.3:
            risk_level = "Low Risk"
            risk_color = "success"
        elif probability < 0.7:
            risk_level = "Medium Risk"
            risk_color = "warning"
        else:
            risk_level = "High Risk"
            risk_color = "danger"
        
        result = f"{risk_level} (Probability: {probability:.2%})"
        
        # Save to database
        new_prediction = AccidentPrediction(
            speed=speed,
            brake_status=brake,
            vehicle_tilt=tilt,
            weather_condition=weather,
            road_condition=road_condition,
            time_of_day=time_of_day,
            driver_fatigue=driver_fatigue,
            prediction_result=result,
            risk_probability=probability,
            location=location
        )
        
        db.session.add(new_prediction)
        db.session.commit()
        
        return render_template('index.html', 
                             prediction=result, 
                             probability=probability,
                             risk_color=risk_color,
                             risk_level=risk_level,
                             success=True)
    
    except Exception as e:
        flash(f'Error in prediction: {str(e)}', 'error')
        return render_template('index.html', error=True)

@app.route('/dashboard')
def dashboard():
    try:
        # Get recent predictions
        recent_predictions = AccidentPrediction.query.order_by(
            AccidentPrediction.timestamp.desc()
        ).limit(10).all()
        
        # Calculate statistics
        total_predictions = AccidentPrediction.query.count()
        high_risk_count = AccidentPrediction.query.filter(
            AccidentPrediction.risk_probability > 0.7
        ).count()
        
        return render_template('dashboard.html',
                             total_predictions=total_predictions,
                             high_risk_count=high_risk_count,
                             recent_predictions=recent_predictions)
    
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return redirect(url_for('home'))

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """REST API endpoint for predictions"""
    try:
        data = request.get_json()
        features = [
            data['speed'], data['brake'], data['tilt'],
            data.get('weather', 0), data.get('road_condition', 0),
            data.get('time_of_day', 0), data.get('driver_fatigue', 0)
        ]
        
        prediction, probability = predict_accident_risk(features)
        
        return jsonify({
            'prediction': int(prediction),
            'probability': float(probability),
            'risk_level': 'High' if probability > 0.7 else 'Medium' if probability > 0.3 else 'Low',
            'status': 'success'
        })
    
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'}), 400

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics"""
    try:
        total_predictions = AccidentPrediction.query.count()
        high_risk_count = AccidentPrediction.query.filter(
            AccidentPrediction.risk_probability > 0.7
        ).count()
        
        return jsonify({
            'total_predictions': total_predictions,
            'high_risk_detected': high_risk_count,
            'status': 'success'
        })
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'}), 400

@app.route('/export_data')
def export_data():
    """Export prediction data as CSV"""
    try:
        predictions = AccidentPrediction.query.all()
        df = pd.DataFrame([{
            'Speed': p.speed,
            'Brake': p.brake_status,
            'Tilt': p.vehicle_tilt,
            'Weather': p.weather_condition,
            'Road Condition': p.road_condition,
            'Time of Day': p.time_of_day,
            'Driver Fatigue': p.driver_fatigue,
            'Risk Probability': p.risk_probability,
            'Prediction': p.prediction_result,
            'Timestamp': p.timestamp,
            'Location': p.location
        } for p in predictions])
        
        csv_data = df.to_csv(index=False)
        
        from flask import Response
        return Response(
            csv_data,
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=accident_predictions.csv'}
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("Database initialized!")
    app.run(debug=True, host='0.0.0.0', port=5000)