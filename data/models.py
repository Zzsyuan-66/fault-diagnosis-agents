"""SQLAlchemy database models."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Enum
from sqlalchemy.ext.declarative import declarative_base
import enum

Base = declarative_base()


class AlertLevel(str, enum.Enum):
    """Alert level enumeration."""
    NORMAL = "正常"
    WARNING = "警告"
    CRITICAL = "严重"


class DeviceType(str, enum.Enum):
    """Device type enumeration."""
    MOTOR = "电机"
    FAN = "风机"
    PUMP = "水泵"


class FaultType(str, enum.Enum):
    """Fault type enumeration."""
    BEARING_WEAR = "轴承磨损"
    OVERLOAD = "过载运行"
    COOLING_FAILURE = "散热异常"
    LUBRICATION_INSUFFICIENT = "润滑不足"
    LEAKAGE = "泄漏故障"
    NORMAL = "正常"


class MaintenanceAction(str, enum.Enum):
    """Maintenance action enumeration."""
    CONTINUE = "继续运行"
    REDUCE_LOAD = "降载运行"
    INSPECT_24H = "24小时内检修"
    STOP_IMMEDIATELY = "立即停机"
    REPLACE_PARTS = "更换零部件"


class SensorLog(Base):
    """Sensor data log table."""
    __tablename__ = "sensor_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(50), index=True, nullable=False)
    device_type = Column(String(20), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    temperature = Column(Float, nullable=False)
    vibration = Column(Float, nullable=False)
    current = Column(Float, nullable=False)
    pressure = Column(Float, nullable=False)
    alert_level = Column(String(20), default=AlertLevel.NORMAL.value)
    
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
    """Fault diagnosis log table."""
    __tablename__ = "fault_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(50), index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    alert_level = Column(String(20), nullable=False)
    fault_type = Column(String(50), nullable=False)
    probability = Column(Float, nullable=False)
    diagnosis_detail = Column(Text)
    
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
    """Work order table."""
    __tablename__ = "work_orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(50), unique=True, index=True, nullable=False)
    device_id = Column(String(50), index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    fault_type = Column(String(50), nullable=False)
    maintenance_action = Column(String(50), nullable=False)
    priority = Column(String(20), nullable=False)
    status = Column(String(20), default="待处理")
    description = Column(Text)
    assigned_to = Column(String(100))
    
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
    """Report table."""
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String(50), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text)
    created_by = Column(String(100), default="System")
    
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
