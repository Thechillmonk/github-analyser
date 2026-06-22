import streamlit as st
import requests
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="GitHub Developer Analytics", layout="wide")

st.title("GitHub Developer Analytics Platform")

API_BASE_URL = "http://localhost:8000/api"

tab1, tab2, tab3 = st.tabs(["Profile Analysis", "Repository Analytics", "Developer Comparison"])

with tab1:
    st.header("Profile Analysis")
    username = st.text_input("Enter GitHub Username", key="profile_username")
    
    if st.button("Analyze Profile", key="analyze_profile"):
        if username:
            with st.spinner("Fetching data..."):
                try:
                    response = requests.get(f"{API_BASE_URL}/profile/{username}")
                    if response.status_code == 200:
                        data = response.json()
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Developer Score", data["developer_score"]["total_score"])
                        with col2:
                            st.metric("Followers", data["profile"].get("followers", 0))
                        with col3:
                            st.metric("Public Repos", data["profile"].get("public_repos", 0))
                        with col4:
                            st.metric("Following", data["profile"].get("following", 0))
                        
                        st.subheader("Technology Stack")
                        if data["technologies"]:
                            tech_df = {"Language": list(data["technologies"].keys()), 
                                      "Count": list(data["technologies"].values())}
                            fig = px.pie(tech_df, values="Count", names="Language", 
                                        title="Language Distribution")
                            st.plotly_chart(fig)
                        
                        st.subheader("Repository Quality Scores")
                        if data["repositories"]:
                            repo_names = [r["name"] for r in data["repositories"]]
                            quality_scores = [analytics_service.calculate_repository_quality(
                                r.get("stars", 0), r.get("forks", 0), 
                                r.get("commits_count", 0), r.get("contributors_count", 0)
                            ) for r in data["repositories"]]
                            
                            fig = px.bar(x=repo_names, y=quality_scores, 
                                        title="Repository Quality Scores")
                            st.plotly_chart(fig)
                    else:
                        st.error("Error fetching profile data")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

with tab2:
    st.header("Repository Analytics")
    repo_username = st.text_input("Enter GitHub Username", key="repo_username")
    
    if st.button("Analyze Repositories", key="analyze_repos"):
        if repo_username:
            with st.spinner("Fetching repository data..."):
                try:
                    response = requests.get(f"{API_BASE_URL}/repositories/{repo_username}")
                    if response.status_code == 200:
                        data = response.json()
                        
                        if data["repositories"]:
                            repo_df = {
                                "Repository": [r["name"] for r in data["repositories"]],
                                "Stars": [r["stars"] for r in data["repositories"]],
                                "Forks": [r["forks"] for r in data["repositories"]],
                                "Quality Score": [r["quality_score"] for r in data["repositories"]]
                            }
                            
                            fig = go.Figure(data=[
                                go.Bar(name="Stars", x=repo_df["Repository"], y=repo_df["Stars"]),
                                go.Bar(name="Forks", x=repo_df["Repository"], y=repo_df["Forks"])
                            ])
                            fig.update_layout(barmode="group", title="Repository Metrics")
                            st.plotly_chart(fig)
                            
                            st.dataframe(repo_df)
                    else:
                        st.error("Error fetching repository data")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

with tab3:
    st.header("Developer Comparison")
    col1, col2 = st.columns(2)
    with col1:
        user1 = st.text_input("Developer 1", key="compare_user1")
    with col2:
        user2 = st.text_input("Developer 2", key="compare_user2")
    
    if st.button("Compare Developers", key="compare_devs"):
        if user1 and user2:
            with st.spinner("Comparing developers..."):
                try:
                    response = requests.get(f"{API_BASE_URL}/compare/{user1}/{user2}")
                    if response.status_code == 200:
                        data = response.json()
                        
                        st.subheader("Score Comparison")
                        categories = ['Repository Quality', 'Activity', 'Stars', 'Followers', 'Consistency']
                        
                        fig = go.Figure()
                        fig.add_trace(go.Scatterpolar(
                            r=[data["user1"]["score"][k.lower().replace(" ", "_")] for k in categories],
                            theta=categories,
                            fill='toself',
                            name=data["user1"]["username"]
                        ))
                        fig.add_trace(go.Scatterpolar(
                            r=[data["user2"]["score"][k.lower().replace(" ", "_")] for k in categories],
                            theta=categories,
                            fill='toself',
                            name=data["user2"]["username"]
                        ))
                        fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 30])))
                        st.plotly_chart(fig)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric(f"{user1} Score", data["user1"]["score"]["total_score"])
                        with col2:
                            st.metric(f"{user2} Score", data["user2"]["score"]["total_score"])
                    else:
                        st.error("Error comparing developers")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
