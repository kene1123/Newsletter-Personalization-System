from datetime import datetime, timedelta
import random

def generate_users(n=20):
    return [
        (datetime.today() - timedelta(days=random.randint(0, 60)),)
        for _ in range(n)
    ]