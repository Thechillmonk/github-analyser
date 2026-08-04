import plotly.graph_objects as go
import reflex as rx

from github_analyser.components import (
    empty_box,
    error_box,
    loading_box,
    page_frame,
    repo_detail_row,
    section_header,
    stat_card,
)
from github_analyser.state import AppState


class ReposPageState(AppState):
    @rx.var
    def repos_fig(self) -> go.Figure:
        repos = self.repos_data.repositories
        names = [r.name or "?" for r in repos]
        fig = go.Figure(
            data=[
                go.Bar(name="Stars", x=names, y=[r.stars for r in repos], marker_color="#f59e0b"),
                go.Bar(name="Forks", x=names, y=[r.forks for r in repos], marker_color="#6366f1"),
            ]
        )
        fig.update_layout(
            barmode="group",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af"),
            margin=dict(l=40, r=20, t=20, b=50),
        )
        return fig

    @rx.var
    def lang_fig(self) -> go.Figure:
        counts: dict[str, int] = {}
        for r in self.repos_data.repositories:
            lang = r.language or "unknown"
            counts[lang] = counts.get(lang, 0) + 1
        fig = go.Figure(go.Pie(labels=list(counts.keys()), values=list(counts.values()), hole=0.4))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9ca3af"),
            margin=dict(l=20, r=20, t=20, b=20),
        )
        return fig


@rx.page(route="/repositories", title="Repository Analytics")
def repositories_page() -> rx.Component:
    state = ReposPageState
    repos = state.repos_data.repositories
    return page_frame(
        section_header("Repository Analytics"),
        rx.hstack(
            rx.input(placeholder="GitHub username", on_change=state.set_repo_user, width="280px"),
            rx.button("Analyze", on_click=state.load_repos, color_scheme="amber"),
            spacing="3",
        ),
        rx.cond(state.error != "", error_box(state.error)),
        rx.cond(
            state.loading,
            loading_box(),
            rx.cond(
                repos == [],
                empty_box("No analysis yet — enter a username and hit Analyze."),
                rx.vstack(
                    rx.grid(
                        stat_card("Repositories", state.repo_stats.total),
                        stat_card("Total Stars", state.repo_stats.stars),
                        stat_card("Languages", state.repo_stats.languages),
                        columns="3",
                        spacing="3",
                        width="100%",
                    ),
                    rx.grid(
                        rx.card(
                            rx.vstack(
                                section_header("Stars vs Forks"),
                                rx.plotly(data=state.repos_fig, width="100%", height=320),
                                width="100%",
                            ),
                            width="100%",
                        ),
                        rx.card(
                            rx.vstack(
                                section_header("Language Distribution"),
                                rx.plotly(data=state.lang_fig, width="100%", height=320),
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
                            section_header("Repository Details"),
                            *[repo_detail_row(r) for r in repos],
                            spacing="0",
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