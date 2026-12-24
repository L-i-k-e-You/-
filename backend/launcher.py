"""Windows user-level launcher. No credentials on command lines or URLs."""

import json
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import win32pipe as pipe

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend.control import IDLE, Center
from backend.platform_win import (
    BUILD,
    ROOT,
    USER,
    VERSION,
    api,
    checked,
    con,
    digest,
    encode,
    event,
    exclusive,
    file,
    lock_free,
    pywintypes,
    replace,
    restrict,
    security,
    stamp,
    uid,
)


def verify_installation():
    import sqlite3
    from importlib.metadata import version

    data = json.loads(checked(ROOT / "config/version.json").read_bytes())
    if (
        data["build"] != BUILD
        or data["python"] != sys.version.split()[0]
        or data["sqlite"] != sqlite3.sqlite_version
    ):
        raise ValueError("RUNTIME")
    if Path(sys.prefix) != ROOT / "runtime/venv":
        raise ValueError("ENV")
    for path, checksum in data["files"].items():
        if digest(checked(ROOT / path).read_bytes()) != checksum:
            raise ValueError("VERSION")
    for line in checked(ROOT / "config/requirements.txt").read_text().splitlines():
        package, expected = line.split("==")
        if version(package) != expected:
            raise ValueError("DEPENDENCY")


class Instance:
    def __init__(self, root):
        self.root = restrict(root)
        self.identity = digest(encode([str(root), USER, VERSION]))[:32]
        self.descriptor = checked(root / "instance.json")
        self.lock = root / "service.lock"
        self.name = r"\\.\pipe\Victorique-ML01-" + self.identity

    def call(self, command):
        record = json.loads(checked(self.descriptor).read_bytes())
        if (
            record["project"] != self.identity
            or record["protocol"] != VERSION
            or record["build"] != BUILD
        ):
            raise ValueError("INSTANCE")
        pipe.WaitNamedPipe(self.name, 1200)
        h = file.CreateFile(
            self.name,
            con.GENERIC_READ | con.GENERIC_WRITE,
            0,
            None,
            con.OPEN_EXISTING,
            0x00100000 | 0x00010000,
            None,
        )
        try:
            pid = pipe.GetNamedPipeServerProcessId(h)
            if pid != record["pid"]:
                raise ValueError("IDENTITY")
            proc = api.OpenProcess(0x1000, False, pid)
            try:
                if stamp(proc) != record["birth"]:
                    raise ValueError("IDENTITY")
                file.WriteFile(h, encode({"instance": record["instance"], "action": command}))
                deadline = time.monotonic() + 7
                while not pipe.PeekNamedPipe(h, 0)[1]:
                    if time.monotonic() >= deadline:
                        raise TimeoutError()
                    time.sleep(0.025)
                response = json.loads(file.ReadFile(h, 8192)[1])
                if response["instance"] != record["instance"]:
                    raise ValueError("IDENTITY")
                return response
            finally:
                proc.Close()
        finally:
            h.Close()

    def start(self, entry=None):
        mutex = event.CreateMutex(security(), False, "Global\\ML01-" + self.identity)
        try:
            if event.WaitForSingleObject(mutex, 12000) not in (0, 128):
                raise TimeoutError()
            try:
                if lock_free(self.lock):
                    args = entry or [sys.executable, "-I", "-B", str(checked(Path(__file__))), "--serve"]
                    subprocess.Popen(
                        args,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        cwd=ROOT,
                        close_fds=True,
                        creationflags=0x8 | subprocess.CREATE_NEW_PROCESS_GROUP,
                    )
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    try:
                        return self.call("status")
                    except (pywintypes.error, ValueError, KeyError, OSError):
                        time.sleep(0.12)
                raise TimeoutError()
            finally:
                event.ReleaseMutex(mutex)
        finally:
            mutex.Close()

    def serve(self, delay=0.65, *, center_type=Center):
        with exclusive(self.lock):
            try:
                verify_installation()
                import uvicorn

                from backend.api import Sessions, application

                center = center_type(self.root, delay)
                sessions = Sessions()
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
                sock.bind(("127.0.0.1", 0))
                host = "127.0.0.1:" + str(sock.getsockname()[1])
                app = application(center, sessions, host)
                config = uvicorn.Config(
                    app,
                    host="127.0.0.1",
                    port=0,
                    workers=1,
                    proxy_headers=False,
                    access_log=False,
                    log_config=None,
                    server_header=False,
                    ws="none",
                    lifespan="off",
                    timeout_graceful_shutdown=2,
                )
                server = uvicorn.Server(config)
                info = dict(
                    protocol=VERSION,
                    build=BUILD,
                    instance=center.instance,
                    project=self.identity,
                    pid=os.getpid(),
                    birth=stamp(api.GetCurrentProcess()),
                )
                h = pipe.CreateNamedPipe(
                    self.name,
                    pipe.PIPE_ACCESS_DUPLEX | pipe.FILE_FLAG_FIRST_PIPE_INSTANCE,
                    pipe.PIPE_TYPE_MESSAGE | pipe.PIPE_READMODE_MESSAGE | pipe.PIPE_REJECT_REMOTE_CLIENTS,
                    1,
                    8192,
                    4096,
                    1000,
                    security(),
                )
                replace(self.descriptor, info)

                def listen():
                    while not server.started and not server.should_exit:
                        time.sleep(0.03)
                    while not server.should_exit:
                        try:
                            try:
                                pipe.ConnectNamedPipe(h, None)
                            except pywintypes.error as e:
                                if e.winerror != 535:
                                    raise
                            request = json.loads(file.ReadFile(h, 1024)[1])
                            cmd = request.get("action")
                            if request.get("instance") != center.instance or cmd not in (
                                "open",
                                "status",
                                "yield",
                                "exit",
                            ):
                                continue
                            response = dict(instance=center.instance, url="http://" + host + "/")
                            if cmd == "open" and not center.closing:
                                response["code"] = sessions.issue()
                            if cmd in ("yield", "exit"):
                                if cmd == "exit":
                                    center.closing = True
                                try:
                                    op = center.yield_now()
                                    response["operation"] = op["operationId"]
                                    if center.thread:
                                        center.thread.join(4)
                                except Exception:
                                    center.fail_closed()
                            with center.lock:
                                t = center.task()
                                state = center.m["slot"]
                                ok = not center.unsafe and state in IDLE
                                response.update(
                                    slot=state,
                                    verified=ok,
                                    unsafe=center.unsafe,
                                    task=t and t["taskId"],
                                    phase=t and t["phase"],
                                    durable=t and t["durableStep"],
                                    release=center.m["release"],
                                    cursor=center.data.cursor(),
                                )
                            file.WriteFile(h, encode(response))
                            file.FlushFileBuffers(h)
                            if cmd == "exit":
                                server.should_exit = True
                        except Exception:
                            pass
                        finally:
                            try:
                                pipe.DisconnectNamedPipe(h)
                            except pywintypes.error:
                                pass

                threading.Thread(target=listen, daemon=True).start()
                try:
                    server.run(sockets=[sock])
                finally:
                    center.closing = True
                    center.inhibit.set()
                    if center.thread:
                        center.thread.join(4)
                    if center.worker:
                        center.fail_closed()
                    h.Close()
                    center.data.db.close()
            except Exception as exc:
                detail = (
                    str(exc)
                    if isinstance(exc, ValueError) and str(exc).isidentifier() and str(exc).isascii()
                    else type(exc).__name__
                )
                replace(self.root / "diagnostic.json", dict(at=time.time(), error=detail, build=BUILD))
                raise


