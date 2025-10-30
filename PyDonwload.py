 import yt_dlp
import os
from pathlib import Path

def get_download_path():
    print("\nEscolha o local de download:")
    print("1 - Pasta atual do Termux")
    print("2 - Downloads do Android (armazenamento interno)")
    print("3 - SD Card (se disponível)")
    print("4 - Personalizado (digite o caminho)")
    
    opcao = input("\nEscolha uma opção (1-4): ")
    
    if opcao == '1':
        return os.getcwd()
        
    elif opcao == '2':
        android_downloads = "/storage/emulated/0/Download"
        if os.path.exists(android_downloads):
            return android_downloads
        else:
            print("Pasta Downloads do Android não encontrada. Usando pasta atual.")
            return os.getcwd()
            
    elif opcao == '3':
        
        possible_sd_paths = [
            "/storage/sdcard1/Download",
            "/storage/extSdCard/Download",
            "/storage/XXXX-XXXX/Download", 
            "/sdcard/Download"
        ]
        
        for sd_path in possible_sd_paths:
            if os.path.exists(sd_path):
                return sd_path
        
        print("SD Card não encontrado. Usando pasta atual.")
        return os.getcwd()
        
    elif opcao == '4':
        custom_path = input("Digite o caminho completo: ")
        if os.path.exists(custom_path):
            return custom_path
        else:
            print("Caminho não existe. Criando pasta...")
            try:
                os.makedirs(custom_path, exist_ok=True)
                return custom_path
            except Exception as e:
                print(f"Erro ao criar pasta: {e}. Usando pasta atual.")
                return os.getcwd()
    else:
        print("Opção inválida. Usando pasta atual.")
        return os.getcwd()

def download_with_options():
    url = input("Digite a URL do vídeo: ")
    
    
    download_path = get_download_path()
    print(f"\nSalvando em: {download_path}")
    
    print("\nOpções de download:")
    print("1 - Baixar apenas áudio (MP3)")
    print("2 - Baixar vídeo com áudio (qualidade padrão - até 720p)")
    print("3 - Baixar vídeo com áudio (qualidade máxima)")
    print("4 - Listar formatos disponíveis e escolher")
    
    opcao = input("\nEscolha uma opção (1-4): ")
    
    ydl_opts = {
        'outtmpl': os.path.join(download_path, '%(title)s.%(ext)s'),
    }
    
    if opcao == '1':
        ydl_opts['format'] = 'bestaudio/best'
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
        
    elif opcao == '2':
        ydl_opts['format'] = 'best[height<=720]'  
        ydl_opts['merge_output_format'] = 'mp4'
        
    elif opcao == '3':
        ydl_opts['format'] = 'bestvideo+bestaudio/best'
        ydl_opts['merge_output_format'] = 'mp4'
        
    elif opcao == '4':
        with yt_dlp.YoutubeDL() as ydl:
            info = ydl.extract_info(url, download=False)
            print("\nFormatos disponíveis:")
            
            print("\n--- Formatos de Vídeo com Áudio ---")
            for fmt in info['formats']:
                if fmt.get('vcodec') != 'none' and fmt.get('acodec') != 'none':
                    resolution = fmt.get('resolution', 'N/A')
                    format_note = fmt.get('format_note', 'N/A')
                    print(f"ID: {fmt['format_id']} - {resolution} - {format_note} - {fmt.get('ext', 'N/A')}")
            
            print("\n--- Formatos de Áudio Apenas ---")
            for fmt in info['formats']:
                if fmt.get('vcodec') == 'none' and fmt.get('acodec') != 'none':
                    format_note = fmt.get('format_note', 'N/A')
                    print(f"ID: {fmt['format_id']} - {format_note} - {fmt.get('ext', 'N/A')}")
            
            format_id = input("\nDigite o ID do formato desejado: ")
            ydl_opts['format'] = format_id
            
            if '+bestaudio' not in format_id:
                selected_format = next((f for f in info['formats'] if f['format_id'] == format_id), None)
                if selected_format and selected_format.get('acodec') == 'none':
                    ydl_opts['format'] = f'{format_id}+bestaudio'
            
            ydl_opts['merge_output_format'] = 'mp4'
    
    else:
        print("Opção inválida!")
        return
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print("Download concluído com sucesso!")
        print(f"Arquivo salvo em: {download_path}")
    except Exception as e:
        print(f"Erro durante o download: {e}")

if __name__ == "__main__":
    download_with_options()
