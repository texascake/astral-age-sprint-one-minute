"""Astral Age Sprint entrypoint.

Copies the pre-made keyframes sheet (keyframes.jpg) to the output
directory as entry.png and prints its path. Standard library only.
The video itself (video.mp4) was built before entry by the author's
own program on their own machine; the sandbox has no video tools.
"""
import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.jpg")


def main() -> None:
    if not os.path.isfile(SRC):
        raise FileNotFoundError(f"keyframes sheet missing: {SRC}")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    # Gate caps: entry.png must be at most 1024x1024 and 1 MiB.
    # keyframes.jpg is 1004x886 and ~360 KB, inside both caps.
    print(dst)


if __name__ == "__main__":
    main()
