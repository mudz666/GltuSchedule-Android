"""Read the Android version at both ends of a push, including multi-commit pushes."""
import os
import re
import subprocess

BUILD = "app-android/app/build.gradle.kts"


def version_at(ref):
    source = subprocess.check_output(["git", "show", f"{ref}:{BUILD}"], text=True)
    name, = re.findall(r'^\s*versionName\s*=\s*"(\d+\.\d+\.\d+)"\s*$', source, re.M)
    code, = re.findall(r"^\s*versionCode\s*=\s*(\d+)\s*$", source, re.M)
    return name, int(code)


name, code = version_at("HEAD")
if os.environ["GITHUB_EVENT_NAME"] == "push":
    before = os.environ["BEFORE"]
    if before != "0" * 40:
        old_name, old_code = version_at(before)
        if (name, code) == (old_name, old_code):
            print("版本未变，跳过发布")
            raise SystemExit(0)
        if code <= old_code or tuple(map(int, name.split("."))) <= tuple(map(int, old_name.split("."))):
            raise SystemExit("请同时递增 versionName 和 versionCode，确保可覆盖升级且标签唯一")

with open(os.environ["GITHUB_OUTPUT"], "a") as output:
    print(f"version={name}", file=output)
    print(f"code={code}", file=output)
