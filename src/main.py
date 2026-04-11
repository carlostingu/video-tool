import flet as ft

from models.connection import db
from models.video import Video

from router import router

async def main(page: ft.Page):    
    db.connect(reuse_if_open=True)
    db.create_tables([Video])
    
    page.title = "Video Tool"
    page.theme_mode = ft.ThemeMode.DARK
    page.window.alignment = ft.Alignment(0, 0)
    page.window.resizable = False
    
    async def route_change(route):
        await router(page)
        
    async def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        await page.push_route(top_view.route)
        
    page.on_route_change = route_change
    page.on_view_pop = view_pop
    
    await page.push_route("/home")

ft.run(
    main=main,
    assets_dir="assets",
    upload_dir="uploads",
)