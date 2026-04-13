"""
PROJETO: Investigação de Redes Coordenadas (OSINT)
OBJETIVO: Automatizar a coleta de metadados de perfis suspeitos para análise de comportamento.
CURSO: Google Cybersecurity Professional Certificate - Laboratório Prático de Automação.
"""

import sqlite3
import subprocess

def extrair_metadados(perfil_id):
    """
    Utiliza yt-dlp para extrair a data do último upload, legenda e visualizações 
    sem a necessidade de chaves de API oficiais (técnica de OSINT).
    """
    url = f"https://www.tiktok.com/@{perfil_id}"
    comando = [
        "yt-dlp", 
        "--playlist-items", "1", 
        "--print", "%(upload_date)s|%(description)s|%(view_count)d", 
        url
    ]
    try:
        # Captura a saída do comando via terminal
        resultado = subprocess.check_output(comando, stderr=subprocess.STDOUT).decode('utf-8').strip()
        return resultado.split('|')
    except:
        return None

# Conexão com o Banco de Dados SQLite (Persistência dos dados da investigação)
conn = sqlite3.connect('cluster_investigacao.db')
cursor = conn.cursor()

# Busca apenas perfis que ainda não foram periciados
cursor.execute("SELECT id_tiktok FROM perfis WHERE data_postagem IS NULL")
perfis = cursor.fetchall()

print(f"🕵️‍♀️ Iniciando análise forense em {len(perfis)} perfis da rede...")

for p in perfis:
    p_id = p[0]
    dados = extrair_metadados(p_id)
    
    if dados and len(dados) == 3:
        data, desc, views = dados
        # Atualiza o registro com os metadados coletados
        cursor.execute("UPDATE perfis SET data_postagem=?, legenda=?, views=? WHERE id_tiktok=?", 
                       (data, desc, views, p_id))
        print(f"✅ Evidência coletada: {p_id}")
    else:
        # Se falhar, o perfil pode ter sido deletado ou estar offline (Takedown confirmado)
        print(f"⚠️ Perfil inacessível (Possível Takedown): {p_id}")

conn.commit()
conn.close()
print("\n[*] Perícia concluída! Banco de dados SQLite atualizado para análise.")
