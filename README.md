Smart Task Analyzer

Smart Task Analyzer is a Django + Django REST Framework (DRF) based API application that analyzes tasks and returns insights such as categorization, priority detection, and recommended scheduling.

🚀 Features

Analyze tasks using a simple REST API

Returns structured insights:

Task category (Work, Personal, Learning, Shopping, etc.)

Priority prediction (High / Medium / Low)

Suggested time allocation

Designed for demonstration and assessment projects

📂 Project Structure
smart_task_analyzer/
│── manage.py
│── db.sqlite3
│── requirements.txt
│
├── analyzer/
│ ├── __init__.py
│ ├── admin.py
│ ├── apps.py
│ ├── models.py
│ ├── serializers.py
│ ├── urls.py
│ ├── views.py
│ └── tests.py
│
├── smart_task_analyzer/
│ ├── __init__.py
│ ├── asgi.py
│ ├── settings.py
│ ├── urls.py
│ └── wsgi.py


⚙️ Installation Guide
1️⃣ Clone or download the project
git clone <your-repo>
cd smart_task_analyzer
2️⃣ Create virtual environment

Windows:
python -m venv venv
venv\Scripts\activate
3️⃣ Install dependencies
pip install -r requirements.txt
4️⃣ Run migrations
python manage.py migrate
5️⃣ Start the development server
python manage.py runserver
