import streamlit as st
import httpx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import List, Dict
import asyncio
import os

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
st.set_page_config(
    page_title="Smoke Test Dashboard",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .success-badge {
        background-color: #10b981;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-weight: 600;
    }
    .failed-badge {
        background-color: #ef4444;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-weight: 600;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


# API Client Functions
async def api_get(endpoint: str):
    """Make GET request to API"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(f"{API_BASE_URL}{endpoint}")
        response.raise_for_status()
        return response.json()


async def api_post(endpoint: str, data: dict):
    """Make POST request to API"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(f"{API_BASE_URL}{endpoint}", json=data)
        response.raise_for_status()
        return response.json()


async def api_delete(endpoint: str):
    """Make DELETE request to API"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.delete(f"{API_BASE_URL}{endpoint}")
        response.raise_for_status()
        return True


def sync_api_call(coroutine):
    """Helper to run async functions in sync context"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coroutine)


# Page Functions
def show_home():
    """Home page - Dashboard overview"""
    st.markdown('<h1 class="main-header">🧪 Smoke Test Dashboard</h1>', unsafe_allow_html=True)
    
    try:
        # Get latest status for all sites
        latest_status = sync_api_call(api_get("/api/tests/latest-status"))
        
        if not latest_status:
            st.info("ℹ️ No sites configured yet. Add your first site to get started!")
            return
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        total_sites = len(latest_status)
        passed_sites = sum(1 for s in latest_status if s.get('last_test') and s['last_test']['status'] == 'success')
        failed_sites = sum(1 for s in latest_status if s.get('last_test') and s['last_test']['status'] == 'failed')
        never_tested = sum(1 for s in latest_status if not s.get('last_test'))
        
        with col1:
            st.metric("Total Sites", total_sites)
        with col2:
            st.metric("✅ Passing", passed_sites)
        with col3:
            st.metric("❌ Failing", failed_sites)
        with col4:
            st.metric("⏸️ Not Tested", never_tested)
        
        st.divider()
        
        # Sites table
        st.subheader("📊 Site Status Overview")
        
        for site in latest_status:
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 1])
                
                with col1:
                    st.write(f"**{site['site_name']}**")
                    st.caption(site['base_url'])
                
                with col2:
                    if site.get('last_test'):
                        test = site['last_test']
                        time_ago = datetime.fromisoformat(test['executed_at'].replace('Z', '+00:00'))
                        st.caption(f"Last tested: {time_ago.strftime('%Y-%m-%d %H:%M')}")
                    else:
                        st.caption("Never tested")
                
                with col3:
                    if site.get('last_test'):
                        test = site['last_test']
                        if test['status'] == 'success':
                            st.markdown('<span class="success-badge">✅ PASS</span>', unsafe_allow_html=True)
                        else:
                            st.markdown('<span class="failed-badge">❌ FAIL</span>', unsafe_allow_html=True)
                    else:
                        st.write("—")
                
                with col4:
                    if site.get('last_test'):
                        test = site['last_test']
                        st.write(f"{test.get('completed_steps', 0)}/{test.get('total_steps', 0)}")
                    else:
                        st.write("—")
                
                with col5:
                    if st.button("▶️ Run", key=f"run_{site['site_id']}"):
                        with st.spinner("Running test..."):
                            try:
                                result = sync_api_call(api_post(f"/api/tests/run/{site['site_id']}", {}))
                                if result['status'] == 'success':
                                    st.success(f"✅ Test passed!")
                                else:
                                    st.error(f"❌ Test failed: {result.get('error', 'Unknown error')}")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                
                st.divider()
        
        # Quick actions
        st.subheader("⚡ Quick Actions")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Run All Tests", use_container_width=True):
                with st.spinner("Running all tests..."):
                    try:
                        result = sync_api_call(api_post("/api/tests/run-all", {}))
                        st.success(f"✅ {result['message']}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
        
        with col2:
            if st.button("🔃 Refresh Dashboard", use_container_width=True):
                st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error loading dashboard: {str(e)}")


def show_sites():
    """Sites management page"""
    st.markdown('<h1 class="main-header">🌐 Site Management</h1>', unsafe_allow_html=True)
    
    # Add new site
    with st.expander("➕ Add New Site", expanded=False):
        with st.form("add_site_form"):
            site_name = st.text_input("Site Name*", placeholder="My E-commerce Site")
            base_url = st.text_input("Base URL*", placeholder="https://example.com")
            is_active = st.checkbox("Active", value=True)
            
            submitted = st.form_submit_button("Create Site")
            
            if submitted:
                if not site_name or not base_url:
                    st.error("Please fill all required fields")
                else:
                    try:
                        data = {
                            "site_name": site_name,
                            "base_url": base_url,
                            "is_active": is_active
                        }
                        sync_api_call(api_post("/api/sites/", data))
                        st.success(f"✅ Site '{site_name}' created successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error creating site: {str(e)}")
    
    st.divider()
    
    # List existing sites
    try:
        sites = sync_api_call(api_get("/api/sites/"))
        
        if not sites:
            st.info("ℹ️ No sites found. Add your first site above!")
            return
        
        st.subheader(f"📋 Existing Sites ({len(sites)})")
        
        for site in sites:
            with st.expander(f"{'🟢' if site['is_active'] else '🔴'} {site['site_name']}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**URL:** {site['base_url']}")
                    st.write(f"**Status:** {'Active' if site['is_active'] else 'Inactive'}")
                    st.write(f"**Created:** {datetime.fromisoformat(site['created_at'].replace('Z', '+00:00')).strftime('%Y-%m-%d %H:%M')}")
                
                with col2:
                    if st.button("🗑️ Delete", key=f"delete_{site['id']}"):
                        try:
                            sync_api_call(api_delete(f"/api/sites/{site['id']}"))
                            st.success("✅ Site deleted!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
    
    except Exception as e:
        st.error(f"❌ Error loading sites: {str(e)}")


def show_scenarios():
    """Test scenarios management page"""
    st.markdown('<h1 class="main-header">📝 Test Scenarios</h1>', unsafe_allow_html=True)
    
    try:
        # Get all sites
        sites = sync_api_call(api_get("/api/sites/?is_active=true"))
        
        if not sites:
            st.warning("⚠️ No active sites found. Please add a site first.")
            return
        
        # Site selector
        site_names = {s['site_name']: s['id'] for s in sites}
        selected_site_name = st.selectbox("Select Site", options=list(site_names.keys()))
        selected_site_id = site_names[selected_site_name]
        
        st.divider()
        
        # Add scenario
        with st.expander("➕ Add New Scenario", expanded=False):
            with st.form("add_scenario_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    step_name = st.text_input("Step Name*", placeholder="Click login button")
                    action_type = st.selectbox("Action Type*", [
                        "navigate", "click", "fill", "wait",
                        "check_text", "check_element", "screenshot"
                    ])
                    step_order = st.number_input("Step Order*", min_value=1, value=1)
                
                with col2:
                    selector = st.text_input("Selector (CSS/XPath)", placeholder="#login-btn")
                    value = st.text_input("Value", placeholder="Optional value")
                    timeout = st.number_input("Timeout (ms)", min_value=1000, max_value=120000, value=30000, step=1000)
                
                submitted = st.form_submit_button("Add Scenario")
                
                if submitted:
                    if not step_name or not action_type:
                        st.error("Please fill required fields")
                    else:
                        try:
                            data = {
                                "site_id": selected_site_id,
                                "step_name": step_name,
                                "action_type": action_type,
                                "selector": selector if selector else None,
                                "value": value if value else None,
                                "step_order": step_order,
                                "timeout": timeout,
                                "is_active": True
                            }
                            sync_api_call(api_post("/api/scenarios/", data))
                            st.success("✅ Scenario added!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
        
        st.divider()
        
        # List scenarios
        scenarios = sync_api_call(api_get(f"/api/scenarios/site/{selected_site_id}"))
        
        if not scenarios:
            st.info("ℹ️ No scenarios for this site yet. Add one above!")
            return
        
        st.subheader(f"📋 Scenarios for {selected_site_name} ({len(scenarios)})")
        
        # Display as table
        df_data = []
        for s in scenarios:
            df_data.append({
                "Order": s['step_order'],
                "Step": s['step_name'],
                "Action": s['action_type'],
                "Selector": s.get('selector', '—')[:50],
                "Active": "✅" if s['is_active'] else "❌",
                "ID": s['id']
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df[['Order', 'Step', 'Action', 'Selector', 'Active']], use_container_width=True)
        
        # Delete scenarios
        st.subheader("🗑️ Manage Scenarios")
        scenario_to_delete = st.selectbox(
            "Select scenario to delete",
            options=[f"{s['step_order']}. {s['step_name']}" for s in scenarios],
            key="delete_scenario_select"
        )
        
        if st.button("Delete Selected Scenario", type="primary"):
            selected_idx = [f"{s['step_order']}. {s['step_name']}" for s in scenarios].index(scenario_to_delete)
            scenario_id = scenarios[selected_idx]['id']
            
            try:
                sync_api_call(api_delete(f"/api/scenarios/{scenario_id}"))
                st.success("✅ Scenario deleted!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")


def show_reports():
    """Test reports and analytics page"""
    st.markdown('<h1 class="main-header">📊 Test Reports</h1>', unsafe_allow_html=True)
    
    try:
        # Date filter
        col1, col2 = st.columns(2)
        with col1:
            days_back = st.selectbox("Show data for last:", [1, 7, 30, 90], index=1, format_func=lambda x: f"{x} days")
        
        # Get test runs
        runs = sync_api_call(api_get(f"/api/tests/runs?limit=500"))
        
        if not runs:
            st.info("ℹ️ No test runs yet. Run your first test!")
            return
        
        # Convert to DataFrame
        df = pd.DataFrame(runs)
        df['executed_at'] = pd.to_datetime(df['executed_at'])
        
        # Filter by date
        cutoff_date = datetime.now() - timedelta(days=days_back)
        df = df[df['executed_at'] >= cutoff_date]
        
        # Summary metrics
        st.subheader("📈 Summary")
        col1, col2, col3, col4 = st.columns(4)
        
        total_runs = len(df)
        success_rate = (df['status'] == 'success').sum() / total_runs * 100 if total_runs > 0 else 0
        avg_duration = df['duration_seconds'].mean() if 'duration_seconds' in df else 0
        total_failures = (df['status'] == 'failed').sum()
        
        with col1:
            st.metric("Total Runs", total_runs)
        with col2:
            st.metric("Success Rate", f"{success_rate:.1f}%")
        with col3:
            st.metric("Avg Duration", f"{avg_duration:.2f}s")
        with col4:
            st.metric("Failures", total_failures)
        
        st.divider()
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Test Results Distribution")
            status_counts = df['status'].value_counts()
            fig = px.pie(
                values=status_counts.values,
                names=status_counts.index,
                color=status_counts.index,
                color_discrete_map={'success': '#10b981', 'failed': '#ef4444', 'partial': '#f59e0b'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Tests Over Time")
            daily_counts = df.groupby(df['executed_at'].dt.date).size().reset_index()
            daily_counts.columns = ['date', 'count']
            fig = px.line(daily_counts, x='date', y='count', markers=True)
            fig.update_layout(xaxis_title="Date", yaxis_title="Number of Tests")
            st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        
        # Recent failures
        st.subheader("❌ Recent Failures")
        failed_runs = df[df['status'] == 'failed'].head(10)
        
        if len(failed_runs) == 0:
            st.success("🎉 No recent failures!")
        else:
            for _, run in failed_runs.iterrows():
                with st.expander(f"{run['executed_at'].strftime('%Y-%m-%d %H:%M')} - Failed at: {run.get('failed_step', 'Unknown')}"):
                    st.write(f"**Error:** {run.get('error_message', 'No details')}")
                    if run.get('screenshot_url'):
                        st.write(f"[View Screenshot]({run['screenshot_url']})")
    
    except Exception as e:
        st.error(f"❌ Error loading reports: {str(e)}")


def show_run_test():
    """Manual test execution page"""
    st.markdown('<h1 class="main-header">▶️ Run Test</h1>', unsafe_allow_html=True)
    
    try:
        sites = sync_api_call(api_get("/api/sites/?is_active=true"))
        
        if not sites:
            st.warning("⚠️ No active sites found.")
            return
        
        site_names = {s['site_name']: s['id'] for s in sites}
        selected_site_name = st.selectbox("Select Site to Test", options=list(site_names.keys()))
        selected_site_id = site_names[selected_site_name]
        
        # Show scenarios
        scenarios = sync_api_call(api_get(f"/api/scenarios/site/{selected_site_id}"))
        
        if not scenarios:
            st.warning("⚠️ No scenarios configured for this site.")
            return
        
        st.subheader("Test Steps")
        for s in sorted(scenarios, key=lambda x: x['step_order']):
            st.write(f"{s['step_order']}. **{s['step_name']}** ({s['action_type']})")
        
        st.divider()
        
        if st.button("▶️ Run Test Now", type="primary", use_container_width=True):
            with st.spinner("🔄 Running test... This may take a minute..."):
                try:
                    result = sync_api_call(api_post(f"/api/tests/run/{selected_site_id}", {}))
                    
                    if result['status'] == 'success':
                        st.success("✅ Test Passed!")
                        st.balloons()
                    else:
                        st.error("❌ Test Failed!")
                    
                    # Show results
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Status", result['status'].upper())
                    with col2:
                        st.metric("Steps Completed", f"{result['completed_steps']}/{result['total_steps']}")
                    with col3:
                        st.metric("Duration", f"{result['duration']:.2f}s")
                    
                    if result.get('failed_at'):
                        st.error(f"**Failed at:** {result['failed_at']}")
                        st.error(f"**Error:** {result.get('error', 'Unknown')}")
                    
                    if result.get('screenshot_url'):
                        st.image(result['screenshot_url'], caption="Screenshot at failure")
                
                except Exception as e:
                    st.error(f"❌ Test execution failed: {str(e)}")
    
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")


# Main App
def main():
    # Sidebar navigation
    st.sidebar.title("🧪 Smoke Test")
    st.sidebar.markdown("---")
    
    page = st.sidebar.radio(
        "Navigation",
        ["🏠 Dashboard", "🌐 Sites", "📝 Scenarios", "▶️ Run Test", "📊 Reports"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.caption("v1.0.0 | Smoke Test Automation")
    
    # Route to pages
    if page == "🏠 Dashboard":
        show_home()
    elif page == "🌐 Sites":
        show_sites()
    elif page == "📝 Scenarios":
        show_scenarios()
    elif page == "▶️ Run Test":
        show_run_test()
    elif page == "📊 Reports":
        show_reports()


if __name__ == "__main__":
    main()
