import os


def load_env_file() -> None:
    path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


load_env_file()


class Settings:
    MAIN_SERVICE_URL = os.getenv("MAIN_SERVICE_URL", "http://localhost:8080")
    PARTITION_ASYNC_TOKEN = os.getenv("PARTITION_ASYNC_TOKEN", "soundrw8")

    def orientation_url(self, partition_system_id: int) -> str:
        return f"{self.MAIN_SERVICE_URL}/api/partitions/{partition_system_id}/orientation"


settings = Settings()
