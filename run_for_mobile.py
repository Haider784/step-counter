import flet as ft
from main_flet import main
import socket

# Helper to find local IP
def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # doesn't even have to be reachable
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

if __name__ == "__main__":
    ip = get_local_ip()
    port = 8080
    print(f"Starting Web Server...")
    print(f"--------------------------------------------------")
    print(f"ON YOUR MOBILE, OPEN THIS URL: http://{ip}:{port}")
    print(f"--------------------------------------------------")
    
    # Run as web app, hosted on all interfaces
    ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=port, host="0.0.0.0")
