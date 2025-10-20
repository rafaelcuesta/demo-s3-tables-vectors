# prepare_dataset.py
import pandas as pd
import boto3
from io import StringIO

def download_sample_data():
    """Baixa sample do dataset público da Amazon"""
    
    # Dataset público da AWS
    s3 = boto3.client('s3')
    
    # Amazon Reviews Dataset (já está no S3 público)
    public_bucket = 'amazon-reviews-pds'
    key = 'parquet/product_category=Electronics/part-00000-495c48e6-96d6-4650-aa65-3c36a3516ddd.c000.snappy.parquet'
    
    print("📥 Baixando sample do dataset...")
    
    # Baixa arquivo
    obj = s3.get_object(Bucket=public_bucket, Key=key)
    df = pd.read_parquet(obj['Body'])
    
    # Pega apenas 1000 reviews para a demo
    df_sample = df.head(1000)
    
    # Seleciona colunas relevantes
    df_clean = df_sample[[
        'product_id', 
        'product_title', 
        'review_body', 
        'star_rating',
        'helpful_votes',
        'review_date'
    ]].copy()
    
    # Remove nulos
    df_clean = df_clean.dropna(subset=['review_body', 'product_title'])
    
    print(f"✅ Dataset preparado: {len(df_clean)} reviews")
    print(f"📊 Produtos únicos: {df_clean['product_id'].nunique()}")
    
    return df_clean

def save_to_csv(df, filename='sample_reviews.csv'):
    """Salva dataset local para upload"""
    df.to_csv(filename, index=False)
    print(f"💾 Arquivo salvo: {filename}")
    return filename

if __name__ == "__main__":
    # Prepara dados
    df = download_sample_data()
    
    # Salva localmente
    filename = save_to_csv(df)
    
    # Mostra preview
    print("\n📋 Preview dos dados:")
    print(df.head())
    print("\n📈 Estatísticas:")
    print(df.describe())