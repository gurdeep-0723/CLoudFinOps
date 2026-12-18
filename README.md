

\# CloudFinOps – Multi-Cloud Cost Management Platform



CloudFinOps is a multi-cloud financial operations platform designed to help organizations monitor, analyze, manage, and optimize their cloud spending.



The platform provides centralized cloud cost visibility, budget monitoring, spending analytics, and cost optimization recommendations through a web-based dashboard.



\## Features



\### 1. Organization Management

\- Create and manage organizations.

\- View registered organizations.



\### 2. Cloud Account Management

\- Register AWS, Azure, and GCP accounts.

\- Associate cloud accounts with organizations.

\- Update cloud account details.

\- Activate and deactivate cloud accounts.



\### 3. Cost Management

\- Record cloud service expenses.

\- Track service names, regions, costs, and usage dates.

\- Filter cost records.

\- View individual cost records.

\- Export cost records to CSV.



\### 4. Cost Analytics

\- Monthly spending analytics.

\- Service-wise spending breakdown.

\- Cloud spending summaries.



\### 5. Budget Management

\- Create cloud budgets.

\- Track total spending against budgets.

\- Calculate remaining budgets.

\- Monitor budget utilization.

\- Identify healthy, warning, and exceeded budgets.



\### 6. Cost Optimization

\- Identify expensive cloud services.

\- Generate cost optimization recommendations.

\- Estimate potential savings.

\- Assign recommendation priorities.



\### 7. Dashboard

\- Total cloud spending.

\- Organization and cloud account statistics.

\- Active and inactive account monitoring.

\- Budget overview.

\- Spending analytics.

\- Optimization recommendations.



\## Technology Stack



| Component | Technology |

|---|---|

| Frontend | Streamlit |

| Backend | Python, FastAPI |

| Database | PostgreSQL |

| ORM | SQLAlchemy |

| Data Validation | Pydantic |

| Database Migrations | Alembic |

| Containers | Docker, Docker Compose |

| Data Analysis | Pandas |

| Visualization | Plotly |

| API Documentation | Swagger / OpenAPI |



\## Project Architecture



```text

CloudFinOps/

│

├── backend/

│   ├── app/

│   │   ├── api/

│   │   ├── models/

│   │   ├── schemas/

│   │   ├── database/

│   │   └── main.py

│   │

│   ├── alembic/

│   ├── Dockerfile

│   └── requirements.txt

│

├── frontend/

│   ├── app.py

│   └── requirements.txt

│

├── connectors/

├── finops\_engine/

├── infrastructure/

├── scripts/

├── tests/

├── docker-compose.yml

└── README.md

```



\## Installation and Setup



\### Prerequisites

\- Python

\- Docker Desktop

\- Docker Compose



\### 1. Clone the Repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd CloudFinOps

```



\### 2. Start the Backend and Database



```bash

docker compose up --build -d

```



\### 3. Access Backend API Documentation



Open:



http://localhost:8000/docs



\### 4. Start the Streamlit Frontend



Open a new terminal:



```powershell

cd frontend

python -m venv .venv

```



Activate the virtual environment on Windows:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



Install frontend dependencies:



```powershell

pip install streamlit requests pandas plotly

```



Run the dashboard:



```powershell

streamlit run app.py

```



Open:



http://localhost:8501



\## API Modules



| Module | Purpose |

|---|---|

| Organizations | Organization management |

| Cloud Accounts | Cloud account management |

| Costs | Cost record management and analytics |

| Budgets | Budget creation and utilization |

| Optimization | Cost analysis and recommendations |



\## Cost Optimization Logic



The platform analyzes recorded cloud service spending and generates recommendations.



The current demonstration implementation estimates potential savings using an illustrative percentage.



These estimates are not verified cloud-provider savings.



\## Future Enhancements



\- Live AWS Cost Explorer integration.

\- Azure Cost Management integration.

\- Google Cloud Billing integration.

\- Automated budget alerts.

\- Advanced anomaly detection.

\- Machine learning-based cost forecasting.

\- Kubernetes cost allocation.

\- Cloud resource optimization automation.



\## Project Status



Core application features implemented:



\- Organization management

\- Multi-cloud account management

\- Cost tracking

\- Spending analytics

\- Budget monitoring

\- Cost optimization recommendations

\- Streamlit dashboard

\- CSV reporting



\## Disclaimer



This project is a FinOps management platform prototype. Cloud account registration currently stores account information; it does not automatically connect to AWS, Azure, or GCP billing APIs.









\## System Architecture



```mermaid

flowchart TB

&#x20;   U\["User"] --> F\["Streamlit Frontend<br/>Python Dashboard"]



&#x20;   F -->|"HTTP Requests"| A\["FastAPI Backend<br/>REST APIs"]



&#x20;   subgraph Backend\["Backend Application"]

&#x20;       A --> O\["Organization API"]

&#x20;       A --> C\["Cloud Account API"]

&#x20;       A --> CR\["Cost Management API"]

&#x20;       A --> B\["Budget Management API"]

&#x20;       A --> OP\["Cost Optimization API"]

&#x20;   end



&#x20;   O --> ORM\["SQLAlchemy ORM"]

&#x20;   C --> ORM

&#x20;   CR --> ORM

&#x20;   B --> ORM

&#x20;   OP --> ORM



&#x20;   ORM --> DB\[("PostgreSQL Database")]



&#x20;   D\["Docker Compose"] -.-> A

&#x20;   D -.-> DB

```



\### Architecture Explanation



1\. \*\*Streamlit:\*\* Provides the user interface and dashboard.

2\. \*\*FastAPI:\*\* Handles HTTP requests and business logic.

3\. \*\*REST APIs:\*\* Manage organizations, cloud accounts, costs, budgets, and optimization.

4\. \*\*SQLAlchemy:\*\* Connects Python application models to PostgreSQL.

5\. \*\*PostgreSQL:\*\* Stores organizations, accounts, cost records, and budgets.

6\. \*\*Docker Compose:\*\* Runs and manages the backend and database containers.



