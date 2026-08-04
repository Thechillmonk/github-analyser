import reflex as rx


def navbar() -> rx.Component:
    links = [
        ("Home", "/"),
        ("Profile", "/profile"),
        ("Repositories", "/repositories"),
        ("Compare", "/compare"),
        ("Improve", "/improve"),
    ]
    return rx.hstack(
        rx.hstack(
            rx.icon("github", size=22, color=rx.color("amber", 9)),
            rx.text("GitHub Analyzer", font_weight="700", font_family="Space Grotesk, sans-serif"),
            align="center",
            spacing="2",
        ),
        rx.hstack(
            *[rx.link(name, href=route, color=rx.color("gray", 11), font_size="0.9em") for name, route in links],
            spacing="5",
        ),
        justify="between",
        align="center",
        width="100%",
        padding="1rem 2rem",
        border_bottom=f"1px solid {rx.color('gray', 3)}",
        position="sticky",
        top="0",
    )


def footer() -> rx.Component:
    return rx.center(
        rx.text(
            "GitHub Developer Analytics — built with Reflex",
            color=rx.color("gray", 10),
            font_size="0.8em",
            padding="1.5rem",
        ),
    )


def section_header(title: str) -> rx.Component:
    return rx.heading(title, size="4", font_family="Space Grotesk, sans-serif", margin_bottom="1rem")


def stat_card(label: str, value, sub: str = "") -> rx.Component:
    return rx.card(
        rx.vstack(
            rx.text(label.upper(), font_size="0.7em", letter_spacing="0.1em", color=rx.color("gray", 11)),
            rx.text(str(value), font_size="1.8em", font_weight="700", color=rx.color("amber", 9), font_family="Space Grotesk, sans-serif"),
            rx.text(sub, font_size="0.75em", color=rx.color("gray", 10)),
            align="start",
            spacing="1",
        ),
        width="100%",
    )


def score_bar(label: str, value, max_value: int = 100, detail: str = "") -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.text(label, font_size="0.9em", font_weight="600"),
            rx.spacer(),
            rx.text(str(value) + "/" + str(max_value), font_size="0.85em", color=rx.color("gray", 11)),
            width="100%",
        ),
        rx.progress(value=value, max=max_value, color_scheme="amber", width="100%"),
        rx.cond(detail != "", rx.text(str(detail), font_size="0.75em", color=rx.color("gray", 10))),
        width="100%",
        align="start",
        spacing="1",
    )


def user_card(avatar_url, name, username, bio, followers, following, public_repos) -> rx.Component:
    return rx.card(
        rx.hstack(
            rx.avatar(src=str(avatar_url), size="6", radius="full", fallback=username),
            rx.vstack(
                rx.text(name, font_size="1.4em", font_weight="700", font_family="Space Grotesk, sans-serif"),
                rx.text("@" + str(username), color=rx.color("gray", 11)),
                rx.text(str(bio), font_size="0.9em", color=rx.color("gray", 10), max_width="520px"),
                rx.hstack(
                    rx.text(str(followers) + " followers"),
                    rx.text("• " + str(following) + " following"),
                    rx.text("• " + str(public_repos) + " public repos"),
                    color=rx.color("gray", 11),
                    font_size="0.8em",
                    spacing="2",
                ),
                align="start",
                spacing="1",
            ),
            spacing="4",
            align="start",
            width="100%",
        ),
        width="100%",
    )


def pill(text) -> rx.Component:
    return rx.badge(text, variant="soft", color_scheme="amber", radius="full")


def priority_pill(priority) -> rx.Component:
    return rx.badge(
        priority,
        variant="soft",
        color_scheme=rx.match(priority, ("high", "red"), ("medium", "amber"), ("low", "gray"), ("info", "green"), "gray"),
        radius="full",
    )


def error_box(message) -> rx.Component:
    return rx.callout(str(message), variant="soft", color_scheme="red", icon="triangle_alert", width="100%", margin_y="1rem")


def loading_box() -> rx.Component:
    return rx.center(
        rx.hstack(
            rx.spinner(color_scheme="amber"),
            rx.text("Analyzing on GitHub…", color=rx.color("gray", 11)),
            spacing="3",
        ),
        padding="3rem",
    )


def empty_box(message: str) -> rx.Component:
    return rx.center(
        rx.text(message, color=rx.color("gray", 10)),
        padding="3rem",
    )


def page_frame(*children) -> rx.Component:
    return rx.vstack(
        navbar(),
        rx.container(*children, max_width="1040px"),
        rx.spacer(),
        footer(),
        spacing="0",
        min_height="100vh",
        align="stretch",
    )


def head_to_head_rows(u1, u2) -> list:
    rows = [
        ("Total Score", u1.score.total_score, u2.score.total_score),
        ("Repositories", u1.repositories, u2.repositories),
        ("Followers", u1.profile.followers, u2.profile.followers),
        ("Following", u1.profile.following, u2.profile.following),
        ("Public Repos", u1.profile.public_repos, u2.profile.public_repos),
    ]
    return [
        rx.hstack(
            rx.text(label, width="30%", font_weight="600"),
            rx.text(str(a), width="35%", color=rx.color("amber", 9)),
            rx.text(str(b), width="35%", color=rx.color("indigo", 9)),
            width="100%",
            padding_y="0.4rem",
            border_bottom=f"1px solid {rx.color('gray', 4)}",
        )
        for label, a, b in rows
    ]


def repo_detail_row(r) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(r.name, font_weight="600"),
            rx.text(r.language or "unknown", font_size="0.75em", color=rx.color("gray", 10)),
            align="start",
            spacing="0",
        ),
        rx.spacer(),
        rx.text(
            str(r.stars) + " ★  " + str(r.forks) + " forks  " + str(r.commits) + " commits  " + str(r.contributors) + " contributors",
            font_size="0.8em",
            color=rx.color("gray", 11),
        ),
        rx.badge("Q " + str(r.quality_score), variant="soft", color_scheme="amber"),
        width="100%",
        padding="0.5rem 0",
        border_bottom=f"1px solid {rx.color('gray', 4)}",
    )