import random
from datetime import datetime, timedelta

def generate_content(n=50):
    categories = ["funding", "dev", "strategy", "web3"]
    sources = ["a16z", "coinbase", "messari", "theblock"]

    data = []
    for i in range(n):
        data.append((
            f"Content {i}",
            random.choice(categories),
            random.choice(sources),
            datetime.today() - timedelta(days=random.randint(0, 30)),
            random.randint(3, 10)
        ))
    return data