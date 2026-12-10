import asyncio
import subprocess
import json
import os

from pathlib import Path
from typing import Callable, Optional

class YtDlp:
    def __init__(
        self,
        yt_dlp_path: str = "yt-dlp",
        output_dir: str = "temp",
        cookies_file: str = "cookies.txt",
        progress_callback: Optional[Callable[[dict], None]] = None,
    ):
        self.yt_dlp_path = yt_dlp_path
        self.output_dir = output_dir
        self.cookies_file = cookies_file
        self.progress_callback = progress_callback

        os.makedirs(self.output_dir, exist_ok=True)

        self.base_args = [
            "--no-playlist",
            "--force-ipv4",
            "--no-warnings",
            "--retries", "3",
            "--socket-timeout", "15",
        ]

        file = Path(self.cookies_file)
        if file.exists():
            self.base_args["--cookies"] = self.cookies_file

    # =========================
    # CORE
    # =========================
    async def _run(self, args: list[str], parse_json=False):
        try:
            process = await asyncio.create_subprocess_exec(
                self.yt_dlp_path,
                *args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )

            if parse_json:
                stdout, stderr = await process.communicate()
            else:
                stdout = b""
                while True:
                    line = await process.stdout.readline()
                    if not line:
                        break

                    decoded = line.decode(errors="ignore").strip()
                    stdout += line

                    if self.progress_callback:
                        self.progress_callback({"raw": decoded})

                stderr = await process.stderr.read()
                await process.wait()

            stderr_text = stderr.decode(errors="ignore")

            if process.returncode != 0:
                return self._map_error(stderr_text)

            if parse_json:
                return {
                    "status": "ok",
                    "data": json.loads(stdout.decode(errors="ignore")),
                }

            return {"status": "ok"}

        except Exception as e:
            return {
                "status": "error",
                "reason": "internal_failure",
                "message": str(e),
            }

    # =========================
    # ERROR MAPPING
    # =========================
    def _map_error(self, stderr: str) -> dict:
        err = stderr.lower()

        if "unable to extract webpage video data" in err:
            return {
                "status": "blocked",
                "platform": "tiktok",
                "reason": "video_protected",
                "message": "O TikTok bloqueou a extração deste vídeo.",
            }

        if "private video" in err or "login required" in err:
            return {
                "status": "blocked",
                "reason": "login_required",
                "message": "Login necessário ou vídeo privado.",
            }

        if "cookies" in err:
            return {
                "status": "error",
                "reason": "invalid_cookies",
                "message": "Cookies inválidos ou expirados.",
            }

        return {
            "status": "error",
            "reason": "yt_dlp_error",
            "message": stderr.strip(),
        }

    # =========================
    # PUBLIC API
    # =========================
    async def get_info(self, url: str) -> dict:
        args = [
            *self.base_args,
            "--dump-json",
            "--skip-download",
            url,
        ]
        return await self._run(args, parse_json=True)

    async def download_video(self, url: str, path: str) -> dict:
        args = [
            *self.base_args,
            "-f", "bv*+ba/best",
            "--merge-output-format", "mp4",
            "-o", f"{path}/%(id)s.%(ext)s",
            url,
        ]
        return await self._run(args)

    async def download_audio(self, url: str, path = None) -> dict:
        args = [
            *self.base_args,
            "-f", "best",
            "--extract-audio",
            "--audio-format", "mp3",
            "--audio-quality", "0",
            "-o", f"{path if path else self.output_dir}/%(id)s.%(ext)s",
            url,
        ]
        return await self._run(args)

    async def download_subtitles(self, url: str, path: str) -> dict:
        args = [
            *self.base_args,
            "--write-subs",
            "--write-auto-subs",
            "--skip-download",
            "-o", f"{path}/%(id)s.%(ext)s",
            url,
        ]
        return await self._run(args)
