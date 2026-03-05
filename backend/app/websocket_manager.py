from typing import Dict, List

from fastapi import WebSocket


class OrderWebSocketManager:
    def __init__(self) -> None:
        self._connections_by_order: Dict[str, List[WebSocket]] = {}

    async def connect(self, order_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections_by_order.setdefault(order_id, []).append(websocket)

    def disconnect(self, order_id: str, websocket: WebSocket) -> None:
        connections = self._connections_by_order.get(order_id)
        if not connections:
            return
        if websocket in connections:
            connections.remove(websocket)
        if not connections:
            self._connections_by_order.pop(order_id, None)

    async def broadcast_status(self, order_id: str, status: str) -> None:
        connections = self._connections_by_order.get(order_id, [])
        stale_connections: List[WebSocket] = []
        for connection in connections:
            try:
                await connection.send_json({"order_id": order_id, "status": status})
            except Exception:
                stale_connections.append(connection)

        for conn in stale_connections:
            self.disconnect(order_id, conn)


order_ws_manager = OrderWebSocketManager()

