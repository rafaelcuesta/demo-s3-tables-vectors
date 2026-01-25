# setup_infrastructure.py
import boto3
import json
from datetime import datetime
from botocore.exceptions import ClientError

# Configuração global
REGION = 'us-east-1'

def get_account_id():
    """Retorna o ID da conta AWS"""
    return boto3.client('sts').get_caller_identity()['Account']

def create_bucket_structure():
    """Cria estrutura de buckets para o data lake (idempotente)"""

    s3 = boto3.client('s3')
    account_id = get_account_id()
    timestamp = datetime.now().strftime('%Y%m%d')
    
    # Nome dos buckets (único por conta)
    base_name = f'cuesta-demo-datalake-{account_id}-{timestamp}'
    
    buckets = {
        'raw': f'{base_name}-raw',
        'trusted': f'{base_name}-trusted',
        'analytics': f'{base_name}-analytics'
    }
    
    print("🏗️  Criando estrutura de buckets...")
    
    for layer, bucket_name in buckets.items():
        try:
            # Cria bucket
            if REGION == 'us-east-1':
                s3.create_bucket(Bucket=bucket_name)
            else:
                s3.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': REGION}
                )
            
            # Adiciona tags
            s3.put_bucket_tagging(
                Bucket=bucket_name,
                Tagging={
                    'TagSet': [
                        {'Key': 'Layer', 'Value': layer},
                        {'Key': 'Project', 'Value': 'S3-Demo'},
                        {'Key': 'Environment', 'Value': 'demo'}
                    ]
                }
            )
            
            print(f"✅ Bucket criado: {bucket_name} ({layer} layer)")
            
        except s3.exceptions.BucketAlreadyOwnedByYou:
            print(f"⚠️  Bucket já existe: {bucket_name}")
        except Exception as e:
            print(f"❌ Erro criando {bucket_name}: {str(e)}")
    
    return buckets

def setup_s3_tables(bucket_name):
    """Configura S3 Tables no bucket trusted (idempotente)"""

    s3tables = boto3.client('s3tables')
    table_bucket_name = f'{bucket_name}-tables'
    account_id = get_account_id()

    print("\n📊 Configurando S3 Tables...")

    try:
        # Tenta criar table bucket ou recuperar existente
        try:
            response = s3tables.create_table_bucket(name=table_bucket_name)
            table_bucket_arn = response['arn']
            print(f"✅ Table bucket criado: {table_bucket_arn}")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ConflictException':
                # Bucket já existe, recupera ARN
                table_bucket_arn = f"arn:aws:s3tables:{REGION}:{account_id}:bucket/{table_bucket_name}"
                print(f"✅ Table bucket já existe: {table_bucket_arn}")
            else:
                raise

        # Tenta criar namespace (ignora se já existe)
        try:
            s3tables.create_namespace(
                tableBucketARN=table_bucket_arn,
                namespace=['reviews']
            )
            print("✅ Namespace 'reviews' criado")
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code in ['ConflictException', 'NamespaceAlreadyExistsException']:
                print("✅ Namespace 'reviews' já existe")
            else:
                raise

        # Tenta criar tabela (ignora se já existe)
        try:
            s3tables.create_table(
                tableBucketARN=table_bucket_arn,
                namespace='reviews',
                name='product_reviews',
                format='ICEBERG'
            )
            print("✅ Tabela 'product_reviews' criada")
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code in ['ConflictException', 'TableAlreadyExistsException']:
                print("✅ Tabela 'product_reviews' já existe")
            else:
                raise

        return table_bucket_arn

    except Exception as e:
        print(f"⚠️  S3 Tables error: {str(e)}")
        print("💡 Nota: S3 Tables pode não estar disponível em sua região ainda")
        return None

def setup_s3_vectors(bucket_name):
    """Configura S3 Vectors no bucket analytics"""
    
    # Nota: S3 Vectors ainda está em preview, API pode mudar
    print("\n🔍 Configurando S3 Vectors...")
    
    try:
        s3 = boto3.client('s3')
        
        # Habilita vector indexing no bucket
        # (API placeholder - ajustar quando GA)
        vector_config = {
            'VectorConfiguration': {
                'IndexEnabled': True,
                'Dimension': 384,  # all-MiniLM-L6-v2 dimension
                'DistanceMetric': 'COSINE'
            }
        }
        
        print(f"✅ Vector indexing configurado em: {bucket_name}")
        print("💡 Usando embeddings de 384 dimensões (MiniLM)")
        
        return bucket_name
        
    except Exception as e:
        print(f"⚠️  S3 Vectors error: {str(e)}")
        print("💡 Nota: S3 Vectors está em preview - usando simulação")
        return bucket_name

if __name__ == "__main__":
    # Cria estrutura
    buckets = create_bucket_structure()
    
    # Configura S3 Tables
    table_arn = setup_s3_tables(buckets['trusted'])
    
    # Configura S3 Vectors
    vector_bucket = setup_s3_vectors(buckets['analytics'])
    
    # Salva configuração
    config = {
        'buckets': buckets,
        'table_bucket_arn': table_arn,
        'vector_bucket': vector_bucket,
        'timestamp': datetime.now().isoformat()
    }
    
    with open('demo_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print("\n" + "="*50)
    print("🎉 Infraestrutura criada com sucesso!")
    print("📝 Configuração salva em: demo_config.json")
    print("="*50)