"""
CEACO - Carbon- & Embodied-Aware Compute Orchestrator
Streamlit Frontend Dashboard
"""
import requests
import streamlit as st

API_BASE = "http://localhost:8000"

st.set_page_config(
    page_title="CEACO | Carbon-Aware Compute",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .ceaco-title { font-size: 2.2rem; font-weight: 700; color: #22c55e; margin-bottom: 0.2rem; }
    .ceaco-subtitle { color: #64748b; font-size: 0.95rem; margin-bottom: 1.5rem; }
    .savings-badge { background: #22c55e22; border: 1px solid #22c55e; border-radius: 6px; padding: 0.4rem 0.8rem; color: #22c55e; font-weight: 600; }
    .explanation-box { background: #1e293b; border-left: 4px solid #22c55e; padding: 0.6rem 1rem; margin: 0.4rem 0; border-radius: 0 6px 6px 0; font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)


def fetch_api(endpoint, method="GET", json_data=None):
    """Call CEACO API."""
    url = f"{API_BASE}{endpoint}"
    try:
        if method == "GET":
            r = requests.get(url, timeout=5)
        else:
            r = requests.post(url, json=json_data or {}, timeout=30)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        return None
    except Exception as e:
        st.error(f"API error: {e}")
        return None


def main():
    st.markdown('<p class="ceaco-title">CEACO</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="ceaco-subtitle">Carbon- & Embodied-Aware Compute Orchestrator | '
        'Schedule jobs when the grid is greenest</p>',
        unsafe_allow_html=True,
    )

    # Check API connection
    devices = fetch_api("/devices")
    if devices is None:
        st.error(
            "**API not running.** Start it with `./run_api.sh` or `./run_all.sh`"
        )
        st.stop()

    # Sidebar
    with st.sidebar:
        st.header("🌐 API Status")
        st.success("Connected to CEACO API")
        st.divider()
        st.header("Quick Actions")
        run_baseline = st.button("▶ Run Baseline Scheduler", use_container_width=True)
        run_optimized = st.button("🌱 Run Carbon-Aware Scheduler", use_container_width=True)
        st.divider()
        st.header("API Docs")
        st.markdown("[Open /docs](http://localhost:8000/docs)")

    # Top metrics row
    jobs = fetch_api("/jobs")
    grid = fetch_api("/grid_carbon")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Devices", len(devices) if devices else 0)
    with col2:
        st.metric("Jobs", len(jobs) if jobs else 0)
    with col3:
        results = fetch_api("/results")
        if results:
            st.metric("Total Carbon (kg CO₂)", f"{results.get('total_carbon_kg', 0):.2f}")
        else:
            st.metric("Total Carbon (kg CO₂)", "—")
    with col4:
        if results and results.get("baseline_total_kg"):
            base = results["baseline_total_kg"]
            opt = results["total_carbon_kg"]
            pct = ((base - opt) / base * 100) if base > 0 else 0
            st.metric("Carbon Savings", f"{pct:.1f}%")
        else:
            st.metric("Carbon Savings", "—")

    # Run schedulers on button click
    rerun = getattr(st, "rerun", st.experimental_rerun)
    if run_baseline:
        with st.spinner("Running baseline scheduler..."):
            fetch_api("/schedule/baseline", method="POST")
        rerun()
    if run_optimized:
        with st.spinner("Running carbon-aware scheduler..."):
            fetch_api("/schedule/optimized", method="POST")
        rerun()

    st.divider()

    # Two columns: Grid Carbon Chart | Data Tables
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("📊 Grid Carbon Intensity (24h)")
        if grid:
            try:
                import pandas as pd
                df = pd.DataFrame(grid)
                st.line_chart(df.set_index("hour")["carbon_intensity"])
            except Exception:
                st.table(grid)
        else:
            st.info("No grid data")

    with col_right:
        st.subheader("🖥️ Devices")
        if devices:
            for d in devices:
                with st.expander(f"**{d['name']}** (`{d['id']}`)"):
                    st.write(f"Performance: {d['performance_score']} | Power: {d['power_kw']} kW")
                    st.write(f"Embodied carbon: {d['embodied_carbon_kg']} kg | Lifetime jobs: {d['expected_lifetime_jobs']}")
        else:
            st.info("No devices")

    st.divider()

    # Schedule Results
    st.subheader("📅 Schedule Results")
    results = fetch_api("/results")

    if results and results.get("schedule"):
        schedule = results["schedule"]
        total = results.get("total_carbon_kg", 0)
        baseline_kg = results.get("baseline_total_kg")

        st.markdown(f"**Total: {total:.2f} kg CO₂**")
        if baseline_kg:
            savings = ((baseline_kg - total) / baseline_kg * 100) if baseline_kg > 0 else 0
            st.markdown(f'<span class="savings-badge">Savings: {savings:.1f}% vs baseline</span>', unsafe_allow_html=True)

        for s in schedule:
            job = s["job"]
            with st.expander(f"**{job['id']}** → {s['device_id']} @ hour {s['start_time']} | {s['total_carbon_kg']:.2f} kg CO₂"):
                st.markdown(f'<div class="explanation-box">{s["explanation"]}</div>', unsafe_allow_html=True)
    else:
        st.info("Run a scheduler (Baseline or Carbon-Aware) from the sidebar to see results.")

    st.divider()
    st.caption("CEACO — Carbon-aware compute orchestration")


if __name__ == "__main__":
    main()
