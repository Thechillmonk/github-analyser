import reflex as rx

from github_analyser.components import page_frame, section_header
from github_analyser.state import AppState


def feature_card(title: str, body: str, href: str, icon: str) -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.icon(icon, size=28, color=rx.color("amber", 9)),
            rx.heading(title, size="4", font_family="Space Grotesk, sans-serif"),
            rx.text(body, color=rx.color("gray", 10), font_size="0.9em"),
            rx.link("Open →", href=href, color=rx.color("amber", 9)),
            align="start",
            spacing="3",
        ),
        width="100%",
        padding="1.5rem",
    )


@rx.page(route="/", title="GitHub Analyzer")
def home() -> rx.Component:
    return page_frame(
        rx.center(
            rx.vstack(
                rx.badge("Developer Analytics", variant="soft", color_scheme="amber", radius="full"),
                rx.heading(
                    "Understand any GitHub developer",
                    size="8",
                    font_family="Space Grotesk, sans-serif",
                    text_align="center",
                ),
                rx.text(
                    "Analyze profiles, repositories, technology stacks and growth — powered by real GitHub data.",
                    color=rx.color("gray", 10),
                    size="3",
                    text_align="center",
                    max_width="560px",
                ),
                rx.hstack(
                    rx.input(placeholder="e.g. torvalds", on_change=AppState.set_profile_user, width="280px"),
                    rx.button("Analyze", on_click=AppState.load_profile, color_scheme="amber"),
                    spacing="3",
                ),
                rx.text(
                    "The username you enter here is shared with the Profile page.",
                    color=rx.color("gray", 11),
                    font_size="0.75em",
                ),
                spacing="4",
                align="center",
            ),
            padding="4rem 0",
        ),
        section_header("Features"),
        rx.grid(
            feature_card(
                "Profile Analysis",
                "Developer score, score breakdown and technology stack.",
                "/profile",
                "user-round",
            ),
            feature_card(
                "Repository Analytics",
                "Quality scores, stars vs forks and language distribution.",
                "/repositories",
                "folder-git",
            ),
            feature_card(
                "Developer Comparison",
                "Head-to-head comparison of any two developers.",
                "/compare",
                "swords",
            ),
            feature_card(
                "Profile Improvement",
                "Gap analysis against top developers and a growth roadmap.",
                "/improve",
                "trending-up",
            ),
            columns="2",
            spacing="4",
            width="100%",
        ),
    )