#!/usr/bin/env python3
"""Generate or edit images with a hosted image model. Standard library only.

Providers (picked automatically from whichever key is set, or with --provider):
    openai   OPENAI_API_KEY                   default model gpt-image-2
    gemini   GEMINI_API_KEY or GOOGLE_API_KEY  default model gemini-3.1-flash-image

Override the model with --model or the IMAGE_MODEL environment variable. Model names
change often; if a call fails with "model not found", check the provider's model list.

Usage:
    python3 generate.py "prompt" -o out/hero.png
    python3 generate.py "prompt" -o out/hero.png --aspect 16:9 --n 3 --quality high
    python3 generate.py "make the sky dusk, keep everything else" --edit photo.png -o out/dusk.png
    python3 generate.py --prompt-file prompt.txt -o out/a.png

Each image is saved with a sidecar <name>.json recording the prompt, provider, model and
settings, so the image can be regenerated or credited later.
"""

import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path

DEFAULTS = {"openai": "gpt-image-2", "gemini": "gemini-3.1-flash-image"}
OPENAI_SIZES = {"1:1": "1024x1024", "3:2": "1536x1024", "16:9": "1536x1024", "4:3": "1536x1024",
                "2:3": "1024x1536", "9:16": "1024x1536", "3:4": "1024x1536"}


def post(url, body, headers):
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"error: HTTP {e.code} from {url.split('?')[0]}\n{e.read().decode(errors='replace')[:2000]}")


def multipart(fields, files):
    boundary = uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for k, path in files:
        mime = mimetypes.guess_type(path)[0] or "image/png"
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{Path(path).name}"\r\n'
                     f"Content-Type: {mime}\r\n\r\n".encode() + Path(path).read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def openai(args, model):
    key = os.environ["OPENAI_API_KEY"]
    size = args.size or OPENAI_SIZES.get(args.aspect, "auto")
    fields = {"model": model, "prompt": args.prompt, "n": str(args.n), "size": size}
    if args.quality:
        fields["quality"] = args.quality
    if args.background:
        fields["background"] = args.background
    if args.edit:
        body, ctype = multipart(fields, [("image[]", p) for p in args.edit] + ([("mask", args.mask)] if args.mask else []))
        data = post("https://api.openai.com/v1/images/edits", body, {"Authorization": f"Bearer {key}", "Content-Type": ctype})
    else:
        fields["n"] = args.n
        data = post("https://api.openai.com/v1/images/generations", json.dumps(fields).encode(),
                    {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    out = []
    for item in data.get("data", []):
        if item.get("b64_json"):
            out.append(base64.b64decode(item["b64_json"]))
        elif item.get("url"):
            with urllib.request.urlopen(item["url"], timeout=120) as r:
                out.append(r.read())
    return out, {"size": size, "revised_prompt": [d.get("revised_prompt") for d in data.get("data", [])]}


def gemini(args, model):
    key = os.environ.get("GEMINI_API_KEY") or os.environ["GOOGLE_API_KEY"]
    parts = [{"text": args.prompt}]
    for p in args.edit or []:
        mime = mimetypes.guess_type(p)[0] or "image/png"
        parts.append({"inline_data": {"mime_type": mime, "data": base64.b64encode(Path(p).read_bytes()).decode()}})
    config = {"responseModalities": ["IMAGE"]}
    if args.aspect:
        config["imageConfig"] = {"aspectRatio": args.aspect}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    out, notes = [], []
    for _ in range(args.n):  # one image per call
        data = post(url, json.dumps({"contents": [{"parts": parts}], "generationConfig": config}).encode(),
                    {"x-goog-api-key": key, "Content-Type": "application/json"})
        for cand in data.get("candidates", []):
            for part in cand.get("content", {}).get("parts", []):
                blob = part.get("inline_data") or part.get("inlineData")
                if blob:
                    out.append(base64.b64decode(blob["data"]))
                elif part.get("text"):
                    notes.append(part["text"])
        if not data.get("candidates"):
            notes.append(json.dumps(data.get("promptFeedback", data))[:500])
    return out, {"aspect": args.aspect, "model_notes": notes}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt", nargs="?", help="the prompt (or use --prompt-file)")
    ap.add_argument("--prompt-file")
    ap.add_argument("-o", "--out", required=True, help="output .png path; with --n > 1, -1, -2 ... are appended")
    ap.add_argument("--provider", choices=["openai", "gemini"])
    ap.add_argument("--model")
    ap.add_argument("--n", type=int, default=1, help="number of variants (default 1)")
    ap.add_argument("--aspect", help="aspect ratio such as 1:1, 16:9, 3:2, 4:3, 2:3, 9:16")
    ap.add_argument("--size", help="OpenAI only: exact size such as 1536x1024 (overrides --aspect)")
    ap.add_argument("--quality", choices=["low", "medium", "high", "auto"], help="OpenAI only")
    ap.add_argument("--background", choices=["transparent", "opaque", "auto"], help="OpenAI only")
    ap.add_argument("--edit", nargs="+", metavar="IMAGE", help="reference/input image(s) to edit or draw from")
    ap.add_argument("--mask", help="OpenAI only: PNG mask, transparent where the edit goes")
    args = ap.parse_args()

    if args.prompt_file:
        args.prompt = Path(args.prompt_file).read_text(encoding="utf-8").strip()
    if not args.prompt:
        ap.error("give a prompt or --prompt-file")

    provider = args.provider
    if not provider:
        if os.environ.get("OPENAI_API_KEY"):
            provider = "openai"
        elif os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
            provider = "gemini"
        else:
            sys.exit("error: no image API key found. Set OPENAI_API_KEY or GEMINI_API_KEY, or make the image in code "
                     "instead (SVG, canvas-design, algorithmic-art).")
    model = args.model or os.environ.get("IMAGE_MODEL") or DEFAULTS[provider]

    images, extra = (openai if provider == "openai" else gemini)(args, model)
    if not images:
        sys.exit(f"error: the model returned no image. Details: {json.dumps(extra)[:1000]}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    for i, img in enumerate(images, 1):
        path = out if len(images) == 1 else out.with_name(f"{out.stem}-{i}{out.suffix}")
        path.write_bytes(img)
        meta = {"prompt": args.prompt, "provider": provider, "model": model, "n": args.n, "quality": args.quality,
                "edit_inputs": args.edit, "created": datetime.now(timezone.utc).isoformat(timespec="seconds"), **extra}
        path.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
