# kana-ai-services

## 🗃️ Database Migrations

This project uses Alembic for database migrations. Follow the steps below to create and apply a new migration:

### 1. Create a model

Add your new SQLAlchemy model inside:

```bash
domain/{domain-name}/models.py
```

Example:

```python
# domain/user/models.py
from sqlalchemy import Column, Integer, String
from src.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)

```

### 2. Import the model in Alembic

Edit alembic/env.py and import the new model:

```python
from domain.user import models
```

### 3. Generate the migration

```python
alembic revision --autogenerate -m "add user table"
```

### 4. Apply the migration

```bash
alembic upgrade head
```
# How to Run

Follow these steps to set up and run the application:

### 1. Ensure Kafka and Zookeeper are Installed and Running
- First, make sure **Kafka** and **Zookeeper** are already installed and running.
- You can easily set them up using **Docker**. A `docker-compose.yml` file has been provided in the root directory.
  - To start, simply run:  
    ```bash
    docker compose up
    ```

### 2. Open Two Terminals in the Root Directory
You will need two separate terminal windows to run the services concurrently.

#### 2.1. Activate Virtual Environment (venv)
- In **both terminals**, activate the virtual environment by running:
  ```bash
  source venv/bin/activate  # For Mac/Linux
  # OR
  .\venv\Scripts\activate  # For Windows
  ```
#### 2.2. Start Kafka Consumer
- In Terminal 1, run the Kafka consumer service:
  ```bash
  python -m app.external_services.material_kafka_consumer
  ```
#### 2.3. Start the API Server
- In Terminal 2, start the API server using Uvicorn:
  ```bash
  uvicorn app.main:app --reload
  ```

# Notes:
- Make sure both Kafka and Zookeeper are successfully running before starting the services.
- The API server will be available at http://localhost:8000 once it’s up and running.