#!/usr/bin/env python3
"""Local client for the Congxuan AI Douyin skill."""
import argparse
import getpass
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

DEFAULT_API = "https://icloverai.cn/cx-video-api/api/v1"
CREDENTIALS = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "congxuan-douyin" / "credentials.json"
CODE = re.compile(r"cxsk_[A-Za-z0-9_-]{43}")
JOB = re.compile(r"[a-f0-9]{32}")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def api_base(raw):
    url = urlsplit(raw)
    local = url.hostname in {"localhost", "127.0.0.1", "::1"}
    if not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError("API 地址无效。")
    if url.scheme != "https" and not (url.scheme == "http" and local):
        raise ValueError("API 需要 HTTPS。本机调试可使用 HTTP。")
    return raw.rstrip("/")


def credentials():
    try:
        return json.loads(CREDENTIALS.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def save_credentials(base, code):
    CREDENTIALS.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=CREDENTIALS.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"base": base, "code": code}, stream)
        os.replace(name, CREDENTIALS)
    finally:
        Path(name).unlink(missing_ok=True)


def call(base, code, endpoint, payload=None, request_key=None):
    headers = {"Authorization": f"Bearer {code}", "Accept": "application/json"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if request_key:
        headers["Idempotency-Key"] = request_key
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(f"{base}/douyin/{endpoint}", data=data, headers=headers)
    try:
        with build_opener(NoRedirect()).open(request, timeout=20) as response:
            result = json.load(response)
    except HTTPError as exc:
        try:
            detail = json.load(exc).get("detail")
        except (ValueError, AttributeError):
            detail = None
        raise ValueError(detail if isinstance(detail, str) else f"请求失败（HTTP {exc.code}）") from None
    except (URLError, TimeoutError):
        suffix = f" 重试提交时使用 --request-key {request_key}。" if request_key else ""
        raise ValueError("无法连接聪选 AI API。" + suffix) from None

    link = result.get("video_url")
    if isinstance(link, str) and link.startswith("douyin/jobs/"):
        result["video_url"] = f"{base}/{link}"
    return result


def run():
    parser = argparse.ArgumentParser(description="聪选 AI 抖音文案提取")
    parser.add_argument("--api-base", help="聪选 API 地址，包含 /api/v1")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("login")
    commands.add_parser("logout")
    commands.add_parser("balance")
    submit = commands.add_parser("submit")
    submit.add_argument("share")
    submit.add_argument("--request-key")
    for command in ("status", "wait"):
        status = commands.add_parser(command)
        status.add_argument("job_id")
        if command == "wait":
            status.add_argument("--seconds", type=int, default=60)
    options = parser.parse_args()

    if options.command == "logout":
        CREDENTIALS.unlink(missing_ok=True)
        return {"logged_out": True}

    saved = credentials()
    base = api_base(options.api_base or os.environ.get("CONGXUAN_API_BASE") or saved.get("base") or DEFAULT_API)
    if options.command == "login":
        if not sys.stdin.isatty():
            raise ValueError("请在交互式终端运行 login，或在客户端凭证设置中配置 CONGXUAN_SKILL_CODE。")
        code = getpass.getpass("聪选 AI 授权码（隐藏输入）: ").strip()
    else:
        code = os.environ.get("CONGXUAN_SKILL_CODE", "")
        if not code and saved.get("base") == base:
            code = saved.get("code", "")
    if not CODE.fullmatch(code):
        raise ValueError("请先运行 login 并输入聪选 AI 设置中生成的授权码。")

    if options.command in {"login", "balance"}:
        result = call(base, code, "balance")
        if options.command == "login":
            save_credentials(base, code)
        return result
    if options.command == "submit":
        key = options.request_key or uuid4().hex
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,96}", key):
            raise ValueError("请求编号无效。")
        return call(base, code, "jobs", {"share": options.share}, key)

    if not JOB.fullmatch(options.job_id):
        raise ValueError("任务编号无效。")
    endpoint = f"jobs/{options.job_id}"
    if options.command == "status":
        return call(base, code, endpoint)
    deadline = time.monotonic() + max(0, min(600, options.seconds))
    while True:
        result = call(base, code, endpoint)
        if result["status"] in {"done", "failed"} or time.monotonic() >= deadline:
            return result
        time.sleep(min(2, max(0, deadline - time.monotonic())))


if __name__ == "__main__":
    try:
        print(json.dumps(run(), ensure_ascii=False))
    except (ValueError, OSError, KeyboardInterrupt) as exc:
        print(str(exc) or "操作已取消。", file=sys.stderr)
        sys.exit(1)
