from __future__ import annotations

import re
from pathlib import Path

import requests

from app.i18n import _


class DownloadCancelled(Exception):
    pass


def check_cancelled(cancelled) -> None:
    if cancelled and cancelled():
        raise DownloadCancelled()


def download_to_part(url: str, part: Path, progress_cb=None, cancelled=None) -> None:
    check_cancelled(cancelled)
    offset = part.stat().st_size if part.exists() else 0
    headers = {"Accept-Encoding": "identity"}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    with requests.get(url, headers=headers, stream=True, timeout=30) as response:
        check_cancelled(cancelled)
        content_range = response.headers.get("Content-Range", "")
        if offset and response.status_code == 416:
            if content_range == f"bytes */{offset}":
                return  # The complete part still has to pass checksum verification.
            part.unlink()
            return download_to_part(url, part, progress_cb, cancelled)
        response.raise_for_status()
        if response.status_code == 206:
            match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", content_range)
            if not match:
                raise ValueError(_("Invalid download range."))
            start, end, total = map(int, match.groups())
            if start != offset or end < start or end >= total:
                raise ValueError(_("Invalid download range."))
            expected = end + 1
        elif response.status_code == 200:
            offset = 0
            total = expected = int(response.headers.get("Content-Length") or 0)
        else:
            raise ValueError(_("Invalid download range."))

        if progress_cb:
            progress_cb(offset, total)
        done = offset
        with part.open("ab" if offset else "wb") as stream:
            for chunk in response.iter_content(chunk_size=256 * 1024):
                check_cancelled(cancelled)
                if not chunk:
                    continue
                if expected and done + len(chunk) > expected:
                    raise ValueError(_("Invalid download range."))
                stream.write(chunk)
                done += len(chunk)
                if progress_cb:
                    progress_cb(done, total)
        check_cancelled(cancelled)
        if total and (done != total or done != expected):
            raise OSError(_("Download incomplete."))
