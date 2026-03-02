import pandas as pd

# === Chargement des 3 fichiers ===
erp = pd.read_excel("data/raw/Fichier_erp.xlsx")
liaison = pd.read_excel("data/raw/fichier_liaison.xlsx")
web = pd.read_excel("data/raw/Fichier_web.xlsx")

# === 1. FICHIER ERP ===
print("=" * 60)
print("FICHIER ERP")
print("=" * 60)
print(f"Shape : {erp.shape}")
print(f"\nColonnes : {list(erp.columns)}")
print(f"\nTypes :\n{erp.dtypes}")
print(f"\nValeurs manquantes :\n{erp.isnull().sum()}")
print(f"\nDoublons : {erp.duplicated().sum()}")
print(f"\nAperçu :")
print(erp.head(10))
print(f"\nStats descriptives :\n{erp.describe()}")

# === 2. FICHIER LIAISON ===
print("\n" + "=" * 60)
print("FICHIER LIAISON")
print("=" * 60)
print(f"Shape : {liaison.shape}")
print(f"\nColonnes : {list(liaison.columns)}")
print(f"\nTypes :\n{liaison.dtypes}")
print(f"\nValeurs manquantes :\n{liaison.isnull().sum()}")
print(f"\nDoublons : {liaison.duplicated().sum()}")
print(f"\nAperçu :")
print(liaison.head(10))

# === 3. FICHIER WEB ===
print("\n" + "=" * 60)
print("FICHIER WEB")
print("=" * 60)
print(f"Shape : {web.shape}")
print(f"\nColonnes : {list(web.columns)}")
print(f"\nTypes :\n{web.dtypes}")
print(f"\nValeurs manquantes :\n{web.isnull().sum()}")
print(f"\nDoublons : {web.duplicated().sum()}")
print(f"\nAperçu :")
print(web.head(10))
print(f"\nStats descriptives :\n{web.describe()}")
