CREATE TABLE content (
    content_id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    source TEXT,
    publish_date DATE,
    estimated_read_time INT
);

CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    signup_date DATE NOT NULL
);

CREATE TABLE interactions (
    interaction_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    content_id INT NOT NULL,
    clicked INT,
    time_spent FLOAT,
    scroll_depth FLOAT,
    interaction_date DATE,

    CONSTRAINT fk_user
        FOREIGN KEY(user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_content
        FOREIGN KEY(content_id)
        REFERENCES content(content_id)
        ON DELETE CASCADE
);

CREATE TABLE content_scores (
    content_id INT PRIMARY KEY,
    signal_score FLOAT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_score_content
        FOREIGN KEY(content_id)
        REFERENCES content(content_id)
        ON DELETE CASCADE
);