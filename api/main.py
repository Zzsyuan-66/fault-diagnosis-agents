"""FastAPI application for the fault diagnosis system."""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Dict
from datetime import datetime, timedelta

from data import init_db, get_db, SensorLog, FaultLog, WorkOrder, Report
from data.sensor_simulator import simulator
from graph import DiagnosisWorkflow
from utils.logger import logger
from utils.config import settings

app = FastAPI(
    title="Industrial Fault Diagnosis System",
    description="Multi-Agent Fault Diagnosis and Decision System for Industrial Equipment",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

workflow = DiagnosisWorkflow()


@app.on_event("startup")
async def startup_event():
    await init_db()
    logger.info("Application started successfully")


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
    }


@app.get("/devices")
async def get_devices():
    try:
        devices = simulator.get_device_list()
        return {
            "success": True,
            "data": devices,
            "count": len(devices),
        }
    except Exception as e:
        logger.error(f"Error getting devices: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status")
async def get_status(db: AsyncSession = Depends(get_db)):
    try:
        # Get recent sensor logs (last 10 minutes)
        time_threshold = datetime.utcnow() - timedelta(minutes=10)
        
        query = select(SensorLog).where(
            SensorLog.timestamp >= time_threshold
        ).order_by(desc(SensorLog.timestamp)).limit(100)
        
        result = await db.execute(query)
        recent_logs = result.scalars().all()
        
        # Count by alert level
        critical_count = sum(1 for log in recent_logs if log.alert_level == "严重")
        warning_count = sum(1 for log in recent_logs if log.alert_level == "警告")
        normal_count = sum(1 for log in recent_logs if log.alert_level == "正常")
        
        # Get unique devices
        unique_devices = len(set(log.device_id for log in recent_logs))
        if unique_devices == 0:
            unique_devices = len(simulator.devices)

        return {
            "success": True,
            "data": {
                "total_devices": unique_devices,
                "critical_alerts": critical_count,
                "warning_alerts": warning_count,
                "normal_devices": normal_count,
                "last_update": datetime.utcnow().isoformat(),
            }
        }
    except Exception as e:
        logger.error(f"Error getting status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/run_diagnosis")
async def run_diagnosis(db: AsyncSession = Depends(get_db)):
    try:
        logger.info("Starting diagnosis workflow via API")

        sensor_data_list = simulator.generate_sensor_data()

        for sensor_data in sensor_data_list:
            sensor_log = SensorLog(**sensor_data)
            db.add(sensor_log)
        
        await db.commit()

        result = await workflow.run(sensor_data_list)

        for diagnosis in result.get("diagnosis_results", []):
            fault_log = FaultLog(
                device_id=diagnosis["device_id"],
                alert_level=diagnosis["alert_level"],
                fault_type=diagnosis["primary_fault"],
                probability=diagnosis["primary_probability"],
                diagnosis_detail=diagnosis["diagnosis_detail"],
            )
            db.add(fault_log)

        for work_order in result.get("work_orders", []):
            wo = WorkOrder(**work_order)
            db.add(wo)

        for report in result.get("reports", []):
            rpt = Report(**report)
            db.add(rpt)
        
        await db.commit()
        
        logger.info("Diagnosis workflow completed and saved to database")
        
        return {
            "success": True,
            "data": {
                "monitor_summary": result.get("monitor_summary"),
                "diagnosis_count": len(result.get("diagnosis_results", [])),
                "work_order_count": len(result.get("work_orders", [])),
                "report_count": len(result.get("reports", [])),
            },
            "message": "Diagnosis completed successfully"
        }
        
    except Exception as e:
        logger.error(f"Error running diagnosis: {str(e)}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/work_orders")
async def get_work_orders(
    limit: int = 50,
    status: str = None,
    db: AsyncSession = Depends(get_db)
):
    try:
        query = select(WorkOrder).order_by(desc(WorkOrder.timestamp))
        
        if status:
            query = query.where(WorkOrder.status == status)
        
        query = query.limit(limit)
        
        result = await db.execute(query)
        work_orders = result.scalars().all()
        
        return {
            "success": True,
            "data": [wo.to_dict() for wo in work_orders],
            "count": len(work_orders),
        }
        
    except Exception as e:
        logger.error(f"Error getting work orders: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports")
async def get_reports(
    limit: int = 20,
    report_type: str = None,
    db: AsyncSession = Depends(get_db)
):
    try:
        query = select(Report).order_by(desc(Report.timestamp))
        
        if report_type:
            query = query.where(Report.report_type == report_type)
        
        query = query.limit(limit)
        
        result = await db.execute(query)
        reports = result.scalars().all()
        
        return {
            "success": True,
            "data": [rpt.to_dict() for rpt in reports],
            "count": len(reports),
        }
        
    except Exception as e:
        logger.error(f"Error getting reports: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sensor_logs")
async def get_sensor_logs(
    device_id: str = None,
    hours: int = 24,
    limit: int = 1000,
    db: AsyncSession = Depends(get_db)
):
    try:
        time_threshold = datetime.utcnow() - timedelta(hours=hours)
        
        query = select(SensorLog).where(
            SensorLog.timestamp >= time_threshold
        )
        
        if device_id:
            query = query.where(SensorLog.device_id == device_id)
        
        query = query.order_by(desc(SensorLog.timestamp)).limit(limit)
        
        result = await db.execute(query)
        sensor_logs = result.scalars().all()
        
        return {
            "success": True,
            "data": [log.to_dict() for log in sensor_logs],
            "count": len(sensor_logs),
        }
        
    except Exception as e:
        logger.error(f"Error getting sensor logs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fault_logs")
async def get_fault_logs(
    device_id: str = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    try:
        query = select(FaultLog).order_by(desc(FaultLog.timestamp))
        
        if device_id:
            query = query.where(FaultLog.device_id == device_id)
        
        query = query.limit(limit)
        
        result = await db.execute(query)
        fault_logs = result.scalars().all()
        
        return {
            "success": True,
            "data": [log.to_dict() for log in fault_logs],
            "count": len(fault_logs),
        }
        
    except Exception as e:
        logger.error(f"Error getting fault logs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
    )
