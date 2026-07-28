import dramatiq
from dramatiq.brokers.redis import RedisBroker

from memora.config import get_settings
from memora.logging import configure_logging

settings = get_settings()
configure_logging(settings.log_level)
broker = RedisBroker(url=str(settings.redis_url))
dramatiq.set_broker(broker)
