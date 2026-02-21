"""
WebSocket handlers for real-time communication
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
import asyncio
import json
from datetime import datetime

from simulation.engine import SimulationEngine
from utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)


class ConnectionManager:
    """Manages WebSocket connections"""

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept and store new connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New WebSocket connection. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """Remove connection"""
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Send message to all connected clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.append(connection)

        # Remove disconnected clients
        for conn in disconnected:
            if conn in self.active_connections:
                self.active_connections.remove(conn)


# Global connection managers
simulation_manager = ConnectionManager()
metrics_manager = ConnectionManager()


@router.websocket("/simulation")
async def simulation_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time simulation updates"""
    await simulation_manager.connect(websocket)

    try:
        engine = SimulationEngine()

        while True:
            try:
                # Receive messages from client (if any)
                data = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=0.1
                )
                message = json.loads(data)

                # Handle client commands
                if message.get("command") == "get_status":
                    status = engine.get_status()
                    await websocket.send_json({
                        "type": "status",
                        "data": status,
                        "timestamp": datetime.utcnow().isoformat()
                    })

            except asyncio.TimeoutError:
                # No message received, send periodic updates
                if engine.is_running():
                    status = engine.get_status()
                    await websocket.send_json({
                        "type": "update",
                        "data": status,
                        "timestamp": datetime.utcnow().isoformat()
                    })

                await asyncio.sleep(1)  # Update interval

            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON format"
                })

    except WebSocketDisconnect:
        simulation_manager.disconnect(websocket)
        logger.info("Client disconnected from simulation stream")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        simulation_manager.disconnect(websocket)


@router.websocket("/metrics")
async def metrics_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time metrics streaming"""
    await metrics_manager.connect(websocket)

    try:
        engine = SimulationEngine()

        while True:
            try:
                # Send metrics updates
                if engine.is_running():
                    metrics = engine.get_metrics()
                    await websocket.send_json({
                        "type": "metrics",
                        "data": metrics,
                        "timestamp": datetime.utcnow().isoformat()
                    })

                await asyncio.sleep(0.5)  # Faster update interval for metrics

            except asyncio.TimeoutError:
                continue

    except WebSocketDisconnect:
        metrics_manager.disconnect(websocket)
        logger.info("Client disconnected from metrics stream")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        metrics_manager.disconnect(websocket)


async def broadcast_simulation_update(data: dict):
    """Broadcast simulation update to all connected clients"""
    await simulation_manager.broadcast({
        "type": "update",
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    })


async def broadcast_metrics(data: dict):
    """Broadcast metrics to all connected clients"""
    await metrics_manager.broadcast({
        "type": "metrics",
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    })

