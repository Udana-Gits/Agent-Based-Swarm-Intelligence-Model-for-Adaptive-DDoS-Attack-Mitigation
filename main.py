"""
Main entry point for the DDoS Defense Simulator
FastAPI application with CORS, WebSocket, and REST endpoints
"""
import asyncio
import uvicorn
from typing import Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from simulation.engine import SimulationEngine
from utils.logger import setup_logger
from utils.config import get_settings

# Initialize logger and settings
logger = setup_logger(__name__)
settings = get_settings()

# Global simulation engine instance
simulation_engine: SimulationEngine | None = None
background_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager - handles startup and shutdown"""
    global simulation_engine

    # Startup
    logger.info("=" * 60)
    logger.info("Starting DDoS Defense Simulator API")
    logger.info("=" * 60)
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug Mode: {settings.DEBUG}")
    logger.info(f"Host: {settings.HOST}:{settings.PORT}")

    # Initialize simulation engine
    simulation_engine = SimulationEngine()
    logger.info("Simulation engine initialized")

    yield

    # Shutdown
    logger.info("Shutting down DDoS Defense Simulator...")

    # Stop simulation if running
    if simulation_engine and simulation_engine.is_running():
        logger.info("Stopping active simulation...")
        await simulation_engine.stop()

    # Cancel background task if exists
    global background_task
    if background_task and not background_task.done():
        logger.info("Cancelling background task...")
        background_task.cancel()
        try:
            await background_task
        except asyncio.CancelledError:
            pass

    logger.info("Shutdown complete")


# Initialize FastAPI app
app = FastAPI(
    title="DDoS Defense Simulator API",
    description="Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ============================================
# CORS CONFIGURATION
# ============================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info(f"CORS enabled for origins: {settings.CORS_ORIGINS}")


# ============================================
# HEALTH CHECK ENDPOINTS
# ============================================

@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "status": "online",
        "message": "DDoS Defense Simulator API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "simulation_start": "/simulation/start",
            "simulation_stop": "/simulation/stop",
            "simulation_status": "/simulation/status",
            "websocket": "/ws"
        }
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    global simulation_engine

    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
        "simulation_running": simulation_engine.is_running() if simulation_engine else False,
        "timestamp": asyncio.get_event_loop().time()
    }


# ============================================
# SIMULATION CONTROL ENDPOINTS
# ============================================

@app.post("/simulation/start")
async def start_simulation(config: Dict[str, Any] = None):
    """
    Start the DDoS defense simulation

    Args:
        config: Optional configuration dictionary for simulation parameters

    Returns:
        Status message with simulation ID
    """
    global simulation_engine, background_task

    if not simulation_engine:
        raise HTTPException(status_code=500, detail="Simulation engine not initialized")

    if simulation_engine.is_running():
        raise HTTPException(status_code=400, detail="Simulation is already running")

    try:
        # Start simulation
        if config is None:
            config = {}

        await simulation_engine.start(config)
        logger.info(f"Simulation started with ID: {simulation_engine.simulation_id}")

        # Start background loop
        background_task = asyncio.create_task(simulation_background_loop())

        return JSONResponse(
            status_code=200,
            content={
                "status": "started",
                "message": "Simulation started successfully",
                "simulation_id": simulation_engine.simulation_id,
                "config": config
            }
        )

    except Exception as e:
        logger.error(f"Error starting simulation: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to start simulation: {str(e)}")


@app.post("/simulation/stop")
async def stop_simulation():
    """
    Stop the running simulation

    Returns:
        Status message
    """
    global simulation_engine, background_task

    if not simulation_engine:
        raise HTTPException(status_code=500, detail="Simulation engine not initialized")

    if not simulation_engine.is_running():
        raise HTTPException(status_code=400, detail="No simulation is currently running")

    try:
        # Stop simulation
        await simulation_engine.stop()
        logger.info("Simulation stopped")

        # Cancel background task
        if background_task and not background_task.done():
            background_task.cancel()
            try:
                await background_task
            except asyncio.CancelledError:
                pass

        return JSONResponse(
            status_code=200,
            content={
                "status": "stopped",
                "message": "Simulation stopped successfully"
            }
        )

    except Exception as e:
        logger.error(f"Error stopping simulation: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to stop simulation: {str(e)}")


@app.get("/simulation/status")
async def get_simulation_status():
    """
    Get current simulation status

    Returns:
        Simulation status details
    """
    global simulation_engine

    if not simulation_engine:
        raise HTTPException(status_code=500, detail="Simulation engine not initialized")

    try:
        status = simulation_engine.get_status()
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "data": status
            }
        )

    except Exception as e:
        logger.error(f"Error getting simulation status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")


@app.get("/simulation/metrics")
async def get_simulation_metrics():
    """
    Get current simulation metrics

    Returns:
        Current metrics data
    """
    global simulation_engine

    if not simulation_engine:
        raise HTTPException(status_code=500, detail="Simulation engine not initialized")

    try:
        metrics = simulation_engine.get_metrics()
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "data": metrics
            }
        )

    except Exception as e:
        logger.error(f"Error getting metrics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")


# ============================================
# WEBSOCKET ENDPOINT
# ============================================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time simulation updates

    Sends periodic updates about simulation state and metrics
    """
    global simulation_engine

    await websocket.accept()
    logger.info(f"WebSocket connection established: {websocket.client}")

    try:
        while True:
            # Check if simulation is running
            if simulation_engine and simulation_engine.is_running():
                # Get current status and metrics
                status = simulation_engine.get_status()
                metrics = simulation_engine.get_metrics()

                # Send data to client
                await websocket.send_json({
                    "type": "update",
                    "status": status,
                    "metrics": metrics
                })
            else:
                # Send idle status
                await websocket.send_json({
                    "type": "idle",
                    "message": "Simulation not running"
                })

            # Wait before next update
            await asyncio.sleep(1.0)

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {websocket.client}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        try:
            await websocket.close()
        except:
            pass


# ============================================
# BACKGROUND SIMULATION LOOP
# ============================================

async def simulation_background_loop():
    """
    Background asyncio task that runs the simulation loop

    This keeps the simulation running in the background while
    the API remains responsive to requests
    """
    global simulation_engine

    logger.info("Starting background simulation loop")

    try:
        while simulation_engine and simulation_engine.is_running():
            # Execute one simulation step
            simulation_engine.step()
            # Sleep to control simulation speed (10 steps per second)
            await asyncio.sleep(0.1)

    except asyncio.CancelledError:
        logger.info("Background simulation loop cancelled")
        raise
    except Exception as e:
        logger.error(f"Error in background simulation loop: {e}", exc_info=True)
        if simulation_engine:
            await simulation_engine.stop()
    finally:
        logger.info("Background simulation loop ended")


# ============================================
# MAIN ENTRY POINT
# ============================================

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info(f"Starting FastAPI server on {settings.HOST}:{settings.PORT}")
    logger.info("=" * 60)

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info" if settings.DEBUG else "warning",
        access_log=settings.DEBUG
    )


