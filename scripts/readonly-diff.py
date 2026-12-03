#!/usr/bin/env python3
"""只读对照工具：对同一个接口发两次 GET（对象 A / 对象 B），只比较元数据。

设计约束（刻意限制功能）：
  * 只发 GET / HEAD，不提供写方法；
  * 默认不落盘响应正文，只打印 状态/长度/哈希/JSON 键集合；
  * 必须显式声明两个 id 都属于你自己控制的账号，否则拒绝运行；
  * 每次请求之间默认间隔 1.5 秒，避免给对方造成压力。

用法：
  python readonly-diff.py \
      --base https://target.example \
      --path "/api/order/detail?id={id}" \
      --ids 1001 1002 \
      --own 1001 1002 \
      --cookie "SESSION=..."

输出示例：
  id=1001  status=200  bytes=842  sha256=1a2b3c  type=application/json
  id=1002  status=200  bytes=839  sha256=9f8e7d  type=application/json
  json keys: same
  length delta: -3
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request

MAX_BYTES = 256 * 1024  # 只读前 256KB 用于哈希与键分析


def fetch(url: str, cookie: str, timeout: int = 20):
    req = urllib.request.Request(url, method="GET")
    req.add_header("User-Agent", "authz-logic-hunt/1.0 (read-only differ)")
    req.add_header("Accept", "application/json, text/html;q=0.9, */*;q=0.8")
    if cookie:
        req.add_header("Cookie", cookie)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(MAX_BYTES)
            return resp.status, dict(resp.headers), body
    except urllib.error.HTTPError as e:
        body = e.read(MAX_BYTES)
        return e.code, dict(e.headers), body
    except Exception as e:  # 网络层失败也要看到，不静默
        return None, {}, str(e).encode()


def json_keys(body: bytes):
    try:
        obj = json.loads(body.decode("utf-8", "replace"))
    except Exception:
        return None
    if isinstance(obj, dict):
        return sorted(obj.keys())
    if isinstance(obj, list):
        return ["<list>"]
    return ["<scalar>"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="https://target.example")
    ap.add_argument("--path", required=True, help="路径模板，用 {id} 占位")
    ap.add_argument("--ids", nargs=2, required=True, help="两个对象 id")
    ap.add_argument("--own", nargs="+", required=True,
                    help="声明这两个 id 都属于你控制的账号（所有权声明）")
    ap.add_argument("--cookie", default="", help="你的会话 Cookie（不要提交到仓库）")
    ap.add_argument("--interval", type=float, default=1.5, help="请求间隔秒")
    ap.add_argument("--save-bodies", metavar="DIR", default="",
                    help="可选：把正文落到该目录（仅在你确认不含他人隐私时使用）")
    args = ap.parse_args()

    missing = [i for i in args.ids if i not in args.own]
    if missing:
        print("[拒绝] 以下 id 不在 --own 声明里: " + ", ".join(missing))
        print("       本工具只用于对照「你自己控制的两个对象」，")
        print("       验证他人对象请用双账号 A/B 手工发两次请求并人工判读。")
        return 2

    print("[提示] 只读模式：GET only，默认不保存正文。")
    results = []
    for n, oid in enumerate(args.ids):
        url = args.base.rstrip("/") + args.path.replace("{id}", str(oid))
        status, headers, body = fetch(url, args.cookie)
        digest = hashlib.sha256(body).hexdigest()[:12]
        ctype = headers.get("Content-Type", "")
        results.append((oid, status, len(body), digest, ctype, body, headers))
        print("id=%s  status=%s  bytes=%d  sha256=%s  type=%s"
              % (oid, status, len(body), digest, ctype))
        if args.save_bodies:
            import os
            os.makedirs(args.save_bodies, exist_ok=True)
            with open(os.path.join(args.save_bodies, "id_%s.bin" % oid), "wb") as f:
                f.write(body)
        if n == 0:
            time.sleep(args.interval)

    a, b = results[0], results[1]
    ka, kb = json_keys(a[5]), json_keys(b[5])
    if ka is None or kb is None:
        print("json keys: (非 JSON，跳过键比较)")
    elif ka == kb:
        print("json keys: same (%d 个)" % len(ka))
    else:
        print("json keys: only_in_%s=%s  only_in_%s=%s"
              % (a[0], sorted(set(ka) - set(kb)), b[0], sorted(set(kb) - set(ka))))
    print("length delta: %+d" % (b[2] - a[2]))

    if a[1] == 200 and b[1] == 200 and a[3] != b[3]:
        print("\n[判读] 两次都是 200 且内容不同 —— 若 B 的对象不属于你，")
        print("       这就是对象级越权的直接证据；务必再用全新会话做一次负对照。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
