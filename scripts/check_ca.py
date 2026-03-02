import pandas as pd

erp = pd.read_excel("data/raw/Fichier_erp.xlsx")
liaison = pd.read_excel("data/raw/fichier_liaison.xlsx")
web = pd.read_excel("data/raw/Fichier_web.xlsx")

# Nettoyage ERP
erp_clean = erp.drop_duplicates(subset=['product_id'])
print(f"ERP clean: {len(erp_clean)} lignes")

# Nettoyage Web
web_clean = web.dropna(subset=['sku'])
print(f"Web après suppression NaN: {len(web_clean)} lignes")
web_clean = web_clean.drop_duplicates(subset=['sku'])
print(f"Web après dédoublonnage: {len(web_clean)} lignes")

# Jointure
merged = erp_clean.merge(liaison, on='product_id', how='inner')
merged = merged.dropna(subset=['id_web'])
merged['id_web'] = merged['id_web'].astype(str)
web_clean['sku'] = web_clean['sku'].astype(str)
merged = merged.merge(web_clean, left_on='id_web', right_on='sku', how='inner')
print(f"Fusion: {len(merged)} lignes")

# CA
merged['ca'] = merged['price'] * merged['total_sales']
ca_total = merged['ca'].sum()
print(f"\nCA total: {round(ca_total, 2)} euros")

# Vérification prix négatifs
print(f"\nPrix négatifs: {len(merged[merged['price'] < 0])}")
print(merged[merged['price'] < 0][['product_id', 'price', 'total_sales', 'ca']])
