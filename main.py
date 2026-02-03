from monitor import DownloadMonitor

if __name__ == "__main__":
    try:
        monitor = DownloadMonitor()
        print("Запуск мониторинга скачиваний Steam...")
        monitor.monitor()
    except Exception as e:
        print(f"Ошибка: {e}")