"""
API Routes for DDoS Defense Simulator
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from datetime import datetime

from simulation.engine import SimulationEngine
from utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)

# Global simulation engine instance
simulation_engine: SimulationEngine | None = None


def get_simulation_engine() -> SimulationEngine:
    """Dependency to get simulation engine instance"""
    global simulation_engine
    if simulation_engine is None:
        simulation_engine = SimulationEngine()
    return simulation_engine


@router.get("/status")
async def get_status():
    """Get API status"""
    return {
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


@router.post("/simulation/start")
async def start_simulation(
    config: Dict[str, Any] = None,
    engine: SimulationEngine = Depends(get_simulation_engine)
):
    """Start the DDoS simulation"""
    try:
        if engine.is_running():
            raise HTTPException(status_code=400, detail="Simulation already running")

        await engine.start(config or {})
        logger.info("Simulation started")

        return {
            "status": "started",
            "message": "Simulation has been started successfully",
            "simulation_id": engine.simulation_id,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error starting simulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/simulation/stop")
async def stop_simulation(engine: SimulationEngine = Depends(get_simulation_engine)):
    """Stop the running simulation"""
    try:
        if not engine.is_running():
            raise HTTPException(status_code=400, detail="No simulation is running")

        await engine.stop()
        logger.info("Simulation stopped")

        return {
            "status": "stopped",
            "message": "Simulation has been stopped",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error stopping simulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/simulation/status")
async def get_simulation_status(engine: SimulationEngine = Depends(get_simulation_engine)):
    """Get current simulation status"""
    try:
        status = engine.get_status()
        return {
            "status": status,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting simulation status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_metrics(engine: SimulationEngine = Depends(get_simulation_engine)):
    """Get simulation metrics"""
    try:
        metrics = engine.get_metrics()
        return {
            "metrics": metrics,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/history")
async def get_metrics_history(
    limit: int = 100,
    engine: SimulationEngine = Depends(get_simulation_engine)
):
    """Get historical metrics"""
    try:
        history = engine.get_metrics_history(limit)
        return {
            "history": history,
            "count": len(history),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting metrics history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/simulation/reset")
async def reset_simulation(engine: SimulationEngine = Depends(get_simulation_engine)):
    """Reset the simulation to initial state"""
    try:
        await engine.reset()
        logger.info("Simulation reset")

        return {
            "status": "reset",
            "message": "Simulation has been reset",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error resetting simulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

