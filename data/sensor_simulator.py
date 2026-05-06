"""Industrial sensor data simulator."""

import random
from datetime import datetime
from typing import Dict, List
from utils.config import settings
from utils.logger import logger


class DeviceSimulator:

    def __init__(self):
        self.devices = [
            {"id": "MOTOR-001", "type": "电机", "base_temp": 65, "base_vibration": 2.5, "base_current": 120, "base_pressure": 5.0},
            {"id": "MOTOR-002", "type": "电机", "base_temp": 68, "base_vibration": 2.8, "base_current": 125, "base_pressure": 5.2},
            {"id": "FAN-001", "type": "风机", "base_temp": 55, "base_vibration": 3.0, "base_current": 90, "base_pressure": 4.5},
            {"id": "FAN-002", "type": "风机", "base_temp": 58, "base_vibration": 3.2, "base_current": 95, "base_pressure": 4.8},
            {"id": "PUMP-001", "type": "水泵", "base_temp": 60, "base_vibration": 2.0, "base_current": 110, "base_pressure": 6.0},
            {"id": "PUMP-002", "type": "水泵", "base_temp": 62, "base_vibration": 2.2, "base_current": 115, "base_pressure": 6.2},
        ]
        self.anomaly_states = {}
    
    def _generate_normal_reading(self, device: Dict) -> Dict:
        return {
            "device_id": device["id"],
            "device_type": device["type"],
            "timestamp": datetime.utcnow(),
            "temperature": device["base_temp"] + random.uniform(-5, 5),
            "vibration": device["base_vibration"] + random.uniform(-0.5, 0.5),
            "current": device["base_current"] + random.uniform(-10, 10),
            "pressure": device["base_pressure"] + random.uniform(-0.5, 0.5),
        }
    
    def _generate_anomaly_reading(self, device: Dict, anomaly_type: str) -> Dict:
        base_reading = self._generate_normal_reading(device)
        
        if anomaly_type == "cooling_failure":
            # Temperature continuously increases
            base_reading["temperature"] = device["base_temp"] + random.uniform(20, 40)
            base_reading["current"] = device["base_current"] + random.uniform(10, 30)
        
        elif anomaly_type == "bearing_wear":
            # Vibration suddenly increases
            base_reading["vibration"] = device["base_vibration"] + random.uniform(4, 7)
            base_reading["temperature"] = device["base_temp"] + random.uniform(10, 20)
        
        elif anomaly_type == "overload":
            # Current fluctuates
            base_reading["current"] = device["base_current"] + random.uniform(50, 100)
            base_reading["temperature"] = device["base_temp"] + random.uniform(15, 25)
            base_reading["vibration"] = device["base_vibration"] + random.uniform(2, 4)
        
        elif anomaly_type == "leakage":
            # Pressure drops
            base_reading["pressure"] = device["base_pressure"] - random.uniform(2, 4)
            base_reading["vibration"] = device["base_vibration"] + random.uniform(1, 2)
        
        elif anomaly_type == "multi_fault":
            # Multiple parameters anomalous (high risk)
            base_reading["temperature"] = device["base_temp"] + random.uniform(30, 50)
            base_reading["vibration"] = device["base_vibration"] + random.uniform(5, 8)
            base_reading["current"] = device["base_current"] + random.uniform(60, 120)
            base_reading["pressure"] = device["base_pressure"] - random.uniform(1, 3)
        
        return base_reading
    
    def generate_sensor_data(self) -> List[Dict]:
        sensor_data = []
        
        for device in self.devices:
            device_id = device["id"]

            if random.random() < settings.anomaly_probability:
                anomaly_type = random.choice([
                    "cooling_failure",
                    "bearing_wear",
                    "overload",
                    "leakage",
                    "multi_fault"
                ])
                self.anomaly_states[device_id] = anomaly_type
                reading = self._generate_anomaly_reading(device, anomaly_type)
                logger.info(f"Generated anomaly for {device_id}: {anomaly_type}")
            else:
                if device_id in self.anomaly_states:
                    del self.anomaly_states[device_id]
                reading = self._generate_normal_reading(device)
            
            sensor_data.append(reading)
        
        return sensor_data
    
    def get_device_list(self) -> List[Dict]:
        return [
            {
                "device_id": d["id"],
                "device_type": d["type"],
                "status": "异常" if d["id"] in self.anomaly_states else "正常"
            }
            for d in self.devices
        ]


simulator = DeviceSimulator()
