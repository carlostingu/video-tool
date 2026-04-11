import flet as ft
import requests
import os
import asyncio

from models import Video
from services import YtDlp
from services import Whisper

async def home(page: ft.Page):
    yt_dlp = YtDlp()
    whisper = Whisper()
    
    videos = Video.select()
    loading = ft.ProgressRing(width=20, height=20, stroke_width=2)
    url = ""
    
    semaphore = asyncio.Semaphore(1)
    
    def edit_disabled_elements(elements: list, state: bool):
        for element in elements:
            element.disabled = state

    def show_snack_bar(message: str):
        dialog = ft.SnackBar(ft.Text(message, weight=ft.FontWeight.BOLD, size=16))
        page.show_dialog(dialog)

    def update_dashboard_cards():
        total = str(Video.select().count())
        success = str(Video.select().where(Video.status == 2).count())
        in_processing = str(Video.select().where(Video.status == 0).count())
        erros = str(Video.select().where(Video.status == 1).count())
        
        dashboard.content.controls = [
            metric_card("Transcrições totais", total, ft.Icons.DESCRIPTION),
            metric_card("Processado com sucesso", success, ft.Icons.CHECK_CIRCLE),
            metric_card("Em processamento", in_processing, ft.Icons.SYNC),
            metric_card("Falhas/Erros", erros, ft.Icons.ERROR),
        ]

    def update_table_rows():
        nonlocal videos
        videos = Video.select().order_by(Video.created_at.desc())
        
        def status_color(status):
            if status == 0:
                return ft.Colors.GREY
            elif status == 1:
                return ft.Colors.RED_400
            else:
                return ft.Colors.GREEN_400
            
        def status_text(status):
            if status == 0:
                return "PROCESSANDO"
            elif status == 1:
                return "FALHOU"
            else:
                return "OK"

        def preview(e):
            if loading in (
                button_download.content,
                button_download_cover.content,
                button_download_video.content,
            ):
                return
            
            id = e.control.data
            video = Video.get_by_id(id)
            
            nonlocal url
            url = video.url
            
            cover_preview.src = video.thumbnail
            input_transcription.value = (video.captions or "")
            
            edit_disabled_elements([
                button_download_cover,
                button_download_video,
                button_copy_captions,
                input_transcription,
            ], False)
            
            page.update()
        
        async def download_cover(e):
            selected_path = await ft.FilePicker().get_directory_path()
            if selected_path == None:
                return
            
            id = e.control.data
            video = Video.get_by_id(id)
            
            response = requests.get(video.thumbnail, stream=True)
            if response.status_code == 200:
                with open(f"{selected_path}\\{url.split("/")[-1]}.png", 'wb') as file:
                    for chunk in response.iter_content(1024):
                        file.write(chunk)
                        
                message = "Imagem baixada com sucesso :)"
            else:
                message = "Houve um erro no download da imagem"

            show_snack_bar(message)
        
        async def download_video(e):
            selected_path = await ft.FilePicker().get_directory_path()
            if selected_path == None:
                return
            
            id = e.control.data
            video = Video.get_by_id(id)
            
            result = await yt_dlp.download_video(video.url, selected_path)
            status = result.get("status")
            
            if "ok" in status:
                message = "Video baixado com sucesso :)"
            else:
                message = result.get("message") 
                
            show_snack_bar(message)
            
        async def share(e):
            id = e.control.data
            video = Video.get_by_id(id)

            await ft.Clipboard().set(video.url)
            
            message = "Link copiado com sucesso :)"
            show_snack_bar(message)
        
        async def reprocess(e):
            id = e.control.data
            video = Video.get_by_id(id)
            
            video.captions = None
            video.status = 0
            video.save()
            
            update_dashboard_cards()
            update_table_rows()
            
            page.update()
            
            video_original_id = video.url.split("/")[-1]
            path = f"temp/{video_original_id}.mp3"
            
            async def process():
                async with semaphore:
                    result = await asyncio.to_thread(
                        whisper.transcribe,
                        path,
                    )
                    
                    text = result.get("text")
                    
                    video.captions = text.strip()
                    video.status = 2
                    video.save()
            
            if os.path.exists(path):
                await process()
            else:
                result = await yt_dlp.download_audio(video.url)
                status = result.get("status")

                if "ok" in status:
                    await process()
                else:
                    video.status = 1
                    video.save()
                
            update_dashboard_cards()
            update_table_rows()
            
            page.update()

        def delete(e):
            id = e.control.data
            video = Video.get_by_id(id)
            
            update_dashboard_cards()
            update_table_rows()
            
            page.update()
        
        def hover_row(e):
            is_hovered = e.data == "true"
            
            if is_hovered:
                e.control.bgcolor = ft.colors.BLUE_100
            else:
                e.control.bgcolor = None
            
            e.control.update()
        
        table.controls[0].content.rows = [
            ft.DataRow(
                cells=[
                    # Thumbnail
                    ft.DataCell(
                        ft.Container(
                            ft.Image(
                                src=video.thumbnail,
                                width=80,
                                height=45,
                                fit=ft.BoxFit.COVER,
                                border_radius=6,
                            ),
                            data=video.id,
                            on_click=preview
                        )
                    ),

                    # Título (com tooltip da URL)
                    ft.DataCell(
                        ft.Text(
                            video.title,
                            max_lines=2,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            tooltip=video.url,
                        )
                    ),

                    # Plataforma
                    ft.DataCell(
                        ft.Text(video.platform.upper())
                    ),

                    # Métricas
                    ft.DataCell(ft.Text(str(video.views or 0))),
                    ft.DataCell(ft.Text(str(video.likes or 0))),
                    ft.DataCell(ft.Text(str(video.comments or 0))),
                    ft.DataCell(ft.Text(str(video.reposts or 0))),

                    # Status
                    ft.DataCell(
                        ft.Container(
                            padding=6,
                            border_radius=8,
                            bgcolor=status_color(video.status),
                            content=ft.Text(
                                status_text(video.status),
                                color=ft.Colors.WHITE,
                                size=12,
                                weight=ft.FontWeight.BOLD,
                            ),
                        )
                    ),

                    # Ações
                    ft.DataCell(
                        ft.Container(
                            ft.PopupMenuButton(
                                tooltip="",
                                items=[
                                    ft.PopupMenuItem("Vizualizar", ft.Icons.IMAGE, on_click=preview, data=video.id),
                                    ft.PopupMenuItem("Baixar capa", ft.Icons.DOWNLOAD, on_click=download_cover, data=video.id),
                                    ft.PopupMenuItem("Baixar vídeo", ft.Icons.DOWNLOAD, on_click=download_video, data=video.id),
                                    ft.PopupMenuItem("Compartilhar", ft.Icons.SHARE, on_click=share, data=video.id),
                                    ft.PopupMenuItem("Reprocessar", ft.Icons.SYNC, on_click=reprocess, data=video.id),
                                    # ft.PopupMenuItem("Excluir", ft.Icons.DELETE, on_click=delete, data=video.id),
                                ],
                                
                            )
                        )
                    )
                ],
                on_select_change=hover_row,
            ) for video in videos
        ]

    async def transcript():
        if not url:
            return
        
        video = Video.get(Video.url == url)
        
        id = video.url.split("/")[-1]
        path = f"temp/{id}.mp3"

        async def process():
            async with semaphore:
                result = await asyncio.to_thread(
                    whisper.transcribe,
                    path,
                )     
            
                text = result.get("text")
                
                video.captions = text.strip()
                video.status = 2
                video.save()
                
                input_transcription.value = text.strip()
                
                edit_disabled_elements([
                    button_copy_captions,
                    input_transcription,
                ], False)

        if os.path.exists(path):
            await process()
        else:
            result = await yt_dlp.download_audio(url)
            status = result.get("status")
        
            if "ok" in status:
                await process()
            else:
                video.status = 1
                video.save()
            
        update_dashboard_cards()
        update_table_rows()
        
        page.update()

    async def start_download(e):
        result = await yt_dlp.get_info(input_url.value)
        
        edit_disabled_elements([
            input_url,
            button_download,
            button_download_cover,
            button_download_video,
            button_copy_captions,
            input_transcription,
        ], True)
        
        input_transcription.value = ""
        cover_preview.src = "360x640.png"
        
        button_download.icon = None
        button_download.content = loading
        
        page.update()
        
        nonlocal url
        url = input_url.value
        
        if not url:
            edit_disabled_elements([
                input_url,
                button_download,
            ], False)
    
            button_download.icon = ft.Icons.DOWNLOAD
            button_download.content = "Download"
            
            page.update()
            
            return
        
        result = await yt_dlp.get_info(url)
        status = result.get("status")

        if "ok" in status:
            info = result.get("data")
            cover_preview.src = info.get("thumbnail")
            
            edit_disabled_elements([
                button_download_cover,
                button_download_video,
            ], False)
            
            _, created = Video.get_or_create(
                url=url,
                defaults={
                    "thumbnail": info.get("thumbnail"),
                    "title": info.get("title"),
                    "platform": info.get("extractor"),
                    "views": info.get("view_count"),
                    "likes": info.get("like_count"),
                    "comments": info.get("comment_count"),
                    "reposts": info.get("repost_count"),
                    "captions": info.get("captions", None),
                    "status": info.get("status", 0),
                }
            )
            
            if not created:
                Video.update({
                    Video.thumbnail: info.get("thumbnail"),
                    Video.title: info.get("title"),
                    Video.platform: info.get("extractor"),
                    Video.views: info.get("view_count"),
                    Video.likes: info.get("like_count"),
                    Video.comments: info.get("comment_count"),
                    Video.reposts: info.get("repost_count"),
                    Video.status: 0
                }).where(Video.url == url)
                
            update_dashboard_cards()
            update_table_rows()
        else:
            url = ""
            message = result.get("message")
            show_snack_bar(message)

        input_url.value = ""
        
        button_download.icon = ft.Icons.DOWNLOAD
        button_download.content = "Download"
        
        edit_disabled_elements([
            input_url,
            button_download,
        ], False)
        
        page.update()
        
        asyncio.create_task(transcript())
        
    input_url = ft.TextField(
        hint_text="Cole aqui o link do vídeo",
        border=ft.InputBorder.NONE,
        expand=True,
    )
    
    button_download = ft.Button(
        "Download",
        icon=ft.Icons.DOWNLOAD,
        bgcolor="#0D3B66",
        color=ft.Colors.WHITE,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=12)
        ),
        on_click=start_download
    )
    
    async def download_cover(e):
        selected_path = await ft.FilePicker().get_directory_path()
        if selected_path == None:
            return
        
        e.control.content = loading
        e.control.disabled = True
        page.update()
        
        response = requests.get(cover_preview.src, stream=True)
        if response.status_code == 200:
            with open(f"{selected_path}\\{url.split("/")[-1]}.png", 'wb') as file:
                for chunk in response.iter_content(1024):
                    file.write(chunk)
                    
            message = "Imagem baixada com sucesso :)"
        else:
            message = "Houve um erro no download da imagem"

        e.control.content = "Baixar capa"
        e.control.disabled = False
        page.update()

        show_snack_bar(message)
        
    async def download_video(e):
        selected_path = await ft.FilePicker().get_directory_path()
        if selected_path == None:
            return
        
        e.control.content = loading
        e.control.disabled = True
        page.update()
        
        result = await yt_dlp.download_video(url, selected_path)
        status = result.get("status")
        
        if "ok" in status:
            message = "Video baixado com sucesso :)"
        else:
            message = result.get("message") 
            
        e.control.content = "Baixar vídeo"
        e.control.disabled = False
        page.update()    
        
        show_snack_bar(message)
            
    cover_preview = ft.Image(
        src="360x640.png",
        fit=ft.BoxFit.COVER,
        width=360,
        height=640,
    )
    
    button_download_cover = ft.Button(
        "Baixar capa",
        on_click=download_cover,
        disabled=True,
    )
    
    button_download_video = ft.Button(
        "Baixar vídeo",
        on_click=download_video,
        disabled=True,
    )
    
    async def copy_captions(e):
        await ft.Clipboard().set(input_transcription.value)
        message = "Texto copiado com sucesso :)"
        show_snack_bar(message)
    
    button_copy_captions = ft.OutlinedButton(
        "Copiar",
        icon=ft.Icons.CONTENT_COPY,
        on_click=copy_captions,
        disabled=True,
    )
    
    def save_captions(e):
        if not url or button_download.disabled == True:
            return
        
        video = Video.get(Video.url == url)
            
        if e.control.value == video.captions:
            return
        
        video.captions = e.control.value
        video.save()
    
    input_transcription = ft.TextField(
        multiline=True,
        disabled=True,
        expand=True,
        min_lines=12,
        border_width=0,
        content_padding=0,
        hint_text="Sua transcrição vai aparecer aqui...",
        on_blur=save_captions
    )
    
    def metric_card(title, value, icon):
        return ft.Container(
            expand=True,
            padding=20,
            border_radius=16,
            bgcolor="#07182F",
            content=ft.Row(
                spacing=15,
                controls=[
                    ft.Container(
                        padding=12,
                        border_radius=12,
                        bgcolor="#0D3B66",
                        content=ft.Icon(icon),
                    ),
                    ft.Column(
                        spacing=5,
                        controls=[
                            ft.Text(value, size=22, weight=ft.FontWeight.BOLD),
                            ft.Text(title, size=12, color=ft.Colors.WHITE_70),
                        ],
                    ),
                ],
            ),
        )
    
    title = ft.Container(
        alignment=ft.Alignment.CENTER,
        content=ft.Text(
            "Histórico de Transcrições",
            style=ft.TextStyle(
                color=ft.Colors.WHITE,
                size=25,
                weight=ft.FontWeight.BOLD,
            ),
        ),
    )
    
    dashboard = ft.Container(
        content=ft.Row(
            spacing=20,
            controls=[],
        ),
    )
    
    table = ft.ListView(
        [
            ft.Container(
                col=12,
                border_radius=16,
                bgcolor="#07182F",
                margin=ft.Margin.only(top=10),
                content=ft.DataTable(
                    column_spacing=20,
                    heading_row_height=45,
                    data_row_min_height=60,
                    data_row_max_height=80,
                    columns=[
                        ft.DataColumn(ft.Text("Capa")),
                        ft.DataColumn(ft.Text("Título")),
                        ft.DataColumn(ft.Text("Plataforma")),
                        ft.DataColumn(ft.Text("Views")),
                        ft.DataColumn(ft.Text("Likes")),
                        ft.DataColumn(ft.Text("Comentários")),
                        ft.DataColumn(ft.Text("Reposts")),
                        ft.DataColumn(ft.Text("Status")),
                        ft.DataColumn(ft.Text("Ações")),
                    ],
                    rows=[],
                ),
            )
        ],
        auto_scroll=True,
        expand=True,
        height=500,
    )
    
    block_title_dashboard_table = ft.ResponsiveRow(
        [
            title,
            dashboard,
            table,
        ],
        expand=True,
    )
    
    update_dashboard_cards()
    update_table_rows()
    
    return ft.View(
        route="/",
        controls=[
            ft.Container(
                alignment=ft.Alignment.CENTER,
                padding=ft.Padding.symmetric(horizontal=40, vertical=30),
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.TOP_LEFT,
                    end=ft.Alignment.BOTTOM_RIGHT,
                    colors=["#0B1C3D", "#2B0F45"],
                ),
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                    controls=[
                        ft.Text(
                            "Cole aqui o link do seu vídeo",
                            size=28,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            "Cole o link do seu TikTok, YouTube Shorts ou Instagram Reels para começar.",
                            size=14,
                            color=ft.Colors.WHITE_70,
                        ),
                        ft.Container(
                            width=900,
                            padding=10,
                            border_radius=16,
                            bgcolor="#07182F",
                            content=ft.Row(
                                controls=[
                                    input_url,
                                    button_download,
                                ]
                            ),
                        ),
                    ],
                ),
            ),
            ft.Container(
                expand=True,
                padding=30,
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=20,
                    controls=[
                        ft.Container(
                            width=360,
                            height=640,
                            border_radius=20,
                            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                            bgcolor="#050F23",
                            content=ft.Stack(
                                controls=[
                                    cover_preview,
                                    ft.Row(
                                        alignment=ft.MainAxisAlignment.SPACE_AROUND,
                                        controls=[
                                            button_download_cover,
                                            button_download_video,
                                        ],
                                        margin=ft.Margin.only(bottom=10),
                                        bottom=10,
                                        left=0,
                                        right=0
                                    ),
                                ],
                            ),
                        ),
                        ft.Container(
                            width=460,
                            height=640,
                            padding=20,
                            border_radius=20,
                            bgcolor="#07182F",
                            content=ft.Column(
                                alignment=ft.Alignment.CENTER,
                                spacing=15,
                                controls=[
                                    # ft.Text(
                                    #     "Você pode fazer muito mais com a IA do Video Tool.",
                                    #     weight=ft.FontWeight.BOLD,
                                    # ),
                                    ft.Row(
                                        spacing=10,
                                        controls=[
                                            button_copy_captions,
                                        ],
                                    ),
                                    ft.Divider(),
                                    input_transcription,
                                ],
                            ),
                        ),
                    ],
                ),
            ),
            block_title_dashboard_table,
        ]
    )