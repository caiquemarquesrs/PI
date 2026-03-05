import json
import os
from typing import Optional

from aiokafka import AIOKafkaProducer


KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
ORDERS_TOPIC = os.getenv("KAFKA_ORDERS_TOPIC", "orders")


class KafkaProducerService:
    def __init__(self) -> None:
        self._producer: Optional[AIOKafkaProducer] = None

    async def start(self) -> None:
        if self._producer is None:
            self._producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
            await self._producer.start()

    async def stop(self) -> None:
        if self._producer is not None:
            await self._producer.stop()
            self._producer = None

    async def send_order_created(self, order_id: str) -> None:
        if self._producer is None:
            raise RuntimeError("Kafka producer is not started")
        payload = {"order_id": order_id}
        await self._producer.send_and_wait(
            ORDERS_TOPIC, json.dumps(payload).encode("utf-8")
        )


kafka_producer_service = KafkaProducerService()

