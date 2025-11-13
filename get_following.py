"""
Script para extrair todos os perfis que você segue no GitHub
"""

import requests
from bs4 import BeautifulSoup
import time
import json

def get_following_profiles(username):
    """
    Extrai todos os perfis que o usuário segue no GitHub
    
    Args:
        username: Nome de usuário do GitHub
    
    Returns:
        Lista de URLs dos perfis
    """
    following_profiles = []
    page = 1
    
    while True:
        url = f"https://github.com/{username}?page={page}&tab=following"
        print(f"Buscando página {page}...")
        
        try:
            response = requests.get(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Encontra todos os links de perfil na página usando múltiplos seletores
            # Tenta diferentes seletores para maior compatibilidade
            profile_links = (
                soup.select('a[data-hovercard-type="user"]') or
                soup.select('a[href^="/"]:has(.avatar)') or
                soup.select('.d-table a[href^="/"]')
            )
            
            # Filtra apenas links de perfil válidos (não são links internos como /orgs, /settings, etc)
            valid_profiles = []
            excluded_paths = {'login', 'join', 'settings', 'orgs', 'features', 'enterprise', 'pricing', 'explore', 'topics', 'trending', 'collections', 'events', 'github', 'about', 'contact', 'security', 'team'}
            
            for link in profile_links:
                href = link.get('href')
                if href and href.startswith('/') and not href.startswith('/_'):
                    # Remove query strings e âncoras
                    clean_href = href.split('?')[0].split('#')[0]
                    # Pega o nome do usuário (primeira parte depois da /)
                    username_part = clean_href.strip('/').split('/')[0] if clean_href.strip('/') else ''
                    
                    # Verifica se é um perfil válido
                    if (clean_href.count('/') == 1 and 
                        len(clean_href) > 1 and 
                        username_part and 
                        username_part.lower() not in excluded_paths):
                        profile_url = f"https://github.com{clean_href}"
                        if profile_url not in following_profiles:  # Evita duplicatas
                            valid_profiles.append(profile_url)
                            following_profiles.append(profile_url)
            
            if not valid_profiles:
                # Não há mais perfis
                break
            
            print(f"Encontrados {len(valid_profiles)} perfis na página {page}")
            
            # Pausa para não sobrecarregar o servidor
            time.sleep(1)
            page += 1
            
        except requests.RequestException as e:
            print(f"Erro ao buscar página {page}: {e}")
            break
    
    return following_profiles


def save_to_file(profiles, username):
    """
    Salva os perfis em arquivos de texto e JSON
    """
    # Salvar em texto
    txt_filename = f"{username}_following.txt"
    with open(txt_filename, 'w', encoding='utf-8') as f:
        for profile in profiles:
            f.write(f"{profile}\n")
    
    # Salvar em JSON
    json_filename = f"{username}_following.json"
    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump({
            'username': username,
            'total': len(profiles),
            'profiles': profiles
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Perfis salvos em:")
    print(f"   - {txt_filename}")
    print(f"   - {json_filename}")


def main():
    username = "Felipe-Alcantara"
    
    print(f"🔍 Buscando perfis seguidos por @{username}...\n")
    
    profiles = get_following_profiles(username)
    
    print(f"\n📊 Total de perfis encontrados: {len(profiles)}")
    
    if profiles:
        save_to_file(profiles, username)
        
        print("\n🔗 Primeiros 10 perfis:")
        for i, profile in enumerate(profiles[:10], 1):
            print(f"   {i}. {profile}")
        
        if len(profiles) > 10:
            print(f"   ... e mais {len(profiles) - 10} perfis")
    else:
        print("❌ Nenhum perfil encontrado")


if __name__ == "__main__":
    main()
