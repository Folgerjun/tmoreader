"""老板键:瞬间替换屏幕成假构建/git 输出。"""
from __future__ import annotations

import random
from rich.text import Text


MAVEN_BUILD = """\
[INFO] Scanning for projects...
[INFO]
[INFO] -----------------------< com.duliday:wechat-common >-----------------------
[INFO] Building wechat-common 1.0.3
[INFO] --------------------------------[ jar ]---------------------------------
[INFO]
[INFO] --- maven-resources-plugin:3.2.0:resources (default-resources) @ wechat-common ---
[INFO] Using 'UTF-8' encoding to copy filtered resources.
[INFO] Copying 14 resources
[INFO]
[INFO] --- maven-compiler-plugin:3.8.1:compile (default-compile) @ wechat-common ---
[INFO] Changes detected - recompiling the module!
[INFO] Compiling 142 source files to D:\\workspace\\wechat-common\\target\\classes
[INFO]
[INFO] --- maven-surefire-plugin:2.22.2:test (default-test) @ wechat-common ---
[INFO]
[INFO] -------------------------------------------------------
[INFO]  T E S T S
[INFO] -------------------------------------------------------
[INFO] Running com.duliday.wechatutil.MenuTest
[INFO] Tests run: 12, Failures: 0, Errors: 0, Skipped: 0
[INFO] Running com.duliday.wechatutil.TokenTest
[INFO] Tests run: 8,  Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] Results:
[INFO]
[INFO] Tests run: 20, Failures: 0, Errors: 0, Skipped: 0
[INFO]
[INFO] BUILD SUCCESS
[INFO] ------------------------------------------------------------------------
[INFO] Total time:  23.451 s
[INFO] Finished at: 2026-04-30T14:32:08+08:00
[INFO] ------------------------------------------------------------------------
"""

NPM_INSTALL = """\
npm WARN deprecated [email protected]: this library is no longer supported
npm WARN deprecated [email protected]: Glob versions prior to v9 are no longer supported

added 1432 packages, and audited 1433 packages in 28s

187 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
"""

GIT_LOG = """\
commit 9a31fb7c0d1e2f3a4b5c6d7e8f9012345abcdef0 (HEAD -> main, origin/main)
Author: Tom <[email protected]>
Date:   Wed Apr 30 14:31:42 2026 +0800

    fix: handle null user in token cache

commit 7e2c1ab4d5f6e7d8c9b0a1b2c3d4e5f60718293a
Author: Tom <[email protected]>
Date:   Wed Apr 30 11:22:04 2026 +0800

    refactor: extract MenuService

commit 1b2c3d4e5f60718293a4b5c6d7e8f90123456789
Author: Lily <[email protected]>
Date:   Tue Apr 29 19:48:11 2026 +0800

    feat: add fission qr code mapper
"""

DOCKER_BUILD = """\
[+] Building 18.3s (12/12) FINISHED
 => [internal] load build definition from Dockerfile                       0.0s
 => => transferring dockerfile: 384B                                       0.0s
 => [internal] load .dockerignore                                          0.0s
 => [1/7] FROM docker.io/library/openjdk:8-jre-alpine                      0.0s
 => [2/7] WORKDIR /app                                                     0.1s
 => [3/7] COPY target/wechat-common.jar app.jar                            0.2s
 => [4/7] RUN addgroup -S app && adduser -S app -G app                     0.6s
 => exporting to image                                                     0.8s
 => => exporting layers                                                    0.8s
 => => writing image sha256:a7b3...                                        0.0s
 => => naming to docker.io/library/wechat-common:1.0.3                     0.0s
"""

POOL = [MAVEN_BUILD, NPM_INSTALL, GIT_LOG, DOCKER_BUILD]


def random_boss_screen() -> Text:
    text = random.choice(POOL)
    out = Text()
    for line in text.splitlines():
        if line.startswith("[ERROR"):
            out.append(line + "\n", style="bold red")
        elif line.startswith("[WARN") or line.startswith("npm WARN"):
            out.append(line + "\n", style="yellow")
        elif line.startswith("[INFO]"):
            out.append(line + "\n", style="bright_blue")
        elif line.startswith("commit "):
            out.append(line + "\n", style="bold yellow")
        elif line.startswith("Author:") or line.startswith("Date:"):
            out.append(line + "\n", style="grey62")
        elif line.startswith(" =>"):
            out.append(line + "\n", style="cyan")
        else:
            out.append(line + "\n", style="grey85")
    return out
