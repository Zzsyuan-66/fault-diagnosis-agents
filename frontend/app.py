"""
NEXUS PREDIX - Enterprise Industrial Multi-Agent Fault Diagnosis System
Hybrid Frontend: Cyber-Industrial Visual + Real API + Mock Fallback
"""

import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import time
import random
import json
import requests

# ==========================================
# Page Config
# ==========================================
st.set_page_config(
    page_title="NEXUS PREDIX | INDUSTRIAL AGENT AI",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# API Config
# ==========================================
import os
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# ==========================================
# Global CSS: Cyber-Industrial Theme
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;500;600;700&family=Orbitron:wght@400;500;600;700;800;900&display=swap');

    [data-testid="stAppViewContainer"] {
        background: 
            url('https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?w=1920&q=80'),
            linear-gradient(180deg, #0a0e17 0%, #05080f 100%);
        background-size: cover, 100% 100%;
        background-position: center, 0 0;
        background-attachment: fixed, scroll;
        background-repeat: no-repeat, repeat;
        color: #c9d1d9;
        font-family: 'Rajdhani', sans-serif;
    }

    [data-testid="stAppViewContainer"]::before {
        content: "";
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: rgba(5, 8, 15, 0.55);
        background-image: 
            linear-gradient(rgba(0, 242, 255, 0.02) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 242, 255, 0.02) 1px, transparent 1px);
        background-size: 60px 60px;
        pointer-events: none;
        z-index: 0;
    }

    .hud-header {
        position: relative;
        border-bottom: 1px solid rgba(0, 242, 255, 0.2);
        padding: 1.2rem 0;
        margin-bottom: 1.5rem;
        display: flex; 
        justify-content: space-between; 
        align-items: flex-end;
        background: linear-gradient(90deg, rgba(0,242,255,0.03) 0%, transparent 50%, rgba(255,0,128,0.02) 100%);
    }
    .hud-header::after {
        content: "";
        position: absolute;
        bottom: -1px; left: 0;
        width: 30%;
        height: 1px;
        background: linear-gradient(90deg, #00f2ff, transparent);
        animation: scanline 4s ease-in-out infinite;
    }
    @keyframes scanline {
        0%, 100% { left: 0; opacity: 0.3; }
        50% { left: 70%; opacity: 1; }
    }

    .brand-title {
        font-family: 'Orbitron', sans-serif;
        font-size: 2.2rem; 
        font-weight: 800; 
        letter-spacing: 6px;
        background: linear-gradient(135deg, #fff 0%, #00f2ff 50%, #7ee8fa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1;
    }
    .brand-subtitle {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.75rem; 
        color: rgba(0, 242, 255, 0.5); 
        margin-top: 6px; 
        letter-spacing: 4px;
        text-transform: uppercase;
    }

    .industrial-panel {
        background: linear-gradient(145deg, rgba(13, 25, 41, 0.85) 0%, rgba(8, 15, 28, 0.9) 100%);
        border: 1px solid rgba(0, 242, 255, 0.08);
        border-top: 2px solid rgba(0, 242, 255, 0.4);
        border-radius: 4px;
        padding: 20px;
        position: relative;
        box-shadow: 0 8px 32px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.03);
        margin-bottom: 16px;
        overflow: hidden;
    }
    .industrial-panel::before {
        content: "";
        position: absolute;
        top: 0; left: 0;
        width: 40px; height: 40px;
        border-top: 2px solid #00f2ff;
        border-left: 2px solid #00f2ff;
        opacity: 0.6;
    }
    .industrial-panel::after {
        content: "";
        position: absolute;
        bottom: 0; right: 0;
        width: 40px; height: 40px;
        border-bottom: 2px solid rgba(255, 0, 128, 0.4);
        border-right: 2px solid rgba(255, 0, 128, 0.4);
        opacity: 0.6;
    }
    .panel-title {
        font-family: 'Orbitron', sans-serif;
        font-size: 0.85rem;
        font-weight: 600;
        color: #00f2ff;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .panel-title::before {
        content: "▸";
        color: #ff0080;
        font-size: 0.7rem;
    }

    .status-dot {
        display: inline-block;
        width: 8px; height: 8px;
        border-radius: 50%;
        margin-right: 8px;
        box-shadow: 0 0 8px currentColor;
        animation: pulse 2s ease-in-out infinite;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.5; transform: scale(0.8); }
    }
    .status-normal { color: #00ff88; background: #00ff88; }
    .status-warning { color: #ffaa00; background: #ffaa00; }
    .status-critical { color: #ff2244; background: #ff2244; animation: pulse 0.8s ease-in-out infinite; }
    .status-offline { color: #8B949E; background: #8B949E; }

    .agent-card {
        background: rgba(0, 242, 255, 0.03);
        border-left: 3px solid #00f2ff;
        padding: 14px 16px;
        margin-bottom: 12px;
        border-radius: 0 4px 4px 0;
        transition: all 0.3s ease;
    }
    .agent-card:hover {
        background: rgba(0, 242, 255, 0.06);
        border-left-width: 4px;
    }
    .agent-name {
        font-family: 'Orbitron', sans-serif;
        font-size: 0.8rem;
        font-weight: 600;
        color: #00f2ff;
        letter-spacing: 2px;
        text-transform: uppercase;
    }
    .agent-state {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.7rem;
        padding: 2px 8px;
        border-radius: 2px;
        background: rgba(0, 242, 255, 0.1);
        color: #00f2ff;
        border: 1px solid rgba(0, 242, 255, 0.2);
    }
    .agent-state-active {
        background: rgba(0, 255, 136, 0.1);
        color: #00ff88;
        border-color: rgba(0, 255, 136, 0.3);
        animation: pulse 1.5s ease-in-out infinite;
    }
    .agent-state-busy {
        background: rgba(255, 170, 0, 0.1);
        color: #ffaa00;
        border-color: rgba(255, 170, 0, 0.3);
    }

    .metric-value {
        font-family: 'Orbitron', sans-serif;
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00f2ff 0%, #7ee8fa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1;
    }
    .metric-label {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.7rem;
        color: rgba(255,255,255,0.4);
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-top: 4px;
    }
    .metric-delta {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.75rem;
        margin-top: 4px;
    }
    .delta-up { color: #ff2244; }
    .delta-down { color: #00ff88; }

    .stButton>button {
        background: linear-gradient(135deg, rgba(0, 242, 255, 0.08), rgba(0, 242, 255, 0.02)) !important;
        border: 1px solid rgba(0, 242, 255, 0.3) !important;
        color: #00f2ff !important;
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 600 !important;
        letter-spacing: 2px !important;
        text-transform: uppercase !important;
        border-radius: 2px !important;
        transition: all 0.3s ease !important;
        position: relative;
        overflow: hidden;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, rgba(0, 242, 255, 0.2), rgba(0, 242, 255, 0.05)) !important;
        border-color: #00f2ff !important;
        box-shadow: 0 0 30px rgba(0, 242, 255, 0.3), inset 0 0 20px rgba(0, 242, 255, 0.05) !important;
        transform: translateY(-1px);
    }

    .stProgress > div > div {
        background: linear-gradient(90deg, #00f2ff, #7ee8fa, #00f2ff) !important;
        background-size: 200% 100% !important;
        animation: shimmer 2s linear infinite !important;
    }
    @keyframes shimmer {
        0% { background-position: 200% 0; }
        100% { background-position: -200% 0; }
    }

    .stDataFrame {
        font-family: 'Share Tech Mono', monospace !important;
        font-size: 0.8rem !important;
    }
    .stDataFrame th {
        background: rgba(0, 242, 255, 0.08) !important;
        color: #00f2ff !important;
        font-family: 'Orbitron', sans-serif !important;
        font-size: 0.7rem !important;
        letter-spacing: 1px !important;
        text-transform: uppercase !important;
    }
    .stDataFrame td {
        border-bottom: 1px solid rgba(0, 242, 255, 0.05) !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background: rgba(0, 0, 0, 0.2);
        border-radius: 4px 4px 0 0;
        padding: 4px 4px 0 4px;
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Orbitron', sans-serif !important;
        font-size: 0.75rem !important;
        letter-spacing: 2px !important;
        text-transform: uppercase !important;
        color: rgba(255,255,255,0.4) !important;
        border: none !important;
        background: transparent !important;
        padding: 10px 20px !important;
        border-radius: 4px 4px 0 0 !important;
        transition: all 0.3s ease !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #00f2ff !important;
        background: rgba(0, 242, 255, 0.05) !important;
    }
    .stTabs [aria-selected="true"] {
        color: #00f2ff !important;
        background: rgba(0, 242, 255, 0.08) !important;
        border-top: 2px solid #00f2ff !important;
        border-left: 1px solid rgba(0, 242, 255, 0.1) !important;
        border-right: 1px solid rgba(0, 242, 255, 0.1) !important;
    }
    .stTabs [data-baseweb="tab-panel"] {
        background: rgba(13, 25, 41, 0.4);
        border-radius: 0 0 4px 4px;
        border: 1px solid rgba(0, 242, 255, 0.08);
        border-top: none;
        padding: 20px;
    }

    .stTextInput input, .stSelectbox select, .stDateInput input {
        background: rgba(0, 0, 0, 0.3) !important;
        border: 1px solid rgba(0, 242, 255, 0.15) !important;
        color: #c9d1d9 !important;
        font-family: 'Share Tech Mono', monospace !important;
        border-radius: 2px !important;
    }

    ::-webkit-scrollbar { width: 4px; height: 4px; }
    ::-webkit-scrollbar-track { background: rgba(0,0,0,0.2); }
    ::-webkit-scrollbar-thumb { background: rgba(0, 242, 255, 0.3); border-radius: 2px; }

    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(0, 242, 255, 0.2), transparent);
        margin: 20px 0;
    }

    .log-entry {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.75rem;
        padding: 6px 0;
        border-bottom: 1px solid rgba(0, 242, 255, 0.05);
        display: flex;
        gap: 12px;
    }
    .log-time { color: rgba(255,255,255,0.3); min-width: 80px; }
    .log-agent { color: #00f2ff; min-width: 80px; }
    .log-success { color: #00ff88; }
    .log-warn { color: #ffaa00; }
    .log-error { color: #ff2244; }

    .fault-card {
        background: rgba(255, 0, 128, 0.03);
        border: 1px solid rgba(255, 0, 128, 0.1);
        border-left: 3px solid #ff0080;
        padding: 16px;
        border-radius: 0 4px 4px 0;
        margin-bottom: 12px;
    }
    .fault-card-warning {
        background: rgba(255, 170, 0, 0.03);
        border-color: rgba(255, 170, 0, 0.1);
        border-left-color: #ffaa00;
    }
    .fault-card-normal {
        background: rgba(0, 255, 136, 0.03);
        border-color: rgba(0, 255, 136, 0.1);
        border-left-color: #00ff88;
    }

    .work-order-card {
        background: linear-gradient(135deg, rgba(0, 242, 255, 0.03), rgba(255, 0, 128, 0.02));
        border: 1px solid rgba(0, 242, 255, 0.1);
        border-radius: 4px;
        padding: 16px;
        margin-bottom: 12px;
        transition: all 0.3s ease;
    }
    .work-order-card:hover {
        border-color: rgba(0, 242, 255, 0.25);
        box-shadow: 0 4px 20px rgba(0, 242, 255, 0.08);
    }

    .report-content {
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.8rem;
        line-height: 1.8;
        color: rgba(255,255,255,0.8);
        background: rgba(0,0,0,0.2);
        padding: 20px;
        border-radius: 4px;
        border: 1px solid rgba(0, 242, 255, 0.08);
    }

    .device-card-grid {
        background: linear-gradient(145deg, rgba(13,25,41,0.9), rgba(8,15,28,0.95));
        border: 1px solid rgba(0,242,255,0.1);
        border-left: 3px solid #00f2ff;
        border-radius: 4px;
        padding: 16px;
        margin-bottom: 12px;
        box-shadow: 0 4px 16px rgba(0,0,0,0.4);
        transition: all 0.3s ease;
    }
    .device-card-grid:hover {
        border-color: rgba(0,242,255,0.3);
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0,242,255,0.08);
    }

    .api-status-online { color: #00ff88; text-shadow: 0 0 10px rgba(0,255,136,0.3); }
    .api-status-offline { color: #ff2244; text-shadow: 0 0 10px rgba(255,34,68,0.3); }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .block-container {padding-top: 1rem; padding-bottom: 1rem;}
</style>
""", unsafe_allow_html=True)


# ==========================================
# Mock Data Engine (API Fallback)
# ==========================================
class MockDataEngine:
    def __init__(self):
        self.devices = [
            {"id": "MOTOR-001", "name": "主驱动电机 A", "type": "电机", "location": "车间-A区", "status": "normal", "health_score": 98.2, "install_date": "2024-03-15", "last_maintenance": "2026-04-10"},
            {"id": "MOTOR-002", "name": "辅助电机 B", "type": "电机", "location": "车间-A区", "status": "warning", "health_score": 76.5, "install_date": "2024-05-20", "last_maintenance": "2026-03-28"},
            {"id": "PUMP-001", "name": "冷却水泵 1#", "type": "水泵", "location": "机房-B区", "status": "normal", "health_score": 94.1, "install_date": "2024-01-10", "last_maintenance": "2026-04-15"},
            {"id": "PUMP-002", "name": "循环水泵 2#", "type": "水泵", "location": "机房-B区", "status": "critical", "health_score": 42.3, "install_date": "2023-11-05", "last_maintenance": "2026-02-20"},
            {"id": "FAN-001", "name": "排风风机 1#", "type": "风机", "location": "屋顶-C区", "status": "normal", "health_score": 91.7, "install_date": "2024-06-01", "last_maintenance": "2026-04-18"},
            {"id": "FAN-002", "name": "送风风机 2#", "type": "风机", "location": "屋顶-C区", "status": "warning", "health_score": 68.9, "install_date": "2024-02-14", "last_maintenance": "2026-03-15"},
        ]
        self.fault_types = ["正常", "轴承磨损", "过载运行", "散热异常", "润滑不足", "泄漏故障"]
        self.actions = ["继续运行", "降载运行", "24小时内检修", "立即停机", "更换零部件"]
        self.priorities = ["P0-紧急", "P1-高", "P2-常规", "P3-低"]
        self.technicians = ["张工", "李工", "王工", "赵工", "陈工", "刘工"]
        self._init_sensor_history()
        self._init_fault_logs()
        self._init_work_orders()
        self._init_reports()

    def _init_sensor_history(self):
        self.sensor_history = {}
        now = datetime.now().replace(microsecond=0)
        for dev in self.devices:
            hist = []
            base = {"temp": random.uniform(55, 75), "vib": random.uniform(1.5, 3.5), "curr": random.uniform(60, 100), "pres": random.uniform(4.5, 6.5)}
            if dev["status"] == "warning":
                base = {"temp": random.uniform(75, 90), "vib": random.uniform(4.0, 6.0), "curr": random.uniform(110, 145), "pres": random.uniform(3.0, 4.0)}
            elif dev["status"] == "critical":
                base = {"temp": random.uniform(95, 110), "vib": random.uniform(7.0, 10.0), "curr": random.uniform(160, 210), "pres": random.uniform(1.0, 2.5)}
            # 生成过去 6 小时的历史数据，每 2 分钟一个点，共 180 个点
            for i in range(180):
                t = now - timedelta(hours=6, minutes=-i*2)
                wave = np.sin(i / 12) * 3 + np.sin(i / 5) * 1.5
                noise = random.gauss(0, 1.0)
                hist.append({
                    "timestamp": t,
                    "temperature": round(max(20, base["temp"] + wave + noise), 2),
                    "vibration": round(max(0.1, base["vib"] + wave * 0.15 + noise * 0.15), 3),
                    "current": round(max(5, base["curr"] + wave * 1.2 + noise * 2), 2),
                    "pressure": round(max(0.5, base["pres"] + wave * 0.08 + noise * 0.1), 3),
                    "alert_level": dev["status"]
                })
            self.sensor_history[dev["id"]] = hist

    def _init_fault_logs(self):
        self.fault_logs = []
        for i in range(20):
            dev = random.choice(self.devices)
            fault = random.choice(self.fault_types[1:] if dev["status"] != "normal" else self.fault_types)
            severity = "critical" if dev["status"] == "critical" else ("warning" if dev["status"] == "warning" else "normal")
            self.fault_logs.append({"id": i + 1, "device_id": dev["id"], "device_name": dev["name"], "timestamp": (datetime.now() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))).isoformat(), "alert_level": severity, "fault_type": fault, "probability": random.randint(50, 99) if fault != "正常" else 99, "symptoms": random.choice(["温度异常", "振动增大", "电流波动", "压力下降", "异响明显", "参数正常"]), "diagnosis_detail": json.dumps([{"fault_type": fault, "probability": random.randint(50, 99)}])})
        self.fault_logs.sort(key=lambda x: x["timestamp"], reverse=True)

    def _init_work_orders(self):
        self.work_orders = []
        for i in range(12):
            dev = random.choice(self.devices)
            fault = random.choice(self.fault_types[1:])
            action = random.choice(self.actions[1:])
            priority = random.choice(self.priorities[:2]) if dev["status"] != "normal" else random.choice(self.priorities[2:])
            status = random.choice(["pending", "in_progress", "completed", "cancelled"])
            self.work_orders.append({"order_number": f"WO-202604{random.randint(10, 25):02d}-{random.randint(1000, 9999)}", "device_id": dev["id"], "device_name": dev["name"], "timestamp": (datetime.now() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))).isoformat(), "fault_type": fault, "maintenance_action": action, "priority": priority, "status": status, "description": f"设备{dev['name']}出现{fault}，需执行{action}。", "assigned_to": random.choice(self.technicians), "estimated_cost": random.randint(500, 20000), "estimated_hours": random.randint(1, 48)})
        self.work_orders.sort(key=lambda x: x["timestamp"], reverse=True)

    def _init_reports(self):
        self.reports = []
        for i in range(8):
            dev = random.choice(self.devices)
            rtype = random.choice(["diagnosis", "daily", "risk"])
            fault = random.choice(self.fault_types)
            if rtype == "diagnosis":
                title = f"设备 {dev['id']} 故障诊断报告"
                content = self._gen_diagnosis_report(dev, fault)
                summary = f"{fault} - 置信度 {random.randint(60, 99)}%"
            elif rtype == "daily":
                title = f"每日运行日报 {datetime.now().strftime('%Y-%m-%d')}"
                content = self._gen_daily_report()
                summary = f"共监控 {len(self.devices)} 台设备"
            else:
                title = f"风险评估报告 #{random.randint(100, 999)}"
                content = self._gen_risk_report()
                summary = f"整体风险等级: {'高' if sum(1 for d in self.devices if d['status']=='critical')>0 else '中'}"
            self.reports.append({"id": f"REP-2026-{random.randint(100, 999):03d}", "report_type": rtype, "timestamp": (datetime.now() - timedelta(days=random.randint(0, 14))).isoformat(), "title": title, "content": content, "summary": summary, "created_by": "Report Agent", "device_id": dev["id"]})
        self.reports.sort(key=lambda x: x["timestamp"], reverse=True)

    def _gen_diagnosis_report(self, dev, fault):
        return f"""# 设备故障诊断与维修报告

**设备编号**: {dev['id']}  
**设备名称**: {dev['name']}  
**报告时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 诊断结论

- **主要故障类型**: {fault}
- **置信度**: {random.randint(60, 99)}%
- **严重程度**: {'严重' if dev['status']=='critical' else '警告' if dev['status']=='warning' else '正常'}

## 维修策略

- **执行动作**: {random.choice(self.actions)}
- **优先级**: {random.choice(self.priorities)}
- **预估成本**: ¥{random.randint(500, 20000):,}
- **预估工时**: {random.randint(1, 48)} 小时

---
*本报告由 NEXUS PREDIX 多Agent系统自动生成*"""

    def _gen_daily_report(self):
        normal = sum(1 for d in self.devices if d["status"] == "normal")
        warn = sum(1 for d in self.devices if d["status"] == "warning")
        crit = sum(1 for d in self.devices if d["status"] == "critical")
        return f"""# 每日运行日报

**报告日期**: {datetime.now().strftime('%Y-%m-%d')}

## 设备概览

| 状态 | 数量 | 占比 |
|------|------|------|
| 正常 | {normal} | {normal/len(self.devices)*100:.1f}% |
| 警告 | {warn} | {warn/len(self.devices)*100:.1f}% |
| 严重 | {crit} | {crit/len(self.devices)*100:.1f}% |

## 今日告警

- 共产生 {len(self.fault_logs)} 条故障日志
- 生成 {len(self.work_orders)} 张维修工单
- 系统整体健康度: {sum(d['health_score'] for d in self.devices)/len(self.devices):.1f}%

---
*本报告由 NEXUS PREDIX 多Agent系统自动生成*"""

    def _gen_risk_report(self):
        return f"""# 风险评估报告

**报告编号**: RISK-{random.randint(1000, 9999)}

## 风险矩阵

- **设备故障风险**: {'高' if sum(1 for d in self.devices if d['status']=='critical')>0 else '中'}
- **安全风险**: {'高' if sum(1 for d in self.devices if d['status']=='critical')>0 else '中'}

## 关键风险设备

{chr(10).join([f"- **{d['id']}** {d['name']}: 健康度 {d['health_score']}%" for d in self.devices if d['status'] != 'normal'])}

---
*本报告由 NEXUS PREDIX 多Agent系统自动生成*"""

    def get_latest_reading(self, device_id):
        hist = self.sensor_history.get(device_id, [])
        return hist[-1] if hist else {"temperature": 60, "vibration": 2.0, "current": 70, "pressure": 5.0}


# ==========================================
# API Client
# ==========================================
class APIClient:
    def __init__(self, base_url):
        self.base_url = base_url
        self.is_connected = False
        self._check_connection()

    def _check_connection(self):
        try:
            resp = requests.get(f"{self.base_url}/health", timeout=2)
            self.is_connected = resp.status_code == 200
        except:
            self.is_connected = False

    def get(self, endpoint, params=None):
        if not self.is_connected:
            return None
        try:
            resp = requests.get(f"{self.base_url}{endpoint}", params=params, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                return data.get("data") if isinstance(data, dict) and "data" in data else data
            return None
        except:
            self.is_connected = False
            return None

    def post(self, endpoint, json_data=None):
        if not self.is_connected:
            return None
        try:
            resp = requests.post(f"{self.base_url}{endpoint}", json=json_data, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                return data.get("data") if isinstance(data, dict) and "data" in data else data
            return None
        except:
            self.is_connected = False
            return None


# ==========================================
# Global Initialization
# ==========================================
if "api_client" not in st.session_state:
    st.session_state.api_client = APIClient(API_BASE_URL)
if "mock_engine" not in st.session_state:
    st.session_state.mock_engine = MockDataEngine()
if "selected_device" not in st.session_state:
    st.session_state.selected_device = "MOTOR-01"
if "agent_logs" not in st.session_state:
    st.session_state.agent_logs = []
if "diagnosis_result" not in st.session_state:
    st.session_state.diagnosis_result = None

api = st.session_state.api_client
mock = st.session_state.mock_engine


# ==========================================
# Helper Functions
# ==========================================
def status_color(status):
    return {"normal": "#00ff88", "warning": "#ffaa00", "critical": "#ff2244", "pending": "#ffaa00", "in_progress": "#00f2ff", "completed": "#00ff88", "cancelled": "#8B949E"}.get(status, "#888")

def status_label(status):
    return {"normal": "正常", "warning": "警告", "critical": "严重", "pending": "待处理", "in_progress": "进行中", "completed": "已完成", "cancelled": "已取消"}.get(status, status)

def add_agent_log(agent, action, status, detail):
    st.session_state.agent_logs.insert(0, {"agent": agent, "action": action, "status": status, "detail": detail, "timestamp": datetime.now()})

def render_metric_card(label, value, delta=None, delta_color="down"):
    delta_html = f'<div class="metric-delta delta-{delta_color}">{delta}</div>' if delta else ''
    st.markdown(f'<div style="text-align: center; padding: 16px 8px;"><div class="metric-value">{value}</div><div class="metric-label">{label}</div>{delta_html}</div>', unsafe_allow_html=True)

def get_devices():
    data = api.get("/devices")
    return data if data else mock.devices

def get_status():
    data = api.get("/status")
    if data:
        return data
    return {"total_devices": len(mock.devices), "critical_alerts": sum(1 for d in mock.devices if d["status"] == "critical"), "warning_alerts": sum(1 for d in mock.devices if d["status"] == "warning"), "normal_devices": sum(1 for d in mock.devices if d["status"] == "normal")}

def get_sensor_logs(hours=1, limit=100):
    data = api.get("/sensor_logs", params={"hours": hours, "limit": limit})
    if data:
        return data
    # 从模拟数据获取
    all_logs = []
    cutoff = datetime.now() - timedelta(hours=hours)
    for dev_id, logs in mock.sensor_history.items():
        for log in logs:
            if log["timestamp"] > cutoff:
                log_copy = dict(log)
                log_copy["device_id"] = dev_id
                all_logs.append(log_copy)
    all_logs.sort(key=lambda x: x["timestamp"], reverse=True)
    return all_logs[:limit]

def get_fault_logs(limit=50):
    data = api.get("/fault_logs", params={"limit": limit})
    return data if data else mock.fault_logs[:limit]

def get_work_orders(limit=50):
    data = api.get("/work_orders", params={"limit": limit})
    return data if data else mock.work_orders[:limit]

def get_reports(limit=20):
    data = api.get("/reports", params={"limit": limit})
    return data if data else mock.reports[:limit]

def run_diagnosis_api():
    return api.post("/run_diagnosis")


# ==========================================
# 3D Digital Twin Renderer
# ==========================================
def render_digital_twin(device_id, status):
    color = "#00f2ff" if status == "normal" else ("#ffaa00" if status == "warning" else "#ff2244")

    three_js_code = f"""
    <div id="twin-view-{device_id}" style="width: 100%; height: 520px; border-radius: 4px; overflow: hidden; position: relative;">
        <div style="position: absolute; top: 12px; left: 12px; z-index: 10; font-family: 'Orbitron', monospace; font-size: 0.7rem; color: {color}; letter-spacing: 2px; background: rgba(0,0,0,0.7); padding: 6px 14px; border: 1px solid {color}44; border-radius: 2px;">
            ◉ LIVE // {device_id}
        </div>
        <div style="position: absolute; bottom: 12px; right: 12px; z-index: 10; font-family: 'Share Tech Mono', monospace; font-size: 0.65rem; color: rgba(255,255,255,0.5); letter-spacing: 1px; background: rgba(0,0,0,0.5); padding: 4px 10px; border-radius: 2px;">
            CORE: <span style="color: {color};">STABLE</span> | FLUX: <span id="flux-val" style="color: {color};">98.7</span>% | TEMP: <span style="color: {color};">842</span>K
        </div>
    </div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script>
        const container = document.getElementById('twin-view-{device_id}');
        const scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(0x05080f, 0.018);

        const camera = new THREE.PerspectiveCamera(42, container.clientWidth / 520, 0.1, 2000);
        const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
        renderer.setSize(container.clientWidth, 520);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.6;
        container.appendChild(renderer.domElement);

        const coreGroup = new THREE.Group();

        // === 材质库 ===
        const chromeMat = new THREE.MeshStandardMaterial({{ 
            color: 0x888899, metalness: 1.0, roughness: 0.15, envMapIntensity: 2.0
        }});
        const darkChromeMat = new THREE.MeshStandardMaterial({{ 
            color: 0x2a2a3a, metalness: 0.95, roughness: 0.45
        }});
        const coreGlowMat = new THREE.MeshStandardMaterial({{ 
            color: parseInt('{color}'.replace('#', '0x')), 
            emissive: parseInt('{color}'.replace('#', '0x')), 
            emissiveIntensity: 1.2,
            transparent: true, opacity: 0.9,
            metalness: 0.3, roughness: 0.05
        }});
        const wireGlowMat = new THREE.MeshStandardMaterial({{ 
            color: parseInt('{color}'.replace('#', '0x')), 
            emissive: parseInt('{color}'.replace('#', '0x')), 
            emissiveIntensity: 0.6,
            wireframe: true, transparent: true, opacity: 0.25
        }});
        const glassMat = new THREE.MeshPhysicalMaterial({{
            color: 0x88ccff, metalness: 0.1, roughness: 0.05,
            transmission: 0.9, transparent: true, opacity: 0.3,
            thickness: 1.0
        }});

        // === 1. 中心核心 (发光球体) ===
        const coreSphere = new THREE.Mesh(new THREE.IcosahedronGeometry(2.5, 2), coreGlowMat);
        coreGroup.add(coreSphere);

        // 核心内层
        const innerCore = new THREE.Mesh(new THREE.IcosahedronGeometry(1.8, 1), new THREE.MeshStandardMaterial({{
            color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 2.0,
            transparent: true, opacity: 0.8
        }}));
        coreGroup.add(innerCore);

        // === 2. 多层旋转环 ===
        const rings = [];
        const ringConfigs = [
            {{ r: 4.5, tube: 0.08, speed: 0.015, axis: 'x' }},
            {{ r: 5.5, tube: 0.06, speed: -0.012, axis: 'y' }},
            {{ r: 6.5, tube: 0.1, speed: 0.008, axis: 'z' }},
            {{ r: 7.5, tube: 0.05, speed: -0.01, axis: 'x' }},
            {{ r: 8.5, tube: 0.07, speed: 0.006, axis: 'y' }},
        ];

        ringConfigs.forEach((cfg, i) => {{
            const ring = new THREE.Mesh(
                new THREE.TorusGeometry(cfg.r, cfg.tube, 12, 80),
                i % 2 === 0 ? wireGlowMat : new THREE.MeshStandardMaterial({{
                    color: parseInt('{color}'.replace('#', '0x')),
                    emissive: parseInt('{color}'.replace('#', '0x')),
                    emissiveIntensity: 0.4,
                    transparent: true, opacity: 0.5
                }})
            );
            ring.userData = {{ speed: cfg.speed, axis: cfg.axis }};
            rings.push(ring);
            coreGroup.add(ring);
        }});

        // === 3. 支撑结构 (6根支柱) ===
        for(let i=0; i<6; i++) {{
            const angle = (i / 6) * Math.PI * 2;
            const pillar = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.25, 10, 8), darkChromeMat);
            pillar.position.y = Math.cos(angle) * 7;
            pillar.position.z = Math.sin(angle) * 7;
            pillar.rotation.x = angle;
            pillar.rotation.z = Math.PI / 2;
            coreGroup.add(pillar);

            // 支柱上的发光节点
            const node = new THREE.Mesh(new THREE.SphereGeometry(0.3, 8, 8), coreGlowMat);
            node.position.y = Math.cos(angle) * 7;
            node.position.z = Math.sin(angle) * 7;
            coreGroup.add(node);
        }}

        // === 4. 外部装甲壳 (切掉1/3展示内部) ===
        const shellGeo = new THREE.SphereGeometry(9, 48, 48, 0, Math.PI * 2, 0, Math.PI * 0.65);
        const shell = new THREE.Mesh(shellGeo, new THREE.MeshStandardMaterial({{
            color: 0x333344, metalness: 0.9, roughness: 0.4,
            side: THREE.DoubleSide, transparent: true, opacity: 0.6
        }}));
        shell.rotation.x = Math.PI;
        shell.rotation.z = Math.PI / 6;
        coreGroup.add(shell);

        // 外壳网格线
        const shellWire = new THREE.Mesh(
            new THREE.SphereGeometry(9.1, 24, 24, 0, Math.PI * 2, 0, Math.PI * 0.65),
            wireGlowMat
        );
        shellWire.rotation.x = Math.PI;
        shellWire.rotation.z = Math.PI / 6;
        coreGroup.add(shellWire);

        // === 5. 悬浮六边形面板 ===
        for(let i=0; i<12; i++) {{
            const angle = (i / 12) * Math.PI * 2;
            const dist = 11 + Math.sin(i * 1.5) * 2;
            const hex = new THREE.Mesh(
                new THREE.CylinderGeometry(0.8, 0.8, 0.15, 6),
                new THREE.MeshStandardMaterial({{
                    color: 0x444455, metalness: 0.8, roughness: 0.3,
                    emissive: parseInt('{color}'.replace('#', '0x')),
                    emissiveIntensity: 0.15
                }})
            );
            hex.position.y = Math.cos(angle) * dist;
            hex.position.z = Math.sin(angle) * dist;
            hex.rotation.x = angle;
            hex.userData = {{ baseAngle: angle, dist: dist, speed: 0.002 + Math.random() * 0.003 }};
            coreGroup.add(hex);
        }}

        // === 6. 粒子系统 (能量粒子) ===
        const particleCount = 200;
        const particles = new THREE.BufferGeometry();
        const positions = new Float32Array(particleCount * 3);
        const velocities = [];

        for(let i=0; i<particleCount; i++) {{
            const theta = Math.random() * Math.PI * 2;
            const phi = Math.random() * Math.PI;
            const r = 3 + Math.random() * 6;
            positions[i*3] = r * Math.sin(phi) * Math.cos(theta);
            positions[i*3+1] = r * Math.sin(phi) * Math.sin(theta);
            positions[i*3+2] = r * Math.cos(phi);
            velocities.push({{
                x: (Math.random() - 0.5) * 0.02,
                y: (Math.random() - 0.5) * 0.02,
                z: (Math.random() - 0.5) * 0.02
            }});
        }}
        particles.setAttribute('position', new THREE.BufferAttribute(positions, 3));

        const particleMat = new THREE.PointsMaterial({{
            color: parseInt('{color}'.replace('#', '0x')),
            size: 0.12,
            transparent: true,
            opacity: 0.8,
            blending: THREE.AdditiveBlending
        }});
        const particleSystem = new THREE.Points(particles, particleMat);
        coreGroup.add(particleSystem);

        // === 7. 底部基座 ===
        const base = new THREE.Mesh(new THREE.CylinderGeometry(6, 8, 2, 32), darkChromeMat);
        base.position.y = -10;
        coreGroup.add(base);

        // 基座发光环
        const baseRing = new THREE.Mesh(new THREE.TorusGeometry(7, 0.15, 8, 64), coreGlowMat);
        baseRing.position.y = -9;
        baseRing.rotation.x = Math.PI / 2;
        coreGroup.add(baseRing);

        // 基座支撑腿
        for(let i=0; i<4; i++) {{
            const angle = (i / 4) * Math.PI * 2 + Math.PI / 4;
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.4, 4, 0.4), darkChromeMat);
            leg.position.y = -12;
            leg.position.x = Math.cos(angle) * 5;
            leg.position.z = Math.sin(angle) * 5;
            leg.rotation.z = Math.cos(angle) * 0.3;
            leg.rotation.x = -Math.sin(angle) * 0.3;
            coreGroup.add(leg);
        }}

        scene.add(coreGroup);

        // === 灯光系统 ===
        const ambient = new THREE.AmbientLight(0x0a0e17, 0.5); scene.add(ambient);

        const mainLight = new THREE.DirectionalLight(0xffffff, 1.5);
        mainLight.position.set(15, 20, 15); scene.add(mainLight);

        const coreLight = new THREE.PointLight(parseInt('{color}'.replace('#', '0x')), 3, 50);
        coreLight.position.set(0, 0, 0); scene.add(coreLight);

        const rimLight = new THREE.PointLight(0x4444ff, 1, 80);
        rimLight.position.set(-20, 10, 20); scene.add(rimLight);

        const underLight = new THREE.PointLight(0xff0080, 0.8, 60);
        underLight.position.set(0, -15, 0); scene.add(underLight);

        const backLight = new THREE.PointLight(0x00f2ff, 0.6, 70);
        backLight.position.set(20, -10, -20); scene.add(backLight);

        camera.position.set(22, 16, 28); camera.lookAt(0, 0, 0);

        let mouseX = 0, mouseY = 0;
        container.addEventListener('mousemove', (e) => {{
            const rect = container.getBoundingClientRect();
            mouseX = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
            mouseY = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
        }});

        let time = 0;
        function animate() {{
            requestAnimationFrame(animate);
            time += 0.016;

            // 核心脉动
            const pulse = 1 + Math.sin(time * 3) * 0.15;
            coreSphere.scale.setScalar(pulse);
            innerCore.scale.setScalar(pulse * 0.7);
            coreLight.intensity = 2.5 + Math.sin(time * 4) * 1.5;
            coreGlowMat.emissiveIntensity = 1.0 + Math.sin(time * 5) * 0.5;

            // 旋转环
            rings.forEach(ring => {{
                if(ring.userData.axis === 'x') ring.rotation.x += ring.userData.speed;
                else if(ring.userData.axis === 'y') ring.rotation.y += ring.userData.speed;
                else ring.rotation.z += ring.userData.speed;
            }});

            // 整体缓慢旋转 + 鼠标交互
            coreGroup.rotation.y += 0.003;
            coreGroup.rotation.x += 0.002;
            coreGroup.rotation.y += mouseX * 0.004;
            coreGroup.rotation.x += mouseY * 0.004;

            // 六边形面板浮动
            coreGroup.children.forEach(child => {{
                if(child.userData && child.userData.baseAngle) {{
                    child.userData.baseAngle += child.userData.speed;
                    child.position.y = Math.cos(child.userData.baseAngle) * child.userData.dist;
                    child.position.z = Math.sin(child.userData.baseAngle) * child.userData.dist;
                    child.rotation.x = child.userData.baseAngle;
                }}
            }});

            // 粒子动画
            const positions = particleSystem.geometry.attributes.position.array;
            for(let i=0; i<particleCount; i++) {{
                positions[i*3] += velocities[i].x;
                positions[i*3+1] += velocities[i].y;
                positions[i*3+2] += velocities[i].z;

                const dist = Math.sqrt(positions[i*3]**2 + positions[i*3+1]**2 + positions[i*3+2]**2);
                if(dist > 10 || dist < 2) {{
                    velocities[i].x *= -1;
                    velocities[i].y *= -1;
                    velocities[i].z *= -1;
                }}
            }}
            particleSystem.geometry.attributes.position.needsUpdate = true;
            particleSystem.rotation.y += 0.005;

            // 基座环旋转
            baseRing.rotation.z += 0.02;

            // 更新通量显示
            const flux = (98.0 + Math.sin(time * 2) * 2).toFixed(1);
            const fluxEl = document.getElementById('flux-val');
            if(fluxEl) fluxEl.textContent = flux;

            renderer.render(scene, camera);
        }}
        animate();

        window.addEventListener('resize', () => {{
            const w = container.clientWidth;
            camera.aspect = w / 520; camera.updateProjectionMatrix(); renderer.setSize(w, 520);
        }});
    </script>
    """
    components.html(three_js_code, height=540)


# ==========================================
# Main Application
# ==========================================
def main():
    # HUD Header
    col_brand, col_btn, col_status = st.columns([50, 15, 35])
    with col_brand:
        st.markdown(f"""
        <div class="hud-header">
            <div>
                <div class="brand-title">NEXUS PREDIX</div>
                <div class="brand-subtitle">MULTI-AGENT FAULT DIAGNOSIS SYSTEM // ALPHA-01</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col_btn:
        run_clicked = st.button("▶ 全流程诊断", type="primary", use_container_width=True)
        if run_clicked:
            with st.spinner(""):
                add_agent_log("Monitor", "数据采集", "running", "正在获取传感器快照...")
                time.sleep(0.4)
                add_agent_log("Monitor", "数据采集", "complete", "数据快照已获取")
                add_agent_log("Diagnose", "故障分析", "running", "正在对比故障特征库...")
                time.sleep(0.6)
                add_agent_log("Planner", "维修规划", "running", "正在计算最优维修排期...")
                time.sleep(0.4)
                add_agent_log("Report", "报告生成", "running", "正在生成诊断报告...")
                time.sleep(0.3)

                api_result = run_diagnosis_api()
                if api_result:
                    add_agent_log("Report", "报告生成", "complete", "API诊断完成")
                    st.toast("✅ API 诊断完成", icon="📄")
                else:
                    add_agent_log("Report", "报告生成", "complete", "模拟诊断完成 (API离线)")
                    st.toast("⚠️ 模拟诊断完成 (API离线)", icon="📄")
                st.rerun()
    with col_status:
        st.markdown(f"""
        <div style="text-align: right; font-family: 'Share Tech Mono', monospace;">
            <div style="color: #00f2ff; font-size: 0.85rem; letter-spacing: 2px;">
                <span class="status-dot status-normal"></span>[ SYSTEM OPERATIONAL ]
            </div>
            <div style="font-size: 0.7rem; color: rgba(255,255,255,0.3); margin-top: 4px;">
                SYNC: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | LATENCY: 12ms
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 24px;">
            <div style="font-family: 'Orbitron', sans-serif; font-size: 1.1rem; color: #00f2ff; letter-spacing: 3px;">CONTROL NODE</div>
            <div style="font-family: 'Share Tech Mono', monospace; font-size: 0.65rem; color: rgba(255,255,255,0.3); margin-top: 4px;">v3.0.1-stable</div>
        </div>
        """, unsafe_allow_html=True)

        # API Status Indicator
        api_status_class = "api-status-online" if api.is_connected else "api-status-offline"
        api_status_text = "ONLINE" if api.is_connected else "OFFLINE (MOCK MODE)"
        api_status_dot = "status-normal" if api.is_connected else "status-offline"
        st.markdown(f"""
        <div style="margin-bottom: 20px; padding: 12px; background: rgba(0,0,0,0.2); border-radius: 4px; border: 1px solid rgba(0,242,255,0.1);">
            <div style="font-family: 'Orbitron'; font-size: 0.7rem; color: #00f2ff; letter-spacing: 2px; margin-bottom: 8px;">API STATUS</div>
            <div style="display: flex; align-items: center; gap: 8px;">
                <span class="status-dot {api_status_dot}"></span>
                <span class="{api_status_class}" style="font-family: 'Share Tech Mono'; font-size: 0.8rem; font-weight: 600;">{api_status_text}</span>
            </div>
            <div style="font-size: 0.65rem; color: rgba(255,255,255,0.3); margin-top: 4px;">{API_BASE_URL}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='font-family: Orbitron; font-size: 0.7rem; color: #00f2ff; letter-spacing: 2px; margin-bottom: 8px;'>DEVICE SELECTOR</div>", unsafe_allow_html=True)
        devices = get_devices()
        # 健壮处理：API 可能返回不同字段名
        device_options = {}
        for d in devices:
            dev_id = d.get("id") or d.get("device_id") or "UNKNOWN"
            dev_name = d.get("name") or d.get("device_name") or dev_id
            device_options[dev_id] = f"{dev_id} | {dev_name}"

        device_ids = list(device_options.keys())
        current_idx = device_ids.index(st.session_state.selected_device) if st.session_state.selected_device in device_ids else 0
        selected = st.selectbox("", device_ids, format_func=lambda x: device_options[x], index=min(current_idx, len(device_ids)-1), label_visibility="collapsed")
        if selected != st.session_state.selected_device:
            st.session_state.selected_device = selected
            st.session_state.diagnosis_result = None
            st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)

        st.markdown("<div style='font-family: Orbitron; font-size: 0.7rem; color: #00f2ff; letter-spacing: 2px; margin-bottom: 8px;'>QUICK ACTIONS</div>", unsafe_allow_html=True)

        if st.button("📊 刷新实时数据", use_container_width=True):
            api._check_connection()
            st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)

        st.markdown("<div style='font-family: Orbitron; font-size: 0.7rem; color: #00f2ff; letter-spacing: 2px; margin-bottom: 12px;'>SYSTEM STATUS</div>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("<div style='font-size: 0.65rem; color: rgba(255,255,255,0.4);'>GPU LOAD</div>", unsafe_allow_html=True)
            st.progress(0.35, text="")
            st.markdown("<div style='font-size: 0.7rem; color: #00f2ff; text-align: right;'>35%</div>", unsafe_allow_html=True)
        with col2:
            st.markdown("<div style='font-size: 0.65rem; color: rgba(255,255,255,0.4);'>MEM USAGE</div>", unsafe_allow_html=True)
            st.progress(0.62, text="")
            st.markdown("<div style='font-size: 0.7rem; color: #00f2ff; text-align: right;'>62%</div>", unsafe_allow_html=True)

        st.markdown("<hr>", unsafe_allow_html=True)

        st.markdown("<div style='font-family: Orbitron; font-size: 0.7rem; color: #00f2ff; letter-spacing: 2px; margin-bottom: 12px;'>AGENT LOG STREAM</div>", unsafe_allow_html=True)

        log_container = st.container()
        with log_container:
            for log in st.session_state.agent_logs[:20]:
                status_class = "log-success" if log["status"] == "complete" else ("log-warn" if log["status"] == "running" else "log-error")
                st.markdown(f"""
                <div class="log-entry">
                    <span class="log-time">{log['timestamp'].strftime('%H:%M:%S')}</span>
                    <span class="log-agent">{log['agent']}</span>
                    <span class="{status_class}">{log['detail']}</span>
                </div>
                """, unsafe_allow_html=True)
            if not st.session_state.agent_logs:
                st.markdown("<div style='color: rgba(255,255,255,0.2); font-size: 0.7rem; text-align: center; padding: 20px;'>等待Agent活动...</div>", unsafe_allow_html=True)

    # Main Content - 7 Tabs
    tab_twin, tab_agent, tab_monitor, tab_diagnosis, tab_orders, tab_reports, tab_analytics = st.tabs([
        "🛰️ 数字孪生", "🤖 Agent工作流", "📊 实时监控", "🧬 故障诊断", "📋 工单中心", "📂 报告中心", "📈 数据分析"
    ])

    # ========== TAB 1: 数字孪生 ==========
    with tab_twin:
        devices = get_devices()
        dev = next((d for d in devices if (d.get("id") or d.get("device_id")) == st.session_state.selected_device), devices[0] if devices else {"id": "MOTOR-01", "name": "默认设备", "status": "normal", "health_score": 95})
        reading = mock.get_latest_reading(dev.get("id") or dev.get("device_id", "MOTOR-01"))

        k1, k2, k3, k4, k5 = st.columns(5)
        with k1: render_metric_card("健康指数", f"{dev.get('health_score', 95):.1f}%")
        with k2: render_metric_card("振动 RMS", f"{reading.get('vibration', 2.5):.2f}")
        with k3: render_metric_card("温度", f"{reading.get('temperature', 65):.1f}°C")
        with k4: render_metric_card("电流", f"{reading.get('current', 80):.1f}A")
        with k5: render_metric_card("AI 置信度", "99.1%")

        col_viz, col_info = st.columns([65, 35])
        with col_viz:
            st.markdown(f'<div class="industrial-panel"><div class="panel-title">DYNAMIC ASSET TWIN // {dev.get("id") or dev.get("device_id", "MOTOR-01")}</div>', unsafe_allow_html=True)
            render_digital_twin(dev.get("id") or dev.get("device_id", "MOTOR-01"), dev.get("status", "normal"))
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown(f'<div class="industrial-panel"><div class="panel-title">TELEMETRY STREAM // {dev.get("id") or dev.get("device_id", "MOTOR-01")}</div>', unsafe_allow_html=True)
            logs = get_sensor_logs(hours=6, limit=200)
            if logs:
                df = pd.DataFrame(logs)
                if "timestamp" in df.columns:
                    df["timestamp"] = pd.to_datetime(df["timestamp"])
                    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08, subplot_titles=("CH1: 温度 / 振动", "CH2: 电流 / 压力"))
                    fig.add_trace(go.Scatter(x=df["timestamp"], y=df["temperature"], mode='lines', name='温度 °C', line=dict(color='#ff6b6b', width=1.5)), row=1, col=1)
                    fig.add_trace(go.Scatter(x=df["timestamp"], y=df.get("vibration", pd.Series([0]*len(df)))*10, mode='lines', name='振动 x10', line=dict(color='#00f2ff', width=1.5)), row=1, col=1)
                    fig.add_trace(go.Scatter(x=df["timestamp"], y=df["current"], mode='lines', name='电流 A', line=dict(color='#ffd93d', width=1.5)), row=2, col=1)
                    fig.add_trace(go.Scatter(x=df["timestamp"], y=df.get("pressure", pd.Series([0]*len(df)))*20, mode='lines', name='压力 x20', line=dict(color='#ff0080', width=1.5)), row=2, col=1)
                    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.2)', height=320, margin=dict(l=40, r=20, t=40, b=20), legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(size=10, color='rgba(255,255,255,0.5)')), font=dict(family='Share Tech Mono', size=10, color='rgba(255,255,255,0.6)'))
                    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,242,255,0.05)')
                    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,242,255,0.05)')
                    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
            st.markdown("</div>", unsafe_allow_html=True)

        with col_info:
            st.markdown('<div class="industrial-panel" style="height: 100%;"><div class="panel-title">DEVICE INFO</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <div style="font-family: 'Share Tech Mono'; font-size: 0.85rem; color: rgba(255,255,255,0.8); line-height: 2;">
            <div><span style="color: rgba(255,255,255,0.4)">设备ID:</span> <span style="color: #00f2ff;">{dev.get("id") or dev.get("device_id", "MOTOR-01")}</span></div>
            <div><span style="color: rgba(255,255,255,0.4)">名称:</span> {dev.get('name', 'N/A')}</div>
            <div><span style="color: rgba(255,255,255,0.4)">类型:</span> {dev.get('type', 'N/A')}</div>
            <div><span style="color: rgba(255,255,255,0.4)">位置:</span> {dev.get('location', 'N/A')}</div>
            <div><span style="color: rgba(255,255,255,0.4)">状态:</span> <span style="color: {status_color(dev.get('status', 'normal'))};">{status_label(dev.get('status', 'normal'))}</span></div>
            <div><span style="color: rgba(255,255,255,0.4)">健康度:</span> <span style="color: #00f2ff;">{dev.get('health_score', 0):.1f}%</span></div>
            <div><span style="color: rgba(255,255,255,0.4)">安装日期:</span> {dev.get('install_date', 'N/A')}</div>
            <div><span style="color: rgba(255,255,255,0.4)">上次维护:</span> {dev.get('last_maintenance', 'N/A')}</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ========== TAB 2: Agent 工作流 ==========
    with tab_agent:
        st.markdown('<div class="industrial-panel"><div class="panel-title">MULTI-AGENT ORCHESTRATION</div>', unsafe_allow_html=True)

        col_flow, col_detail = st.columns([40, 60])
        with col_flow:
            st.markdown("""
            <div style="text-align: center; padding: 40px 20px;">
                <div style="font-family: 'Orbitron'; font-size: 1.2rem; color: #00f2ff; margin-bottom: 30px;">LANGGRAPH WORKFLOW</div>
                <div style="display: flex; flex-direction: column; gap: 16px; align-items: center;">
                    <div style="background: linear-gradient(135deg, rgba(0,242,255,0.1), rgba(0,242,255,0.02)); border: 1px solid #00f2ff; border-radius: 8px; padding: 16px 32px; width: 200px;">
                        <div style="font-family: 'Orbitron'; color: #00f2ff; font-size: 0.9rem;">MONITOR AGENT</div>
                        <div style="font-size: 0.7rem; color: rgba(255,255,255,0.5); margin-top: 4px;">数据采集 & 异常检测</div>
                    </div>
                    <div style="color: #00f2ff; font-size: 1.5rem;">↓</div>
                    <div style="background: linear-gradient(135deg, rgba(255,170,0,0.1), rgba(255,170,0,0.02)); border: 1px solid #ffaa00; border-radius: 8px; padding: 16px 32px; width: 200px;">
                        <div style="font-family: 'Orbitron'; color: #ffaa00; font-size: 0.9rem;">DIAGNOSE AGENT</div>
                        <div style="font-size: 0.7rem; color: rgba(255,255,255,0.5); margin-top: 4px;">故障诊断 & 概率分析</div>
                    </div>
                    <div style="color: #ffaa00; font-size: 1.5rem;">↓</div>
                    <div style="background: linear-gradient(135deg, rgba(255,0,128,0.1), rgba(255,0,128,0.02)); border: 1px solid #ff0080; border-radius: 8px; padding: 16px 32px; width: 200px;">
                        <div style="font-family: 'Orbitron'; color: #ff0080; font-size: 0.9rem;">PLANNER AGENT</div>
                        <div style="font-size: 0.7rem; color: rgba(255,255,255,0.5); margin-top: 4px;">维修策略 & 资源调度</div>
                    </div>
                    <div style="color: #ff0080; font-size: 1.5rem;">↓</div>
                    <div style="background: linear-gradient(135deg, rgba(0,255,136,0.1), rgba(0,255,136,0.02)); border: 1px solid #00ff88; border-radius: 8px; padding: 16px 32px; width: 200px;">
                        <div style="font-family: 'Orbitron'; color: #00ff88; font-size: 0.9rem;">REPORT AGENT</div>
                        <div style="font-size: 0.7rem; color: rgba(255,255,255,0.5); margin-top: 4px;">工单生成 & 报告归档</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_detail:
            agents = [
                ("Monitor", "ACTIVE", "正在监听高频采样数据...", "#00f2ff", "实时采集温度、振动、电流、压力传感器数据，进行异常阈值检测"),
                ("Diagnose", "IDLE", "等待异常信号触发...", "#8B949E", "基于规则引擎和特征库进行故障模式匹配，输出诊断概率"),
                ("Planner", "IDLE", "等待诊断结论...", "#8B949E", "根据故障严重程度计算最优维修策略，分配技术人员和备件"),
                ("Report", "IDLE", "等待工单指令...", "#8B949E", "自动生成维修工单、风险评估报告和每日运行日报"),
            ]

            for name, state, task, color, desc in agents:
                state_class = "agent-state-active" if state == "ACTIVE" else "agent-state-busy" if state == "BUSY" else "agent-state"
                st.markdown(f"""
                <div class="agent-card">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span class="agent-name">{name} AGENT</span>
                        <span class="{state_class}">{state}</span>
                    </div>
                    <div style="font-size: 0.8rem; color: rgba(255,255,255,0.5); margin-bottom: 4px;">{task}</div>
                    <div style="font-size: 0.75rem; color: rgba(255,255,255,0.3);">{desc}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("<div style='font-family: Orbitron; font-size: 0.7rem; color: #00f2ff; letter-spacing: 2px; margin-bottom: 12px;'>SYSTEM METRICS</div>", unsafe_allow_html=True)

            m1, m2, m3 = st.columns(3)
            with m1:
                st.markdown('<div style="text-align: center; padding: 12px; background: rgba(0,0,0,0.2); border-radius: 4px;"><div style="font-family: Orbitron; font-size: 1.2rem; color: #00f2ff;">4</div><div style="font-size: 0.65rem; color: rgba(255,255,255,0.4);">活跃 Agent</div></div>', unsafe_allow_html=True)
            with m2:
                st.markdown('<div style="text-align: center; padding: 12px; background: rgba(0,0,0,0.2); border-radius: 4px;"><div style="font-family: Orbitron; font-size: 1.2rem; color: #00ff88;">98.5%</div><div style="font-size: 0.65rem; color: rgba(255,255,255,0.4);">系统可用性</div></div>', unsafe_allow_html=True)
            with m3:
                st.markdown('<div style="text-align: center; padding: 12px; background: rgba(0,0,0,0.2); border-radius: 4px;"><div style="font-family: Orbitron; font-size: 1.2rem; color: #ffaa00;">12ms</div><div style="font-size: 0.65rem; color: rgba(255,255,255,0.4);">平均响应</div></div>', unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # ========== TAB 3: 实时监控 ==========
    with tab_monitor:
        status = get_status()

        st.markdown('<div class="industrial-panel"><div class="panel-title">SYSTEM OVERVIEW</div>', unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f'<div style="text-align: center; padding: 20px;"><div class="metric-value">{status.get("total_devices", 0)}</div><div class="metric-label">设备总数</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div style="text-align: center; padding: 20px;"><div class="metric-value" style="background: linear-gradient(135deg, #ff2244, #ff6b6b); -webkit-background-clip: text;">{status.get("critical_alerts", 0)}</div><div class="metric-label">严重告警</div></div>', unsafe_allow_html=True)
        with c3:
            st.markdown(f'<div style="text-align: center; padding: 20px;"><div class="metric-value" style="background: linear-gradient(135deg, #ffaa00, #ffd93d); -webkit-background-clip: text;">{status.get("warning_alerts", 0)}</div><div class="metric-label">警告</div></div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div style="text-align: center; padding: 20px;"><div class="metric-value" style="background: linear-gradient(135deg, #00ff88, #7ee8fa); -webkit-background-clip: text;">{status.get("normal_devices", 0)}</div><div class="metric-label">正常设备</div></div>', unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        devices = get_devices()
        st.markdown('<div class="industrial-panel"><div class="panel-title">DEVICE REGISTRY</div>', unsafe_allow_html=True)

        df_devices = pd.DataFrame(devices)
        if not df_devices.empty:
            df_display = df_devices.copy()
            if "status" in df_display.columns:
                df_display["status_label"] = df_display["status"].apply(status_label)
            st.dataframe(df_display, use_container_width=True, hide_index=True, height=400)
        st.markdown("</div>", unsafe_allow_html=True)

        logs = get_sensor_logs(hours=1, limit=100)
        if logs:
            st.markdown('<div class="industrial-panel"><div class="panel-title">SENSOR TRENDS</div>', unsafe_allow_html=True)
            df_logs = pd.DataFrame(logs)
            df_logs["timestamp"] = pd.to_datetime(df_logs["timestamp"])

            device_ids = df_logs["device_id"].unique() if "device_id" in df_logs.columns else ["MOTOR-01"]
            selected_device = st.selectbox("选择设备查看趋势", device_ids)
            df_device = df_logs[df_logs["device_id"] == selected_device].sort_values("timestamp") if "device_id" in df_logs.columns else df_logs

            col1, col2 = st.columns(2)
            with col1:
                if "temperature" in df_device.columns:
                    fig = px.line(df_device, x="timestamp", y="temperature", title="温度趋势", markers=True)
                    fig.add_hline(y=80, line_dash="dash", line_color="#ffaa00")
                    fig.add_hline(y=100, line_dash="dash", line_color="#ff2244")
                    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0.2)", font=dict(family="Share Tech Mono", size=10), height=280)
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

                if "current" in df_device.columns:
                    fig = px.line(df_device, x="timestamp", y="current", title="电流趋势", markers=True)
                    fig.add_hline(y=150, line_dash="dash", line_color="#ffaa00")
                    fig.add_hline(y=200, line_dash="dash", line_color="#ff2244")
                    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0.2)", font=dict(family="Share Tech Mono", size=10), height=280)
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            with col2:
                if "vibration" in df_device.columns:
                    fig = px.line(df_device, x="timestamp", y="vibration", title="振动趋势", markers=True)
                    fig.add_hline(y=5.0, line_dash="dash", line_color="#ffaa00")
                    fig.add_hline(y=8.0, line_dash="dash", line_color="#ff2244")
                    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0.2)", font=dict(family="Share Tech Mono", size=10), height=280)
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

                if "pressure" in df_device.columns:
                    fig = px.line(df_device, x="timestamp", y="pressure", title="压力趋势", markers=True)
                    fig.add_hline(y=3.0, line_dash="dash", line_color="#ffaa00")
                    fig.add_hline(y=2.0, line_dash="dash", line_color="#ff2244")
                    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0.2)", font=dict(family="Share Tech Mono", size=10), height=280)
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            st.markdown("</div>", unsafe_allow_html=True)

    # ========== TAB 4: 故障诊断 ==========
    with tab_diagnosis:
        fault_logs = get_fault_logs(limit=50)

        st.markdown('<div class="industrial-panel"><div class="panel-title">DIAGNOSIS HISTORY</div>', unsafe_allow_html=True)

        if fault_logs:
            df_faults = pd.DataFrame(fault_logs)
            if "timestamp" in df_faults.columns:
                df_faults["timestamp"] = pd.to_datetime(df_faults["timestamp"])

            col1, col2, col3 = st.columns(3)
            with col1:
                crit = len(df_faults[df_faults.get("alert_level", "") == "critical"]) if "alert_level" in df_faults.columns else 0
                st.markdown(f'<div style="text-align: center; padding: 16px; background: rgba(255,34,68,0.05); border-radius: 4px; border: 1px solid rgba(255,34,68,0.2);"><div style="font-family: Orbitron; font-size: 1.8rem; color: #ff2244;">{crit}</div><div style="font-size: 0.7rem; color: rgba(255,255,255,0.4);">严重故障</div></div>', unsafe_allow_html=True)
            with col2:
                warn = len(df_faults[df_faults.get("alert_level", "") == "warning"]) if "alert_level" in df_faults.columns else 0
                st.markdown(f'<div style="text-align: center; padding: 16px; background: rgba(255,170,0,0.05); border-radius: 4px; border: 1px solid rgba(255,170,0,0.2);"><div style="font-family: Orbitron; font-size: 1.8rem; color: #ffaa00;">{warn}</div><div style="font-size: 0.7rem; color: rgba(255,255,255,0.4);">警告故障</div></div>', unsafe_allow_html=True)
            with col3:
                if "probability" in df_faults.columns:
                    avg_prob = df_faults["probability"].mean()
                    st.markdown(f'<div style="text-align: center; padding: 16px; background: rgba(0,242,255,0.05); border-radius: 4px; border: 1px solid rgba(0,242,255,0.2);"><div style="font-family: Orbitron; font-size: 1.8rem; color: #00f2ff;">{avg_prob:.1f}%</div><div style="font-size: 0.7rem; color: rgba(255,255,255,0.4);">平均置信度</div></div>', unsafe_allow_html=True)

            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

            if "fault_type" in df_faults.columns:
                fault_counts = df_faults["fault_type"].value_counts()
                fig = go.Figure(data=[go.Pie(
                    labels=fault_counts.index, values=fault_counts.values, hole=0.6,
                    marker=dict(colors=["#00ff88", "#ffaa00", "#ff2244", "#00f2ff", "#ff0080", "#ffd93d", "#a855f7"], line=dict(color="rgba(0,0,0,0.5)", width=2)),
                    textfont=dict(family="Share Tech Mono", size=11, color="white"),
                )])
                fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=280, margin=dict(l=20, r=20, t=20, b=20), showlegend=False,
                    annotations=[dict(text="故障分布", x=0.5, y=0.5, font=dict(family="Orbitron", size=14, color="rgba(255,255,255,0.5)"), showarrow=False)])
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            display_cols = ["timestamp", "device_id", "fault_type", "probability", "alert_level", "symptoms"]
            available_cols = [c for c in display_cols if c in df_faults.columns]
            if available_cols:
                st.dataframe(df_faults[available_cols].head(20), use_container_width=True, hide_index=True, height=350)
        else:
            st.info("暂无诊断记录")

        st.markdown("</div>", unsafe_allow_html=True)

    # ========== TAB 5: 工单中心 ==========
    with tab_orders:
        work_orders = get_work_orders(limit=50)

        st.markdown('<div class="industrial-panel"><div class="panel-title">WORK ORDER MANAGEMENT</div>', unsafe_allow_html=True)

        if work_orders:
            df_orders = pd.DataFrame(work_orders)
            if "timestamp" in df_orders.columns:
                df_orders["timestamp"] = pd.to_datetime(df_orders["timestamp"])

            stat_cols = st.columns(5)
            stats = [
                ("全部工单", len(df_orders), "#00f2ff"),
                ("待处理", len(df_orders[df_orders.get("status", "") == "pending"]) if "status" in df_orders.columns else 0, "#ffaa00"),
                ("进行中", len(df_orders[df_orders.get("status", "") == "in_progress"]) if "status" in df_orders.columns else 0, "#00f2ff"),
                ("已完成", len(df_orders[df_orders.get("status", "") == "completed"]) if "status" in df_orders.columns else 0, "#00ff88"),
                ("总成本", f"¥{df_orders['estimated_cost'].sum():,}" if "estimated_cost" in df_orders.columns else "¥0", "#ff0080"),
            ]
            for i, (label, count, color) in enumerate(stats):
                with stat_cols[i]:
                    st.markdown(f'<div style="text-align: center; padding: 12px; background: rgba(0,0,0,0.2); border-radius: 4px; border: 1px solid {color}22;"><div style="font-family: Orbitron; font-size: 1.4rem; color: {color}; font-weight: 700;">{count}</div><div style="font-size: 0.65rem; color: rgba(255,255,255,0.4); letter-spacing: 1px;">{label}</div></div>', unsafe_allow_html=True)

            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

            for _, order in df_orders.head(15).iterrows():
                sc = status_color(order.get("status", "pending"))
                st.markdown(f"""
                <div class="work-order-card">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
                        <div>
                            <div style="font-family: 'Orbitron'; font-size: 0.85rem; color: #00f2ff; font-weight: 600;">{order.get('order_number', 'N/A')}</div>
                            <div style="font-size: 0.75rem; color: rgba(255,255,255,0.5); margin-top: 2px;">{order.get('device_id', 'N/A')} | {order.get('device_name', '')}</div>
                        </div>
                        <div style="text-align: right;">
                            <span style="font-size: 0.7rem; padding: 2px 10px; border-radius: 2px; background: {sc}22; color: {sc}; border: 1px solid {sc}44;">{order.get('status', 'unknown').upper()}</span>
                            <div style="font-size: 0.7rem; color: rgba(255,255,255,0.3); margin-top: 4px;">{order.get('timestamp', '')}</div>
                        </div>
                    </div>
                    <div style="display: flex; gap: 20px; margin-bottom: 8px;">
                        <div><span style="color: rgba(255,255,255,0.4); font-size: 0.7rem;">故障:</span> <span style="color: rgba(255,255,255,0.8); font-size: 0.8rem;">{order.get('fault_type', 'N/A')}</span></div>
                        <div><span style="color: rgba(255,255,255,0.4); font-size: 0.7rem;">措施:</span> <span style="color: rgba(255,255,255,0.8); font-size: 0.8rem;">{order.get('maintenance_action', 'N/A')}</span></div>
                        <div><span style="color: rgba(255,255,255,0.4); font-size: 0.7rem;">优先级:</span> <span style="color: {'#ff2244' if 'P0' in str(order.get('priority', '')) else '#ffaa00' if 'P1' in str(order.get('priority', '')) else '#00f2ff'}; font-size: 0.8rem;">{order.get('priority', 'N/A')}</span></div>
                    </div>
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div style="font-size: 0.75rem; color: rgba(255,255,255,0.5);">👤 {order.get('assigned_to', 'N/A')} | 💰 ¥{order.get('estimated_cost', 0):,} | ⏱ {order.get('estimated_hours', 0)}h</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("暂无维修工单")

        st.markdown("</div>", unsafe_allow_html=True)

    # ========== TAB 6: 报告中心 ==========
    with tab_reports:
        reports = get_reports(limit=20)

        col_list, col_detail = st.columns([40, 60])

        with col_list:
            st.markdown('<div class="industrial-panel"><div class="panel-title">REPORT ARCHIVE</div>', unsafe_allow_html=True)

            if reports:
                for report in reports:
                    type_colors = {"diagnosis": "#00f2ff", "daily": "#00ff88", "risk": "#ffaa00"}
                    tc = type_colors.get(report.get("report_type", ""), "#888")
                    type_names = {"diagnosis": "诊断", "daily": "日报", "risk": "风险"}
                    ts = report.get("timestamp", "")
                    if isinstance(ts, str):
                        ts = ts[:16]
                    st.markdown(f"""
                    <div style="background: rgba(0,0,0,0.2); border: 1px solid {tc}22; border-left: 3px solid {tc}; border-radius: 0 4px 4px 0; padding: 12px; margin-bottom: 8px;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span style="font-family: 'Orbitron'; font-size: 0.75rem; color: {tc}; font-weight: 600;">{report.get('id', 'N/A')}</span>
                            <span style="font-size: 0.65rem; padding: 1px 6px; border-radius: 2px; background: {tc}22; color: {tc};">{type_names.get(report.get('report_type', ''), report.get('report_type', ''))}</span>
                        </div>
                        <div style="font-size: 0.8rem; color: rgba(255,255,255,0.7); margin-top: 4px;">{report.get('title', 'N/A')}</div>
                        <div style="font-size: 0.7rem; color: rgba(255,255,255,0.4); margin-top: 4px;">{ts} | {str(report.get('summary', ''))[:40]}...</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("暂无报告")

            st.markdown("</div>", unsafe_allow_html=True)

        with col_detail:
            st.markdown('<div class="industrial-panel" style="height: 100%;"><div class="panel-title">REPORT PREVIEW</div>', unsafe_allow_html=True)

            if reports:
                report = reports[0]
                st.markdown(f"""
                <div style="margin-bottom: 16px;">
                    <div style="font-family: 'Orbitron'; font-size: 1rem; color: #00f2ff; font-weight: 600;">{report.get('title', 'N/A')}</div>
                    <div style="font-size: 0.75rem; color: rgba(255,255,255,0.4); margin-top: 4px;">
                        {report.get('id', 'N/A')} | {report.get('timestamp', '')} | {report.get('created_by', 'N/A')}
                    </div>
                </div>
                <div class="report-content">
                    {str(report.get('content', '')).replace(chr(10), '<br>')}
                </div>
                """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

    # ========== TAB 7: 数据分析 ==========
    with tab_analytics:
        st.markdown('<div class="industrial-panel"><div class="panel-title">HEALTH TREND ANALYSIS</div>', unsafe_allow_html=True)

        devices = get_devices()
        fig = go.Figure()
        days = pd.date_range(end=datetime.now(), periods=30, freq='D')
        for dev in devices[:4]:
            base_health = dev.get("health_score", 90)
            trend = [max(0, min(100, base_health + random.gauss(0, 5) + np.sin(i/5)*3)) for i in range(30)]
            fig.add_trace(go.Scatter(x=days, y=trend, mode='lines', name=dev.get("id", "Unknown"), line=dict(width=1.5)))

        fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.2)', height=300, margin=dict(l=40, r=20, t=20, b=20),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(size=10, color='rgba(255,255,255,0.5)')),
            font=dict(family='Share Tech Mono', size=10, color='rgba(255,255,255,0.6)'),
            xaxis=dict(showgrid=True, gridcolor='rgba(0,242,255,0.05)'), yaxis=dict(showgrid=True, gridcolor='rgba(0,242,255,0.05)', range=[0, 100]))
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
        st.markdown("</div>", unsafe_allow_html=True)

        col_a1, col_a2 = st.columns(2)

        with col_a1:
            st.markdown('<div class="industrial-panel"><div class="panel-title">ALERT TREND</div>', unsafe_allow_html=True)
            alert_data = pd.DataFrame({
                "日期": pd.date_range(end=datetime.now(), periods=14, freq='D'),
                "严重": [random.randint(0, 3) for _ in range(14)],
                "警告": [random.randint(1, 8) for _ in range(14)],
                "正常": [random.randint(20, 35) for _ in range(14)],
            })
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(x=alert_data["日期"], y=alert_data["严重"], name="严重", marker_color="#ff2244"))
            fig2.add_trace(go.Bar(x=alert_data["日期"], y=alert_data["警告"], name="警告", marker_color="#ffaa00"))
            fig2.add_trace(go.Bar(x=alert_data["日期"], y=alert_data["正常"], name="正常", marker_color="#00ff88"))
            fig2.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.2)', height=280, margin=dict(l=40, r=20, t=20, b=20),
                barmode='stack', legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(size=10, color='rgba(255,255,255,0.5)')),
                font=dict(family='Share Tech Mono', size=10), xaxis=dict(showgrid=True, gridcolor='rgba(0,242,255,0.05)'), yaxis=dict(showgrid=True, gridcolor='rgba(0,242,255,0.05)'))
            st.plotly_chart(fig2, use_container_width=True, config={'displayModeBar': False})
            st.markdown("</div>", unsafe_allow_html=True)

        with col_a2:
            st.markdown('<div class="industrial-panel"><div class="panel-title">COST ANALYSIS</div>', unsafe_allow_html=True)
            cost_data = pd.DataFrame({
                "月份": pd.date_range(end=datetime.now(), periods=6, freq='MS').strftime('%Y-%m'),
                "维修成本": [random.randint(15000, 80000) for _ in range(6)],
                "预防成本": [random.randint(5000, 25000) for _ in range(6)],
            })
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(x=cost_data["月份"], y=cost_data["维修成本"], mode='lines+markers', name="维修成本", line=dict(color='#ff2244', width=2), marker=dict(size=6)))
            fig3.add_trace(go.Scatter(x=cost_data["月份"], y=cost_data["预防成本"], mode='lines+markers', name="预防成本", line=dict(color='#00f2ff', width=2), marker=dict(size=6)))
            fig3.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.2)', height=280, margin=dict(l=40, r=20, t=20, b=20),
                legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(size=10, color='rgba(255,255,255,0.5)')),
                font=dict(family='Share Tech Mono', size=10), xaxis=dict(showgrid=True, gridcolor='rgba(0,242,255,0.05)'), yaxis=dict(showgrid=True, gridcolor='rgba(0,242,255,0.05)'))
            st.plotly_chart(fig3, use_container_width=True, config={'displayModeBar': False})
            st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
