#!/usr/bin/env python3
"""把反编译后的 Magisk APK 改成 KernelSU 的观感（资源级换肤）。

用法：python3 patch.py <反编译目录>
"""
import pathlib
import sys

R = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "magisk_src")

KSU_FG = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">

    <group
        android:scaleX="0.135"
        android:scaleY="0.135">
        <path
            android:pathData="M 259 259 H 541 V 541 H 259 V 259 Z"
            android:strokeWidth="18"
            android:strokeColor="@color/ic_launcher_foreground" />
        <path
            android:fillColor="@color/ic_launcher_foreground"
            android:pathData="M 257 257 H 407 V 407 H 257 V 257 Z" />
        <path
            android:fillColor="@color/ic_launcher_foreground"
            android:pathData="M 393 393 H 543 V 543 H 393 V 393 Z" />
    </group>
</vector>
"""

LAUNCHER = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
    <monochrome android:drawable="@drawable/ic_launcher_monochrome" />
</adaptive-icon>
"""


def write(rel, text):
    p = R / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    print("wrote", rel)


def main():
    # 1. KSU 图形
    for name in ("ic_launcher_foreground", "ic_launcher_monochrome"):
        write(f"res/drawable/{name}.xml", KSU_FG)
    for name in ("ic_magisk_padded", "ic_magisk", "ic_magisk_outline"):
        write(f"res/drawable/{name}.xml", KSU_FG)
    write("res/drawable-v26/ic_launcher.xml", LAUNCHER)

    # 2. 配色：白底 + 深色前景 + 浅灰 splash
    for rel in ("res/values/colors.xml", "res/values-night/colors.xml"):
        f = R / rel
        if not f.exists():
            continue
        s = f.read_text()
        s = (
            s.replace("#ff00af9c", "#ffffffff")
            .replace("#00AF9C", "#FFFFFF")
            .replace("#ff00796b", "#ff1e110d")
            .replace("#e0e0e0", "#f5f5f5")
        )
        if "ic_launcher_foreground" not in s:
            s = s.replace(
                "</resources>",
                '    <color name="ic_launcher_foreground">#ff1e110d</color>\n</resources>',
            )
        f.write_text(s)
        print("patched", rel)

    # 3. public.xml 注册新颜色
    pub = R / "res/values/public.xml"
    if pub.exists():
        p = pub.read_text()
        if 'name="ic_launcher_foreground"' not in p:
            p = p.replace(
                '<public type="color" name="ic_launcher_background" id="0x7f060060" />',
                '<public type="color" name="ic_launcher_background" id="0x7f060060" />\n'
                '    <public type="color" name="ic_launcher_foreground" id="0x7f0600ff" />',
            )
            pub.write_text(p)
            print("patched public.xml")

    # 4. 应用名
    m = R / "AndroidManifest.xml"
    ms = m.read_text()
    ms = ms.replace('android:label="Magisk"', 'android:label="KernelSU"')
    m.write_text(ms)
    print("patched AndroidManifest.xml")

    # 5. 文案
    for rel in ("res/values/strings.xml", "res/values-zh-rCN/strings.xml"):
        f = R / rel
        if not f.exists():
            continue
        s = f.read_text()
        s = s.replace("Magisk", "KernelSU").replace("面具", "KernelSU")
        f.write_text(s)
        print("patched", rel)


if __name__ == "__main__":
    main()
