#!/usr/bin/env python3
"""
Preparação do Dataset TSE - Eleições Municipais 2024
Leitura de arquivo ZIP local
"""

import pandas as pd
import zipfile
import io
from pathlib import Path
import chardet

class TSEDatasetPreparer:
    """Prepara dados do TSE para a demo"""
    
    # Arquivo ZIP na pasta local
    ZIP_FILE = "votacao_candidato_munzona_2024.zip"
    
    ESTADOS = {
        'RR': 'Roraima',
        'AC': 'Acre', 
        'AP': 'Amapá',
        'RO': 'Rondônia',
        'TO': 'Tocantins'
    }
    
    def __init__(self, data_dir='data', output_dir='data'):
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Caminho completo do arquivo ZIP
        self.zip_path = self.data_dir / self.ZIP_FILE
        
        if not self.zip_path.exists():
            print(f"⚠️  Arquivo não encontrado: {self.zip_path}")
    
    def extract_state_data(self, uf):
        """Extrai dados de um estado específico do ZIP local"""
        print(f"📂 Extraindo dados de {self.ESTADOS.get(uf, uf)}...")
        
        if not self.zip_path.exists():
            print(f"   ❌ Arquivo ZIP não encontrado: {self.zip_path}")
            return None
        
        try:
            with zipfile.ZipFile(self.zip_path, 'r') as z:
                # Lista todos os arquivos no ZIP
                all_files = z.namelist()
                
                # Procura arquivo CSV do estado
                csv_files = [f for f in all_files 
                            if f.endswith('.csv') and uf in f.upper()]
                
                if not csv_files:
                    # Se não encontra com o estado, pega o primeiro CSV
                    csv_files = [f for f in all_files if f.endswith('.csv')]
                
                if csv_files:
                    csv_file = csv_files[0]
                    print(f"   📄 Arquivo encontrado: {csv_file}")
                    
                    # Lê CSV
                    with z.open(csv_file) as f:
                        # Detecta encoding
                        raw_data = f.read()
                        encoding = chardet.detect(raw_data)['encoding']
                        
                        # Lê com pandas
                        df = pd.read_csv(
                            io.BytesIO(raw_data),
                            sep=';',
                            encoding=encoding,
                            dtype=str  # Tudo como string inicialmente
                        )
                        
                        print(f"   ✅ {len(df)} registros carregados de {uf}")
                        return df
                else:
                    print(f"   ⚠️  Nenhum arquivo CSV encontrado para {uf}")
                    return None
            
        except Exception as e:
            print(f"   ❌ Erro ao extrair {uf}: {str(e)}")
            return None
    
    def create_sample_dataset(self, num_states=2):
        """Cria dataset de exemplo com alguns estados"""
        print("\n🗳️  PREPARANDO DATASET TSE 2024")
        print("="*60)
        print(f"📍 Lendo arquivo: {self.zip_path}\n")
        
        all_data = []
        
        # Extrai dados de alguns estados
        states_to_extract = list(self.ESTADOS.keys())[:num_states]
        
        for uf in states_to_extract:
            df = self.extract_state_data(uf)
            if df is not None:
                all_data.append(df)
        
        if not all_data:
            print("❌ Nenhum dado foi extraído com sucesso")
            return None
        
        # Combina todos os estados
        df_combined = pd.concat(all_data, ignore_index=True)
        
        print(f"\n📊 Dataset combinado: {len(df_combined)} registros")
        print(f"   Estados: {', '.join(states_to_extract)}")
        
        return df_combined
    
    def clean_and_prepare(self, df):
        """Limpa e prepara dados para a demo"""
        print("\n🧹 Limpando e preparando dados...")
        
        # Remove colunas desnecessárias para a demo
        important_cols = [
            'ANO_ELEICAO',
            'NM_TIPO_ELEICAO',
            'NR_TURNO',
            'SG_UF',
            'NM_UE',
            'NM_MUNICIPIO',
            'DS_CARGO',
            'NR_CANDIDATO',
            'NM_CANDIDATO',
            'NM_URNA_CANDIDATO',
            'DS_SITUACAO_CANDIDATURA',
            'SG_PARTIDO',
            'NM_PARTIDO',
            'NM_FEDERACAO',
            'NM_COLIGACAO',
            'DS_COMPOSICAO_COLIGACAO',
            'QT_VOTOS_NOMINAIS',
            'DS_SIT_TOT_TURNO'
        ]
        
        # Seleciona apenas colunas que existem
        available_cols = [col for col in important_cols if col in df.columns]
        df_clean = df[available_cols].copy()
        
        # Converte tipos
        if 'QT_VOTOS_NOMINAIS' in df_clean.columns:
            df_clean['QT_VOTOS_NOMINAIS'] = pd.to_numeric(
                df_clean['QT_VOTOS_NOMINAIS'], 
                errors='coerce'
            ).fillna(0).astype(int)
        
        # Remove registros sem candidato
        df_clean = df_clean[df_clean['NM_CANDIDATO'].notna()]
        
        # Limpa textos
        text_cols = df_clean.select_dtypes(include=['object']).columns
        for col in text_cols:
            df_clean[col] = df_clean[col].str.strip()
        
        print(f"   ✅ {len(df_clean)} registros válidos")
        
        return df_clean
    
    def save_sample(self, df, filename='tse_sample.csv'):
        """Salva dataset de exemplo"""
        output_path = self.output_dir / filename
        df.to_csv(output_path, index=False, sep=';', encoding='utf-8')
        
        print(f"\n💾 Dataset salvo: {output_path}")
        print(f"   Tamanho: {output_path.stat().st_size / 1024 / 1024:.2f} MB")
        
        return output_path
    
    def show_statistics(self, df):
        """Mostra estatísticas do dataset"""
        print("\n📊 ESTATÍSTICAS DO DATASET")
        print("="*60)
        
        stats = {
            'Total de Candidatos': len(df),
            'Estados': df['SG_UF'].nunique() if 'SG_UF' in df.columns else 0,
            'Municípios': df['NM_MUNICIPIO'].nunique() if 'NM_MUNICIPIO' in df.columns else 0,
            'Partidos': df['SG_PARTIDO'].nunique() if 'SG_PARTIDO' in df.columns else 0,
            'Cargos': df['DS_CARGO'].nunique() if 'DS_CARGO' in df.columns else 0
        }
        
        for key, value in stats.items():
            print(f"   {key}: {value:,}")
        
        if 'QT_VOTOS_NOMINAIS' in df.columns:
            total_votos = df['QT_VOTOS_NOMINAIS'].sum()
            print(f"   Total de Votos: {total_votos:,}")
        
        # Top 5 partidos por número de candidatos
        if 'SG_PARTIDO' in df.columns:
            print("\n   Top 5 Partidos (por número de candidatos):")
            top_parties = df['SG_PARTIDO'].value_counts().head(5)
            for partido, count in top_parties.items():
                print(f"      {partido}: {count} candidatos")
    
    def run(self):
        """Executa preparação completa"""
        # Extrai dados
        df_raw = self.create_sample_dataset(num_states=3)
        
        if df_raw is None:
            print("❌ Falha ao preparar dataset")
            return None
        
        # Limpa dados
        df_clean = self.clean_and_prepare(df_raw)
        
        # Mostra estatísticas
        self.show_statistics(df_clean)
        
        # Salva
        output_path = self.save_sample(df_clean)
        
        print("\n✅ Preparação concluída!")
        print(f"📂 Arquivo pronto para demo: {output_path}")
        
        return df_clean

if __name__ == "__main__":
    preparer = TSEDatasetPreparer(data_dir='data', output_dir='data')
    df = preparer.run()