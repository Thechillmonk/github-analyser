import plotly.graph_objects as go
import reflex as rx

from github_analyser.components import (
    empty_box,
    error_box,
    loading_box,
    page_frame,
    pill,
    section_header,
    score_bar,
    stat_card,
    user_card,
)
from github_analyser.state import AppState

FACTOR_KEYS = ["repository_quality", "activity", "stars", "followers", "consistency"]
FACTOR_LABELS = ["Repo Quality", "Activity", "Stars", "Followers", "Consistency"]


class ProfilePageState(AppState):
    @rx.var
    def profile_radar_fig(self) -> go.Figure:
        score = self.profile_data.developer_score
        values = [getattr(score, key) or 0 for key in FACTOR_KEYS]
        fig = go.Figure(go.Scatterpolar(r=values, theta=FACTOR_LABELS, fill="toself", line_color="#f59e0b"))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 30])),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af"),
            margin=dict(l=40, r=40, t=20, b=20),
        )
        return fig


@rx.page(route="/profile", title="Profile Analysis")
def profile_page() -> rx.Component:
    state = ProfilePageState
    data = state.profile_data
    score = data.developer_score
    profile = data.profile
    return page_frame(
        section_header("Profile Analysis"),
        rx.hstack(
            rx.input(placeholder="GitHub username", on_change=state.set_profile_user, width="280px"),
            rx.button("Analyze", on_click=state.load_profile, color_scheme="amber"),
            spacing="3",
        ),
        rx.cond(state.error != "", error_box(state.error)),
        rx.cond(
            state.loading,
            loading_box(),
            rx.cond(
                data.repositories == [],
                empty_box("No analysis yet — enter a username and hit Analyze."),
                rx.vstack(
                    user_card(
                        profile.avatar_url,
                        profile.name or profile.login,
                        profile.login,
                        profile.bio,
                        profile.followers,
                        profile.following,
                        profile.public_repos,
                    ),
                    rx.grid(
                        stat_card("Total Score", score.total_score, "out of " + str(score.max_score)),
                        stat_card("Repositories", len(data.repositories)),
                        stat_card("Languages", len(data.technologies)),
                        columns="3",
                        spacing="3",
                        width="100%",
                    ),
                    rx.grid(
                        rx.card(
                            rx.vstack(
                                section_header("Score Breakdown"),
                                score_bar("Repository Quality", score.repository_quality, 30, score.repository_quality_detail),
                                score_bar("Activity", score.activity, 20, score.activity_detail),
                                score_bar("Stars", score.stars, 20, score.stars_detail),
                                score_bar("Followers", score.followers, 15, score.followers_detail),
                                score_bar("Consistency", score.consistency, 15, score.consistency_detail),
                                spacing="3",
                                width="100%",
                            ),
                            width="100%",
                        ),
                        rx.card(
                            rx.vstack(
                                section_header("Score Radar"),
                                rx.plotly(data=state.profile_radar_fig, width="100%", height=330),
                                width="100%",
                            ),
                            width="100%",
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Technology Stack"),
                            rx.flex(
                                *[pill(str(lang) + " · " + str(count)) for lang, count in data.technologies.items()],
                                wrap="wrap",
                                gap="0.5rem",
                            ),
                            align="start",
                            width="100%",
                        ),
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Repository Quality Scores"),
                            *[
                                score_bar(
                                    repo.name,
                                    repo.quality_score,
                                    100,
                                    str(repo.stars) + " stars · " + str(repo.forks) + " forks · " + (repo.language or "unknown"),
                                )
                                for repo in data.repositories
                            ],
                            spacing="2",
                            width="100%",
                        ),
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
        ),
    )