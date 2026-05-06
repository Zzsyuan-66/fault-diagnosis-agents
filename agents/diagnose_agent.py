"""Fault root cause analysis."""

from typing import Dict, List
from utils.logger import logger
from utils.llm_client import get_llm_client, SYSTEM_PROMPTS
from data.models import FaultType


class DiagnoseAgent:

    def __init__(self):
        self.name = "DiagnoseAgent"
        logger.info(f"{self.name} initialized")

    def diagnose(self, sensor_data: Dict, monitor_result: Dict) -> Dict:
        """Diagnose fault based on sensor data and monitoring results."""
        device_id = sensor_data.get("device_id")
        temperature = sensor_data.get("temperature", 0)
        vibration = sensor_data.get("vibration", 0)
        current = sensor_data.get("current", 0)
        pressure = sensor_data.get("pressure", 0)
        alert_level = monitor_result.get("alert_level")

        fault_probabilities = {
            FaultType.BEARING_WEAR.value: 0.0,
            FaultType.OVERLOAD.value: 0.0,
            FaultType.COOLING_FAILURE.value: 0.0,
            FaultType.LUBRICATION_INSUFFICIENT.value: 0.0,
            FaultType.LEAKAGE.value: 0.0,
        }

        if vibration > 5.0:
            fault_probabilities[FaultType.BEARING_WEAR.value] += 0.4
        if vibration > 8.0:
            fault_probabilities[FaultType.BEARING_WEAR.value] += 0.3
        if temperature > 80 and vibration > 5.0:
            fault_probabilities[FaultType.BEARING_WEAR.value] += 0.2

        if current > 150:
            fault_probabilities[FaultType.OVERLOAD.value] += 0.3
        if current > 200:
            fault_probabilities[FaultType.OVERLOAD.value] += 0.3
        if temperature > 85 and current > 150:
            fault_probabilities[FaultType.OVERLOAD.value] += 0.2
        if vibration > 4.0 and current > 150:
            fault_probabilities[FaultType.OVERLOAD.value] += 0.15

        if temperature > 80:
            fault_probabilities[FaultType.COOLING_FAILURE.value] += 0.3
        if temperature > 100:
            fault_probabilities[FaultType.COOLING_FAILURE.value] += 0.4
        if temperature > 90 and current > 140:
            fault_probabilities[FaultType.COOLING_FAILURE.value] += 0.2

        if vibration > 4.0 and temperature > 75 and current < 150:
            fault_probabilities[FaultType.LUBRICATION_INSUFFICIENT.value] += 0.5
        if vibration > 6.0 and current < 140:
            fault_probabilities[FaultType.LUBRICATION_INSUFFICIENT.value] += 0.3

        if pressure < 3.0:
            fault_probabilities[FaultType.LEAKAGE.value] += 0.4
        if pressure < 2.0:
            fault_probabilities[FaultType.LEAKAGE.value] += 0.4
        if pressure < 3.0 and vibration > 3.0:
            fault_probabilities[FaultType.LEAKAGE.value] += 0.15

        total_prob = sum(fault_probabilities.values())
        if total_prob > 1.0:
            fault_probabilities = {
                k: v / total_prob for k, v in fault_probabilities.items()
            }

        primary_fault = max(fault_probabilities.items(), key=lambda x: x[1])

        diagnosis_detail = self._generate_diagnosis_detail(
            device_id,
            sensor_data,
            fault_probabilities,
            primary_fault
        )
        
        result = {
            "device_id": device_id,
            "alert_level": alert_level,
            "fault_probabilities": fault_probabilities,
            "primary_fault": primary_fault[0],
            "primary_probability": round(primary_fault[1], 3),
            "diagnosis_detail": diagnosis_detail,
        }
        
        logger.info(
            f"{self.name} diagnosed {device_id}: "
            f"Primary fault = {primary_fault[0]} ({primary_fault[1]:.1%})"
        )
        
        return result
    
    def _generate_diagnosis_detail(
        self,
        device_id: str,
        sensor_data: Dict,
        fault_probabilities: Dict,
        primary_fault: tuple
    ) -> str:

        llm = get_llm_client()
        if llm.is_available():
            sorted_faults = sorted(
                fault_probabilities.items(),
                key=lambda x: x[1],
                reverse=True
            )
            faults_str = "\n".join(
                f"  - {f}: {p:.1%}"
                for f, p in sorted_faults if p > 0.05
            )
            user_prompt = (
                f"设备ID: {device_id}\n"
                f"温度: {sensor_data.get('temperature', 0):.1f}°C\n"
                f"振动: {sensor_data.get('vibration', 0):.2f} mm/s\n"
                f"电流: {sensor_data.get('current', 0):.1f} A\n"
                f"压力: {sensor_data.get('pressure', 0):.2f} MPa\n\n"
                f"故障概率:\n{faults_str}\n\n"
                f"主要故障: {primary_fault[0]} ({primary_fault[1]:.1%})\n\n"
                f"请生成专业的故障诊断分析报告。"
            )
            content = llm.invoke(SYSTEM_PROMPTS["diagnose"], user_prompt)
            if content:
                return content

        detail_lines = [
            f"设备ID: {device_id}",
            f"传感器读数:",
            f"  - 温度: {sensor_data.get('temperature', 0):.1f}°C",
            f"  - 振动: {sensor_data.get('vibration', 0):.2f} mm/s",
            f"  - 电流: {sensor_data.get('current', 0):.1f} A",
            f"  - 压力: {sensor_data.get('pressure', 0):.2f} MPa",
            "",
            "故障概率分析:",
        ]

        sorted_faults = sorted(
            fault_probabilities.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        for fault, prob in sorted_faults:
            if prob > 0.05:
                detail_lines.append(f"  - {fault}: {prob:.1%}")
        
        detail_lines.append("")
        detail_lines.append(f"主要故障类型: {primary_fault[0]} (置信度: {primary_fault[1]:.1%})")
        
        return "\n".join(detail_lines)
    
    def batch_diagnose(
        self,
        sensor_data_list: List[Dict],
        monitor_results: List[Dict]
    ) -> List[Dict]:
        results = []
        for sensor_data, monitor_result in zip(sensor_data_list, monitor_results):
            if monitor_result.get("requires_diagnosis"):
                result = self.diagnose(sensor_data, monitor_result)
                results.append(result)
        
        return results
