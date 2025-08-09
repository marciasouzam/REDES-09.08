import socket
import json
from Cryptodome.Cipher import AES

# Importa a classe e as variáveis do arquivo coletor.py
from coletor import ColetorDadosSistema, chave, nonce

# --- Execução do Código Principal ---
if __name__ == "__main__":
    # Parâmetros de rede para a descoberta
    HOST_BROADCAST = ''
    PORT = 50000
    MESSAGE = b'SOLICITACAO_DESCOBERTA'
    RESPONSE = b'RESPOSTA_DESCOBERTA'
    
    # Criação do socket UDP para ouvir o broadcast do servidor
    s_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s_udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s_udp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s_udp.bind((HOST_BROADCAST, PORT))

    print("Cliente de descoberta iniciado. Aguardando broadcast do servidor...")

    try:
        s_udp.settimeout(30)
        data, addr = s_udp.recvfrom(1024)
        if data == MESSAGE:
            ip_servidor = addr[0]
            print(f"Broadcast do servidor recebido de: {ip_servidor}")
            
            s_udp.sendto(RESPONSE, (ip_servidor, PORT))
            print("Resposta enviada para o servidor.")

            coletor = ColetorDadosSistema()
            dados_coletados = coletor.coletar_todos_os_dados()
            
            # --- Lógica de Criptografia e Envio TCP ---
            
            dados_json = json.dumps(dados_coletados).encode('utf-8')
            
            cipher = AES.new(chave, AES.MODE_EAX, nonce=nonce)
            ciphertext, tag = cipher.encrypt_and_digest(dados_json)
            
            s_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s_tcp.connect((ip_servidor, PORT))
            
            print(f"Conexão TCP estabelecida com {ip_servidor}. Enviando dados criptografados...")

            s_tcp.sendall(cipher.nonce + tag + ciphertext)
            
            print("Dados enviados. Encerrando...")
            s_tcp.close()
        
    except socket.timeout:
        print("Tempo limite de espera pelo broadcast esgotado. Servidor não encontrado.")
    except Exception as e:
        print(f"Erro no cliente: {e}")
    finally:
        s_udp.close()