def display(r, cmd):
    if cmd == "open":
        print("\n仅在下列本机页面输入配对码，120 秒内有效，仅用一次。")
        print(r["url"], "    配对码  ", r["code"])
        os.startfile(r["url"])
        return
    if r["task"]:
        print("任务", r["task"], "  最后完整点", r["durable"], "  事件", r["cursor"])
    if "operation" in r:
        print("操作", r["operation"])
    if r["verified"]:
        print("自检未占用资源。GPU 未使用。")
    else:
        print("占用中或结果待核，不能确认安全释放。")
    if r["release"]:
        rel = r["release"]
        print(
            "进程",
            "已释放" if rel["process"] else "待核",
            "  文件锁",
            "已释放" if rel["locks"] else "待核",
        )


def main():
    env = restrict(ROOT / "tmp" / "local")
    os.environ.update(TEMP=str(env), TMP=str(env))
    instance = Instance(restrict(ROOT / "state") / "ML01")
    if sys.argv[1:] == ["--serve"]:
        from backend.ml02_exec import ML02Center
        instance.serve(center_type=ML02Center)
        return
    if sys.argv[1:] == ["--backup"]:
        verify_installation()
        from backend.storage import Ledger, restore_copy

        with exclusive(instance.lock):
            if not (instance.root / "ledger.db").exists():
                raise ValueError()
            db = Ledger(instance.root)
            try:
                dest = restrict(ROOT / "backups") / ("ML01-" + uid())
                db.backup(dest)
                restore_copy(dest, restrict(ROOT / "tmp" / "restored") / dest.name)
                print("备份与独立还原核查完成", dest)
            finally:
                db.db.close()
        return
    print("维多利加研究中心    ML01 本地控制服务    无模型")
    if not lock_free(instance.lock):
        try:
            instance.call("status")
        except Exception:
            print("已有服务占用。若刚升级，请在原窗口按 4 安全退出旧版后再启动。")
            return
    else:
        verify_installation()
        instance.start()
        try:
            display(instance.call("open"), "open")
        except OSError:
            print("无法自动打开浏览器。可手动打开上面的本机地址，或按 3 立即让行。")
    while True:
        answer = input(
            "\n1 打开工作台并取配对码   2 查看运行状态   3 立即让行   4 安全退出中心   0 只关此窗口\n请选择  "
        ).strip()
        if answer == "0":
            return
        cmd = {"1": "open", "2": "status", "3": "yield", "4": "exit"}.get(answer)
        if not cmd:
            continue
        try:
            display(instance.call(cmd), cmd)
            if cmd == "exit":
                end = time.monotonic() + 5
                while not lock_free(instance.lock) and time.monotonic() < end:
                    time.sleep(0.1)
                print("服务已关闭。" if lock_free(instance.lock) else "服务退出待核。")
                input("按回车关闭启动器。")
                return
        except Exception:
            print("结果待核。请核实本机实例，不要重复开始。")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        if "--serve" in sys.argv:
            raise
        if isinstance(exc, ValueError) and str(exc) == "VERSION":
            print("程序文件与交付清单不一致。请使用同版程序包恢复，保留 state，不要重建清单。")
            sys.exit(1)
        print("未能核实实例或账本，已停止操作。请保留 state 目录，检查版本、占用及诊断记录。")
        sys.exit(1)
