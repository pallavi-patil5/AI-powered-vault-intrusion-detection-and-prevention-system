from flask import Flask, render_template, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)


class Dashboard:
    def __init__(self):
        self.log_file = "data/logs/intrusion_logs.log"

    def get_recent_alerts(self, limit=10):
        """Get recent alerts from log file"""
        alerts = []
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r') as f:
                lines = f.readlines()[-limit:]
                for line in lines:
                    alerts.append(line.strip())
        return alerts[::-1]  # Reverse to show latest first

    def get_system_status(self):
        """Get current system status"""
        return {
            "physical_monitoring": "Active",
            "file_monitoring": "Active",
            "behavioral_analysis": "Active",
            "last_alert": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }


dashboard = Dashboard()


@app.route('/')
def index():
    return render_template('dashboard.html')


@app.route('/api/alerts')
def get_alerts():
    alerts = dashboard.get_recent_alerts(20)
    return jsonify(alerts)


@app.route('/api/status')
def get_status():
    status = dashboard.get_system_status()
    return jsonify(status)


@app.route('/api/stats')
def get_stats():
    stats = {
        "alerts_today": 0,
        "physical_intrusions": 0,
        "file_intrusions": 0,
        "system_anomalies": 0
    }
    return jsonify(stats)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)