"""CapCap Studio UI Entrypoint (non-invasive wrapper around ui/gui.py).

Run this file (or ``run_studio_client.bat``) to launch CapCap with the
Studio Dark UI, slim NLE topbar, resizable workspace splitter, frame-step
controls, 9:16 Safe Zone guide, and upgraded Timeline playhead/zoom slider —
without modifying any upstream CapCap files.
"""

from __future__ import annotations

import multiprocessing
import os
import sys

_UI_PATH = os.path.dirname(os.path.abspath(__file__))
if _UI_PATH not in sys.path:
    sys.path.append(_UI_PATH)
_PROJECT_ROOT = os.path.abspath(os.path.join(_UI_PATH, ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.append(_PROJECT_ROOT)
_APP_PATH = os.path.join(_PROJECT_ROOT, "app")
if _APP_PATH not in sys.path:
    sys.path.append(_APP_PATH)

if __name__ == "__main__":
    multiprocessing.freeze_support()

    # Pass through worker entrypoints identically to ui/gui.py
    if "--queue-worker" in sys.argv or os.getenv("CAPCAP_RUN_QUEUE_WORKER") == "1":
        from queue_worker import main as queue_worker_main
        queue_worker_main()
        raise SystemExit(0)

    if "--worker-server" in sys.argv or os.getenv("CAPCAP_RUN_REMOTE_API_SERVER") == "1":
        from remote_api_server import main as remote_api_server_main
        remote_api_server_main()
        raise SystemExit(0)

    from PySide6.QtWidgets import QApplication
    import gui as base_gui
    import studio_ui

    base_gui._set_windows_app_user_model_id()
    if not base_gui._acquire_single_instance():
        raise SystemExit(0)
    if not base_gui._manage_child_processes():
        print("[Cleanup] Windows could not enable automatic child-process cleanup.", file=sys.stderr)

    app_root = base_gui._app_root()
    base_gui._bootstrap_env(app_root)
    os.chdir(app_root)
    runtime_logs = base_gui._capture_runtime_output()

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    base_gui.apply_application_dark_theme(app)

    # Install non-invasive Studio UI hooks BEFORE any editor window is created
    studio_ui.install_studio_hooks()

    from runtime_paths import asset_path
    from utils.display_utils import build_contrasting_window_icon, install_dialog_icon_filter

    app_icon_path = asset_path("capcap.ico")
    if not os.path.exists(app_icon_path):
        app_icon_path = asset_path("capcap.png")
    if os.path.exists(app_icon_path):
        app.setWindowIcon(build_contrasting_window_icon(app_icon_path, is_dark_bg=False))
        install_dialog_icon_filter(app, app_icon_path)

    from views.launcher import LauncherWindow, show_launcher

    video_path = show_launcher(None)
    if not video_path:
        os._exit(0)

    LauncherWindow.add_recent(None, video_path)

    window = base_gui.launch_editor_for_video(video_path, runtime_logs)
    studio_ui.apply_studio_ui(window)
    exit_code = app.exec()
    os._exit(exit_code)
