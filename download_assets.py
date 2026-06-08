import os
import gdown

ASSETS = {
    "models/als_model.npz": "1m1GoL5pph3KmsGYkjpz1Rkrvf0ZkOwg0",
    "models/catboost_ranker.cbm": "1x-5C7chs99je6HTjz_EoA4I9Kgw9BnYd",
    "models/mappings.pkl": "18p5WG3EDjhgrT9kcK-raEyS8T_L980uX",
    "data/processed/anime_features.csv": "1P5slmYFbEm6l7lZ0tEB-ZSyPeqACfcXa",
    "data/processed/anime_names.csv": "18d9yGzgtrX4ZNsF9lKzBliTOq1iwRQTX",
    "data/processed/user_features.csv": "1VOX7tecif5wdEr11lx_U3g8Gx30uobuG",
    "data/raw/anime.csv": "1V5DxWZpbHbLxMo20mO4YJIFn3DkL22NO",
    "data/raw/ratings.csv": "1qDesYohgc8XltpDIJsy1faycSbsfFIMJ"
}

def download_assets():
    print("Загрузка весов моделей и данных...")

    for file_path, file_id in ASSETS.items():
        if os.path.exists(file_path):
            print(f"✅ Файл {file_path} уже существует. Пропускаем.")
            continue
        print(f"⬇️ Скачиваем {file_path}...")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        try:
            gdown.download(id=file_id, output=file_path, quiet=False, use_cookies=False)
        except Exception as e:
            print(f"❌ Ошибка при скачивании. Повторите попытку.")

if __name__ == "__main__":
    download_assets()