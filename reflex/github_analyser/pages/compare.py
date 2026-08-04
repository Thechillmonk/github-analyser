import plotly.graph_objects as go
import reflex as rx

from github_analyser.components import (
    empty_box,
    error_box,
    head_to_head_rows,
    loading_box,
    page_frame,
    section_header,
    user_card,
)
from github_analyser.state import AppState

FACTOR_KEYS = ["repository_quality", "activity", "stars", "followers", "consistency"]
FACTOR_LABELS = ["Repo Quality", "Activity", "Stars", "Followers", "Consistency"]


class ComparePageState(AppState):
    @rx.var
    def compare_radar_fig(self) -> go.Figure:
        fig = go.Figure()
        for label, score, color in [
            ("User 1", self.compare_data.user1.score, "#f59e0b"),
            ("User 2", self.compare_data.user2.score, "#6366f1"),
        ]:
            values = [getattr(score, key) or 0 for key in FACTOR_KEYS]
            fig.add_trace(go.Scatterpolar(r=values, theta=FACTOR_LABELS, fill="toself", name=label, line_color=color))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 30])),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af"),
            margin=dict(l=40, r=40, t=30, b=20),
        )
        return fig


@rx.page(route="/compare", title="Developer Comparison")
def compare_page() -> rx.Component:
    state = ComparePageState
    data = state.compare_data
    return page_frame(
        section_header("Developer Comparison"),
        rx.hstack(
            rx.input(placeholder="Developer I", on_change=state.set_compare_user1, width="220px"),
            rx.text("vs", color=rx.color("gray", 10), margin_x="0.2rem"),
            rx.input(placeholder="Developer II", on_change=state.set_compare_user2, width="220px"),
            rx.button("Compare", on_click=state.load_compare, color_scheme="amber"),
            spacing="3",
        ),
        rx.cond(state.error != "", error_box(state.error)),
        rx.cond(
            state.loading,
            loading_box(),
            rx.cond(
                data.user1.username == "",
                empty_box("Enter two usernames to compare developers."),
                rx.vstack(
                    rx.grid(
                        user_card(
                            data.user1.profile.avatar_url,
                            data.user1.profile.name or data.user1.username,
                            data.user1.username,
                            data.user1.profile.bio,
                            data.user1.profile.followers,
                            data.user1.profile.following,
                            data.user1.profile.public_repos,
                        ),
                        user_card(
                            data.user2.profile.avatar_url,
                            data.user2.profile.name or data.user2.username,
                            data.user2.username,
                            data.user2.profile.bio,
                            data.user2.profile.followers,
                            data.user2.profile.following,
                            data.user2.profile.public_repos,
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Radar Comparison"),
                            rx.plotly(data=state.compare_radar_fig, width="100%", height=340),
                            width="100%",
                        ),
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Head-to-Head"),
                            *head_to_head_rows(data.user1, data.user2),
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