your_project/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app instance & routes
│   ├── api/
│   │   ├── __init__.py
│   │   └── endpoints.py # API route definitions
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py      # Example Pydantic models
│   └── core/
│       ├── __init__.py
│       └── config.py    # Settings/configuration
├── tests/
│   └── test_main.py     # Example test
├── requirements.txt
└── README.md



# py_server

A FastAPI project scaffold.

## Quickstart

1. Install dependencies:

pip install -r requirements.txt

uvicorn app.main:app --reload

3. Visit [http://localhost:8000](http://localhost:8000)