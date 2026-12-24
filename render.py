

import json
import os
import subprocess

def create_video():
    with open("haberler.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    print("MY Sports Digital video hazırlığı başladı.")
    print("Haber sayısı:", len(data["haberler"]))

if __name__ == "__main__":
    create_video()
