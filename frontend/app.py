
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import date

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CloudFinOps | Financial Intelligence",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://localhost:8000"

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #0b1120;
        color: #e5e7eb;
    }

    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #263247;
    }

    [data-testid="stSidebar"] * {
        color: #e5e7eb;
    }

    .brand {
        font-size: 25px;
        font-weight: 800;
        color: #60a5fa;
        margin-bottom: 0;
    }

    .brand-sub {
        font-size: 11px;
        color: #94a3b8;
        letter-spacing: 2px;
        margin-bottom: 30px;
    }

    .main-title {
        font-size: 30px;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 4px;
    }

    .subtitle {
        color: #94a3b8;
        font-size: 13px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: linear-gradient(145deg, #17243a, #111827);
        border: 1px solid #263852;
        border-radius: 14px;
        padding: 20px;
        min-height: 125px;
    }

    .metric-label {
        color: #94a3b8;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .metric-value {
        color: #f8fafc;
        font-size: 27px;
        font-weight: 800;
        margin-top: 12px;
    }

    .metric-note {
        color: #60a5fa;
        font-size: 11px;
        margin-top: 5px;
    }

    .section-heading {
        font-size: 18px;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 20px;
        margin-bottom: 12px;
    }

    .info-card {
        background: #151f31;
        border: 1px solid #263852;
        border-radius: 12px;
        padding: 18px;
    }

    .status-dot {
        color: #34d399;
        font-weight: 700;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #263852;
        border-radius: 10px;
    }

    .stButton button {
        border-radius: 8px;
        font-weight: 600;
    }

    hr {
        border-color: #263247;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# API HELPERS
# --------------------------------------------------

def api_get(endpoint, params=None):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            params=params,
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

        return None

    except requests.RequestException:
        return None


def get_list(data):
    """Extract a list of records from common API response formats."""
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for value in data.values():
            if isinstance(value, list):
                return value

    return []


def get_number(data, possible_keys):
    """Find a numeric value using common API field names."""
    if isinstance(data, dict):
        for key in possible_keys:
            value = data.get(key)
            if isinstance(value, (int, float)):
                return float(value)

        for value in data.values():
            if isinstance(value, dict):
                result = get_number(value, possible_keys)
                if result is not None:
                    return result

    return None


def money(value, currency="USD"):
    if value is None:
        return "—"
    return f"{currency} {value:,.2f}"


# --------------------------------------------------
# LOAD BACKEND DATA
# --------------------------------------------------

backend_health = api_get("/api/health")

cost_summary = api_get("/api/costs/summary")
monthly_data = api_get("/api/costs/analytics/monthly")
service_data = api_get("/api/costs/breakdown/service")
budgets_data = api_get("/api/budgets")
accounts_data = api_get("/api/cloud-accounts")
organizations_data = api_get("/api/organizations")
optimization_data = api_get("/api/optimization/recommendations")

services = get_list(service_data)
monthly_records = get_list(monthly_data)
budgets = get_list(budgets_data)
accounts = get_list(accounts_data)
organizations = get_list(organizations_data)

recommendations = (
    optimization_data.get("recommendations", [])
    if isinstance(optimization_data, dict)
    else []
)

total_spending = get_number(
    cost_summary,
    ["total_cost", "total_spending", "total_spent", "total"]
)

if total_spending is None:
    total_spending = get_number(
        cost_summary,
        ["total_cost", "total_spending", "total_spent", "total"]
    )

total_budget = sum(
    float(budget.get("amount", 0))
    for budget in budgets
    if isinstance(budget, dict)
)

currency = "USD"


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown('<p class="brand">☁ CloudFinOps</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="brand-sub">FINANCIAL INTELLIGENCE</p>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    page = st.radio(
        "MAIN MENU",
        [
            "Overview",
            "Organizations",
            "Cloud Accounts",
            "Cost Management",
            "Budget Management",
            "Cost Optimization"
        ],
        label_visibility="visible"
    )

    st.markdown("---")

    if backend_health:
        st.success("Backend Connected")
    else:
        st.error("Backend Offline")

    st.caption("CloudFinOps Platform")
    st.caption("Version 1.0.0")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<p class="main-title">Financial Overview</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Monitor cloud spending, budgets and optimization opportunities.</p>',
    unsafe_allow_html=True
)

st.markdown("---")


# --------------------------------------------------
# OVERVIEW PAGE
# --------------------------------------------------


if page == "Overview":

    st.header("CloudFinOps Overview")
    st.write("Multi-cloud cost monitoring and financial operations dashboard.")

    # Refresh latest account information
    overview_accounts = api_get("/api/cloud-accounts") or []
    overview_organizations = api_get("/api/organizations") or []
    overview_costs = api_get("/api/costs") or []
    overview_budgets = api_get("/api/budgets") or []

    active_accounts = [
        account for account in overview_accounts
        if account.get("is_active", False)
    ]

    inactive_accounts = [
        account for account in overview_accounts
        if not account.get("is_active", False)
    ]

    total_spending = sum(
        float(record.get("cost", 0))
        for record in overview_costs
    )

    total_budget = sum(
        float(budget.get("amount", 0))
        for budget in overview_budgets
    )

    # KPI CARDS
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Organizations",
        len(overview_organizations)
    )

    col2.metric(
        "Active Cloud Accounts",
        len(active_accounts)
    )

    col3.metric(
        "Inactive Cloud Accounts",
        len(inactive_accounts)
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Total Cloud Spending",
        f"${total_spending:,.2f}"
    )

    col5.metric(
        "Total Budget",
        f"${total_budget:,.2f}"
    )

    remaining_budget = total_budget - total_spending

    col6.metric(
        "Remaining Budget",
        f"${remaining_budget:,.2f}"
    )

    st.markdown("---")

    # ACCOUNT STATUS
    st.subheader("Cloud Account Status")

    if overview_accounts:
        account_status_df = pd.DataFrame([
            {
                "Account": account.get("display_name"),
                "Provider": account.get("provider", "").upper(),
                "Status": "Active" if account.get("is_active") else "Inactive"
            }
            for account in overview_accounts
        ])

        st.dataframe(
            account_status_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No cloud accounts available.")

    st.markdown("---")

    # MONTHLY SPENDING
    st.subheader("Monthly Cloud Spending")

    if monthly_records:
        monthly_df = pd.DataFrame(monthly_records)

        st.dataframe(
            monthly_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No monthly spending data available.")

    st.markdown("---")

    # SERVICE BREAKDOWN
    st.subheader("Service-wise Spending")

    if services:
        service_df = pd.DataFrame(services)

        st.dataframe(
            service_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No service spending data available.")

    st.markdown("---")

    # OPTIMIZATION RECOMMENDATIONS
    st.subheader("Cost Optimization Recommendations")

    if recommendations:
        st.dataframe(
            pd.DataFrame(recommendations),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No optimization recommendations available.")



# --------------------------------------------------
# ORGANIZATIONS
# --------------------------------------------------


elif page == "Organizations":

    st.header("Organizations")
    st.write("Create and manage organizations in CloudFinOps.")

    st.subheader("Create New Organization")

    with st.form("create_organization_form"):

        organization_name = st.text_input(
            "Organization Name",
            placeholder="Example: Acme Technologies"
        )

        submitted = st.form_submit_button(
            "Create Organization",
            use_container_width=True
        )

        if submitted:

            if not organization_name.strip():
                st.error("Please enter an organization name.")

            else:
                payload = {
                    "name": organization_name.strip()
                }

                try:
                    response = requests.post(
                        f"{API_URL}/api/organizations",
                        json=payload,
                        timeout=10
                    )

                    if response.status_code == 201:
                        st.success("Organization created successfully!")
                        st.json(response.json())
                        st.rerun()

                    else:
                        st.error(
                            f"Could not create organization: {response.text}"
                        )

                except requests.RequestException as error:
                    st.error(f"Backend connection error: {error}")

    st.markdown("---")

    st.subheader("Existing Organizations")

    current_organizations = api_get("/api/organizations")

    if current_organizations:

        st.dataframe(
            pd.DataFrame(current_organizations),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No organizations found.")

# --------------------------------------------------
# CLOUD ACCOUNTS
# --------------------------------------------------


elif page == "Cloud Accounts":

    st.header("Cloud Accounts")
    st.write("Connect and manage your cloud provider accounts.")

    # CREATE CLOUD ACCOUNT
    st.subheader("Add New Cloud Account")

    current_organizations = api_get("/api/organizations")

    if current_organizations:

        organization_options = {
            f"{org['name']} (ID: {org['id']})": org["id"]
            for org in current_organizations
        }

        with st.form("create_cloud_account_form"):

            selected_organization = st.selectbox(
                "Select Organization",
                options=list(organization_options.keys())
            )

            provider = st.selectbox(
                "Cloud Provider",
                ["aws", "azure", "gcp"]
            )

            account_identifier = st.text_input(
                "Account Identifier",
                placeholder="Example: 123456789012"
            )

            display_name = st.text_input(
                "Display Name",
                placeholder="Example: Production AWS"
            )

            submitted = st.form_submit_button(
                "Create Cloud Account",
                use_container_width=True
            )

            if submitted:

                if not account_identifier.strip():
                    st.error("Please enter an account identifier.")

                elif not display_name.strip():
                    st.error("Please enter a display name.")

                else:

                    payload = {
                        "organization_id": organization_options[
                            selected_organization
                        ],
                        "provider": provider,
                        "account_identifier": account_identifier.strip(),
                        "display_name": display_name.strip()
                    }

                    try:
                        response = requests.post(
                            f"{API_URL}/api/cloud-accounts",
                            json=payload,
                            timeout=10
                        )

                        if response.status_code == 201:
                            st.success("Cloud account created successfully!")
                            st.rerun()
                        else:
                            st.error(
                                f"Could not create account: {response.text}"
                            )

                    except requests.RequestException as error:
                        st.error(f"Backend connection error: {error}")

    else:
        st.warning("Create an organization before adding a cloud account.")

    st.markdown("---")

    # VIEW CLOUD ACCOUNTS
    st.subheader("Existing Cloud Accounts")

    current_accounts = api_get("/api/cloud-accounts")

    if current_accounts:

        st.dataframe(
            pd.DataFrame(current_accounts),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("---")

        # SELECT ACCOUNT
        st.subheader("Manage Cloud Account")

        account_options = {
            f"{account.get('display_name') or 'Unnamed'} (ID: {account['id']})": account
            for account in current_accounts
        }

        selected_account_label = st.selectbox(
            "Select an account to manage",
            options=list(account_options.keys())
        )

        selected_account = account_options[selected_account_label]

        # EDIT ACCOUNT
        st.subheader("Edit Account Details")

        organization_names = {
            org["id"]: f"{org['name']} (ID: {org['id']})"
            for org in current_organizations
        }

        organization_ids = list(organization_names.keys())

        current_org_index = organization_ids.index(
            selected_account["organization_id"]
        )

        with st.form("edit_cloud_account_form"):

            edit_organization = st.selectbox(
                "Organization",
                options=organization_ids,
                index=current_org_index,
                format_func=lambda org_id: organization_names[org_id]
            )

            edit_provider = st.selectbox(
                "Cloud Provider",
                ["aws", "azure", "gcp"],
                index=["aws", "azure", "gcp"].index(
                    selected_account["provider"]
                )
            )

            edit_identifier = st.text_input(
                "Account Identifier",
                value=selected_account["account_identifier"]
            )

            edit_display_name = st.text_input(
                "Display Name",
                value=selected_account.get("display_name") or ""
            )

            update_submitted = st.form_submit_button(
                "Save Changes",
                use_container_width=True
            )

            if update_submitted:

                if not edit_identifier.strip():
                    st.error("Account identifier cannot be empty.")

                else:

                    payload = {
                        "organization_id": edit_organization,
                        "provider": edit_provider,
                        "account_identifier": edit_identifier.strip(),
                        "display_name": edit_display_name.strip() or None
                    }

                    try:
                        response = requests.put(
                            f"{API_URL}/api/cloud-accounts/{selected_account['id']}",
                            json=payload,
                            timeout=10
                        )

                        if response.status_code == 200:
                            st.success("Cloud account updated successfully!")
                            st.rerun()
                        else:
                            st.error(
                                f"Could not update account: {response.text}"
                            )

                    except requests.RequestException as error:
                        st.error(f"Backend connection error: {error}")

        st.markdown("---")

        # ACTIVATE / DEACTIVATE ACCOUNT
        st.subheader("Account Status")

        if selected_account["is_active"]:

            st.success("This cloud account is ACTIVE.")

            if st.button(
                "Deactivate Account",
                use_container_width=True
            ):

                try:
                    response = requests.patch(
                        f"{API_URL}/api/cloud-accounts/{selected_account['id']}/status",
                        params={"is_active": "false"},
                        timeout=10
                    )

                    if response.status_code == 200:
                        st.success("Account deactivated successfully!")
                        st.rerun()
                    else:
                        st.error(
                            f"Could not deactivate account: {response.text}"
                        )

                except requests.RequestException as error:
                    st.error(f"Backend connection error: {error}")

        else:

            st.warning("This cloud account is INACTIVE.")

            if st.button(
                "Activate Account",
                use_container_width=True
            ):

                try:
                    response = requests.patch(
                        f"{API_URL}/api/cloud-accounts/{selected_account['id']}/status",
                        params={"is_active": "true"},
                        timeout=10
                    )

                    if response.status_code == 200:
                        st.success("Account activated successfully!")
                        st.rerun()
                    else:
                        st.error(
                            f"Could not activate account: {response.text}"
                        )

                except requests.RequestException as error:
                    st.error(f"Backend connection error: {error}")

    else:
        st.info("No cloud accounts found.")

# --------------------------------------------------
# COST MANAGEMENT
# --------------------------------------------------

elif page == "Cost Management":

    st.header("Cost Management")
    st.write("Create and monitor your cloud spending records.")

    st.subheader("Add New Cost Record")

    with st.form("create_cost_form"):

        account_id = st.number_input(
            "Cloud Account ID",
            min_value=1,
            value=1,
            step=1
        )

        service_name = st.text_input(
            "Service Name",
            placeholder="Example: EC2, S3, RDS"
        )

        region = st.text_input(
            "Region",
            placeholder="Example: us-east-1"
        )

        cost = st.number_input(
            "Cost",
            min_value=0.0,
            value=100.0,
            step=10.0
        )

        currency = st.selectbox(
            "Currency",
            ["USD", "INR", "EUR", "GBP"]
        )

        usage_date = st.date_input(
            "Usage Date",
            value=date.today()
        )

        submitted = st.form_submit_button(
            "Save Cost Record",
            use_container_width=True
        )

        if submitted:
            if not service_name.strip():
                st.error("Please enter a service name.")
            else:
                payload = {
                    "cloud_account_id": int(account_id),
                    "service_name": service_name.strip(),
                    "region": region.strip() or None,
                    "cost": cost,
                    "currency": currency,
                    "usage_date": usage_date.isoformat()
                }

                try:
                    response = requests.post(
                        f"{API_URL}/api/costs",
                        json=payload,
                        timeout=10
                    )

                    if response.status_code == 201:
                        st.success("Cost record created successfully!")
                        st.json(response.json())
                        st.rerun()
                    else:
                        st.error(
                            f"Could not create cost record: {response.text}"
                        )

                except requests.RequestException as error:
                    st.error(f"Backend connection error: {error}")

    st.markdown("---")
    st.subheader("Service Spending")

    if services:
        st.dataframe(
            pd.DataFrame(services),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No service spending data available.")

    st.subheader("Monthly Analytics")

    if monthly_records:
        st.dataframe(
            pd.DataFrame(monthly_records),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No monthly analytics available.")

    st.markdown("---")
    
    # INDIVIDUAL COST RECORDS AND CSV EXPORT

    st.subheader("Individual Cost Records")

    cost_records = api_get("/api/costs")

    if cost_records:

        cost_df = pd.DataFrame(cost_records)

        st.dataframe(
            cost_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = cost_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Cost Records as CSV",
            data=csv_data,
            file_name="cloudfinops_cost_records.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.info("No individual cost records available.")

# --------------------------------------------------
# BUDGET MANAGEMENT
# --------------------------------------------------

# BUDGET MANAGEMENT
# --------------------------------------------------
elif page == "Budget Management":

    st.header("Budget Management")
    st.write("Create and monitor your cloud spending budgets.")

    st.subheader("Create New Budget")

    with st.form("create_budget_form"):

        account_id = st.number_input(
            "Cloud Account ID",
            min_value=1,
            value=1,
            step=1
        )

        budget_name = st.text_input(
            "Budget Name",
            value="AWS Monthly Budget"
        )

        amount = st.number_input(
            "Budget Amount (USD)",
            min_value=0.01,
            value=1000.0,
            step=100.0
        )

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=date(2026, 12, 1)
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=date(2026, 12, 31)
            )

        submitted = st.form_submit_button(
            "Create Budget",
            use_container_width=True
        )

        if submitted:

            if not budget_name.strip():
                st.error("Please enter a budget name.")

            elif end_date < start_date:
                st.error("End date cannot be before start date.")

            else:
                payload = {
                    "cloud_account_id": int(account_id),
                    "name": budget_name,
                    "amount": amount,
                    "currency": "USD",
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                }

                try:
                    response = requests.post(
                        f"{API_URL}/api/budgets",
                        json=payload,
                        timeout=10
                    )

                    if response.status_code == 201:
                        st.success("Budget created successfully!")
                        st.json(response.json())
                        st.rerun()

                    else:
                        st.error(
                            f"Could not create budget: {response.text}"
                        )

                except requests.RequestException as error:
                    st.error(f"Backend connection error: {error}")

    st.markdown("---")

    st.subheader("Existing Budgets")

    current_budgets = api_get("/api/budgets")

    if current_budgets:
        st.dataframe(
            pd.DataFrame(current_budgets),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No budgets found.")

    st.markdown("---")
    st.subheader("Live Budget Usage")

    if current_budgets:
        for budget in current_budgets:

            budget_id = budget["id"]

            usage = api_get(
                f"/api/budgets/{budget_id}/usage"
            )

            if usage:
                st.markdown(f"### {usage['budget_name']}")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Total Budget",
                    money(
                        float(usage["budget_amount"]),
                        usage["currency"]
                    )
                )

                col2.metric(
                    "Total Spent",
                    money(
                        float(usage["total_spent"]),
                        usage["currency"]
                    )
                )

                col3.metric(
                    "Remaining",
                    money(
                        float(usage["remaining"]),
                        usage["currency"]
                    )
                )

                percentage = float(
                    usage["percentage_used"]
                )

                st.write(
                    f"Budget Utilization: {percentage:.2f}%"
                )

                st.progress(
                    min(max(percentage / 100, 0.0), 1.0)
                )

                status = usage["status"]

                if status == "healthy":
                    st.success("Budget status: Healthy")
                elif status == "warning":
                    st.warning("Budget status: Warning")
                else:
                    st.error("Budget status: Exceeded")

                st.markdown("---")

# --------------------------------------------------
# COST OPTIMIZATION
# --------------------------------------------------

elif page == "Cost Optimization":

    st.header("Cost Optimization")

    if recommendations:
        st.subheader("Optimization Recommendations")

        for item in recommendations:
            with st.container(border=True):
                st.subheader(item.get("service_name", "Cloud Service"))
                st.write(item.get("recommendation", "Review resource utilization."))

                col1, col2 = st.columns(2)

                col1.metric(
                    "Current Cost",
                    money(
                        float(item.get("current_cost", 0)),
                        item.get("currency", "USD")
                    )
                )

                col2.metric(
                    "Estimated Savings",
                    money(
                        float(item.get("estimated_savings", 0)),
                        item.get("currency", "USD")
                    )
                )

                st.caption(
                    f"Priority: {item.get('priority', 'medium').upper()}"
                )
                st.caption(item.get("note", ""))

    else:
        st.info("No optimization recommendations available.")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.caption(
    f"CloudFinOps | Financial Intelligence Platform | {date.today()}"
)

