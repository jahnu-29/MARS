from src.assets.styles import apply_styles
from src.hooks.use_session import init_session_state
from src.pages.home import render_home
from src.utils.page_config import configure_page

configure_page()
apply_styles()
init_session_state()
render_home()
