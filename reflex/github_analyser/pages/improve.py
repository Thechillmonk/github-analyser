import reflex as rx

from github_analyser.components import (
    empty_box,
    error_box,
    loading_box,
    page_frame,
    pill,
    priority_pill,
    section_header,
    stat_card,
    user_card,
)
from github_analyser.state import AppState

GAP_LABELS = {
    "followers": "Followers",
    "public_repos": "Public Repositories",
    "total_stars": "Total Stars",
    "quality": "Repo Quality",
}


def gap_label(key: str) -> str:
    return GAP_LABELS.get(key, key.replace("_", " ").title())


def suggestion_card(s) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.hstack(pill(s.category), priority_pill(s.priority), spacing="2"),
            rx.heading(s.title, size="3", font_family="Space Grotesk, sans-serif"),
            rx.text("Current: " + s.current, font_size="0.85em", color=rx.color("gray", 10)),
            rx.text("Target: " + s.target, font_size="0.85em", color=rx.color("amber", 9)),
            rx.vstack(
                rx.text("Tips", font_weight="600", font_size="0.9em"),
                rx.foreach(
                    s.tips,
                    lambda tip: rx.hstack(
                        rx.icon("check-circle", size=16, color=rx.color("green", 9)),
                        rx.text(str(tip), font_size="0.85em"),
                        align="start",
                        spacing="2",
                    ),
                ),
                align="start",
                spacing="1",
            ),
            align="start",
            spacing="2",
            width="100%",
        ),
        width="100%",
    )


@rx.page(route="/improve", title="Profile Improvement")
def improve_page() -> rx.Component:
    state = AppState
    data = state.improve_data
    user = data.user
    return page_frame(
        section_header("Profile Improvement"),
        rx.hstack(
            rx.input(placeholder="GitHub username", on_change=state.set_improve_user, width="280px"),
            rx.button("Analyze", on_click=state.load_improve, color_scheme="amber"),
            spacing="3",
        ),
        rx.cond(state.error != "", error_box(state.error)),
        rx.cond(
            state.loading,
            loading_box(),
            rx.cond(
                user.username == "",
                empty_box("No analysis yet — enter a username to see improvement opportunities."),
                rx.vstack(
                    rx.grid(
                        user_card(
                            user.avatar_url,
                            user.name or user.username,
                            user.username,
                            user.bio,
                            user.followers,
                            user.following,
                            user.public_repos,
                        ),
                        stat_card("Improvement Score", data.improvement_score, "vs top-developer benchmarks"),
                        stat_card("Developer Score", user.score),
                        columns="3",
                        spacing="3",
                        width="100%",
                    ),
                    rx.card(
                        rx.vstack(
                            section_header("Gap Analysis vs Top Developers"),
                            rx.foreach(
                                data.gaps,
                                lambda item: rx.vstack(
                                    rx.hstack(
                                        rx.text(gap_label(item[0]), font_size="0.9em", font_weight="600"),
                                        rx.spacer(),
                                        rx.text(str(item[1].pct) + "% of benchmark", font_size="0.8em", color=rx.color("gray", 11)),
                                        width="100%",
                                    ),
                                    rx.progress(value=item[1].pct, max=100, color_scheme="amber", width="100%"),
                                    rx.text(
                                        "You: " + str(item[1].user)
                                        + " · Benchmark: " + str(item[1].benchmark)
                                        + " · Gap: " + str(item[1].gap),
                                        font_size="0.75em",
                                        color=rx.color("gray", 10),
                                    ),
                                    spacing="1",
                                    width="100%",
                                ),
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        width="100%",
                    ),
                    rx.grid(
                        rx.card(
                            rx.vstack(
                                section_header("Top Developer Benchmarks"),
                                rx.foreach(
                                    data.benchmarks,
                                    lambda b: rx.hstack(
                                        rx.avatar(src=b.avatar_url, size="2", radius="full", fallback=b.username),
                                        rx.vstack(
                                            rx.text(b.username, font_weight="600", font_size="0.9em"),
                                            rx.text(str(b.followers) + " followers · " + str(b.score) + " score", font_size="0.75em", color=rx.color("gray", 10)),
                                            align="start",
                                            spacing="0",
                                        ),
                                        rx.spacer(),
                                        rx.badge(str(b.score), variant="soft", color_scheme="amber"),
                                        width="100%",
                                        padding_y="0.3rem",
                                    ),
                                ),
                                spacing="1",
                                width="100%",
                            ),
                            width="100%",
                        ),
                        rx.vstack(
                            section_header("Improvement Roadmap"),
                            *[suggestion_card(s) for s in data.suggestions],
                            spacing="3",
                            width="100%",
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
        ),
    )