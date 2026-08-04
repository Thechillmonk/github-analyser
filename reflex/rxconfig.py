import reflex as rx
from reflex_components_radix.plugin import RadixThemesPlugin
from reflex_base.plugins.sitemap import SitemapPlugin

config = rx.Config(
    app_name="github_analyser",
    app_module_import="github_analyser.app",
    api_url="http://127.0.0.1:8001",
    backend_port=8001,
    plugins=[
        SitemapPlugin,
        RadixThemesPlugin(
            theme=rx.theme(appearance="dark", accent_color="amber", gray_color="gray")
        ),
    ],
)