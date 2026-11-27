"""SQLAlchemy 数据库模型。

业务表关系（诊断一次写入链路）：
  sensor_logs → fault_logs → work_orders、reports
设备编号（MOTOR/FAN/PUMP 各 2 台）不单独建表，用 device_id 关联。
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
import enum

Base = declarative_base()

# 供 table_docs 表同步及文档引用（在数据库工具中可查询此表查看说明）
TABLE_DESCRIPTIONS = {
    "sensor_logs": (
        "传感器日志：每台设备每次采样的一条工况快照（温度/振动/电流/压力 + 告警等级）。"
        "来源：sensor_simulator；在 run_diagnosis 或 generate_demo_data 时写入。"
        "用途：曲线图、GET /sensor_logs、近期告警统计。"
    ),
    "fault_logs": (
        "故障诊断日志：Diagnose Agent 对异常设备给出的结论。"
        "含主故障类型、置信度及 diagnosis_detail（各故障概率 JSON，可含 LLM 补充）。"
        "仅当本次流程进入诊断且有结果时写入。"
    ),
    "work_orders": (
        "维修工单：Planner Agent 根据诊断生成的维修任务（动作、优先级、状态、说明等）。"
        "对应前端工单列表、GET /work_orders。"
    ),
    "reports": (
        "报告归档：Report Agent 生成的 Markdown 等正文（诊断报告、日报、风险报告等）。"
        "generate_demo_data 默认每天仅第 1 次采样写报告，故条数通常少于传感器/工单。"
    ),
    "table_docs": "本表：各业务表的中文说明，便于在 SQLite 客户端中查阅（SQLite 不支持表级 COMMENT）。",
}


class AlertLevel(str, enum.Enum):
    """告警等级枚举。"""
    NORMAL = "正常"
    WARNING = "警告"
    CRITICAL = "严重"


class DeviceType(str, enum.Enum):
    """设备类型枚举。"""
    MOTOR = "电机"
    FAN = "风机"
    PUMP = "水泵"


class FaultType(str, enum.Enum):
    """故障类型枚举。"""
    BEARING_WEAR = "轴承磨损"
    OVERLOAD = "过载运行"
    COOLING_FAILURE = "散热异常"
    LUBRICATION_INSUFFICIENT = "润滑不足"
    LEAKAGE = "泄漏故障"
    NORMAL = "正常"


class MaintenanceAction(str, enum.Enum):
    """维修动作枚举。"""
    CONTINUE = "继续运行"
    REDUCE_LOAD = "降载运行"
    INSPECT_24H = "24小时内检修"
    STOP_IMMEDIATELY = "立即停机"
    REPLACE_PARTS = "更换零部件"


class SensorLog(Base):
    """传感器日志表 sensor_logs — 一次采样的原始传感器数据 + Monitor 告警等级。"""

    __tablename__ = "sensor_logs"

    id = Column(Integer, primary_key=True, index=True, comment="主键")
    device_id = Column(String(50), index=True, nullable=False, comment="设备编号，如 MOTOR-001")
    device_type = Column(String(20), nullable=False, comment="设备类型：电机/风机/水泵")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True, comment="采样时间")
    temperature = Column(Float, nullable=False, comment="温度 ℃")
    vibration = Column(Float, nullable=False, comment="振动 mm/s")
    current = Column(Float, nullable=False, comment="电流 A")
    pressure = Column(Float, nullable=False, comment="压力 MPa")
    alert_level = Column(String(20), default=AlertLevel.NORMAL.value, comment="正常/警告/严重")

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "device_id": self.device_id,
            "device_type": self.device_type,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "temperature": self.temperature,
            "vibration": self.vibration,
            "current": self.current,
            "pressure": self.pressure,
            "alert_level": self.alert_level,
        }


class FaultLog(Base):
    """故障诊断表 fault_logs — Diagnose Agent 输出的主故障与概率明细。"""

    __tablename__ = "fault_logs"

    id = Column(Integer, primary_key=True, index=True, comment="主键")
    device_id = Column(String(50), index=True, nullable=False, comment="设备编号")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True, comment="诊断时间")
    alert_level = Column(String(20), nullable=False, comment="告警等级")
    fault_type = Column(String(50), nullable=False, comment="主故障类型")
    probability = Column(Float, nullable=False, comment="主故障置信度（%）")
    diagnosis_detail = Column(Text, comment="各故障概率 JSON / LLM 诊断详情")

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "device_id": self.device_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "alert_level": self.alert_level,
            "fault_type": self.fault_type,
            "probability": self.probability,
            "diagnosis_detail": self.diagnosis_detail,
        }


class WorkOrder(Base):
    """维修工单表 work_orders — 维修动作、优先级与工单状态。"""

    __tablename__ = "work_orders"

    id = Column(Integer, primary_key=True, index=True, comment="主键")
    order_number = Column(String(50), unique=True, index=True, nullable=False, comment="工单号")
    device_id = Column(String(50), index=True, nullable=False, comment="设备编号")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True, comment="创建时间")
    fault_type = Column(String(50), nullable=False, comment="关联故障类型")
    maintenance_action = Column(String(50), nullable=False, comment="维修动作")
    priority = Column(String(20), nullable=False, comment="优先级")
    status = Column(String(20), default="待处理", comment="工单状态")
    description = Column(Text, comment="工单说明")
    assigned_to = Column(String(100), comment="指派人员")

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "order_number": self.order_number,
            "device_id": self.device_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "fault_type": self.fault_type,
            "maintenance_action": self.maintenance_action,
            "priority": self.priority,
            "status": self.status,
            "description": self.description,
            "assigned_to": self.assigned_to,
        }


class Report(Base):
    """报告表 reports — 诊断/日报/风险等长文报告内容。"""

    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True, comment="主键")
    report_type = Column(String(50), nullable=False, comment="报告类型")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True, comment="生成时间")
    title = Column(String(200), nullable=False, comment="标题")
    content = Column(Text, nullable=False, comment="正文（多为 Markdown）")
    summary = Column(Text, comment="摘要")
    created_by = Column(String(100), default="System", comment="创建方，如 Report Agent")

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "report_type": self.report_type,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "title": self.title,
            "content": self.content,
            "summary": self.summary,
            "created_by": self.created_by,
        }


class TableDoc(Base):
    """表说明元数据 table_docs — 在数据库客户端中查看各表含义（SQLite 无原生表注释）。"""

    __tablename__ = "table_docs"

    table_name = Column(String(64), primary_key=True, comment="业务表名")
    description = Column(Text, nullable=False, comment="该表用途说明")