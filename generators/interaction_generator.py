import random
from datetime import datetime, timedelta

def generate_interactions(users, contents, n=500):
    data = []

    for _ in range(n):
        user = random.choice(users)
        content = random.choice(contents)

        clicked = random.choices([0,1], weights=[0.6, 0.4])[0]

        time_spent = random.uniform(5, 120) if clicked else random.uniform(1, 10)
        scroll_depth = random.uniform(0.1, 1.0) if clicked else random.uniform(0.05, 0.3)

        data.append((
            user,
            content,
            clicked,
            time_spent,
            scroll_depth,
            datetime.today() - timedelta(days=random.randint(0, 7))
        ))

    return data