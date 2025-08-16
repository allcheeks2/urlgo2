from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
import socket
from urllib.parse import urlparse

app = FastAPI()

# 目标站点列表（仅保留基础域名）
TARGETS = [
    "https://youbta21.iptests.net",
    "https://youbta20.iptests.net",
    "https://youbta19.iptests.net"
]

# 固定跳转的目标（用于 /api/ 路径）
FORCED_TARGET = "https://allinone2.ybt.one"


def can_resolve(url: str) -> bool:
    """检查域名是否可解析"""
    try:
        hostname = urlparse(url).hostname
        socket.gethostbyname(hostname)
        return True
    except Exception:
        return False


@app.get("/{full_path:path}")
async def redirect_handler(request: Request, full_path: str):
    query_string = str(request.query_params)
    path_with_query = f"/{full_path}"
    if query_string:
        path_with_query += f"?{query_string}"

    # 若路径中包含 /api/，强制跳转到指定站点
    if "/api/" in path_with_query:
        redirect_url = FORCED_TARGET + path_with_query
        return RedirectResponse(redirect_url, status_code=302)

    # 依次检查目标站点域名解析
    for base in TARGETS:
        if can_resolve(base):
            redirect_url = base + f"/{full_path}"
            if query_string:
                redirect_url += f"?{query_string}"
            return RedirectResponse(redirect_url, status_code=302)

    # 所有目标不可解析，跳转空页
    return RedirectResponse("about:blank", status_code=302)
