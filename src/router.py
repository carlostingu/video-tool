import flet as ft

from routes import ROUTES

async def router(page: ft.Page):
    page.views.clear()
    
    view = ROUTES.get(page.route)
    
    page.views.append(await view(page))
    
    page.scroll = ft.ScrollMode.AUTO
    
    page.update()