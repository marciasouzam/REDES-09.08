import socket
import json
import time
from Cryptodome.Cipher import AES

# Importa a classe e as variáveis do arquivo coletor.py
from coletor import ColetorDadosSistema, chave, nonce

# Parâmetros de rede
HOST_IP = '192.168.0.8' # Substituir pelo IP de cada máquina
PORT = 50000
BROADCAST_MESSAGE = b'SOLICITACAO_DESCOBERTA'
RESPONSE_MESSAGE = b'RESPOSTA_DESCOBERTA'

# para armazenar os dados dos clientes
clientes_info = {}

def listar_clientes(): #atende ao critério de permitir mais de um cliente e os lista
    if not clientes_info:
        print("Nenhum cliente foi descoberto ou enviou dados ainda.")
        return

    print("\n CLIENTES ATIVOS:") #impressao dos ips; keys(): recurso embutido que retorna chaves de um dicionário(clientes_Info é o dicionário)
    for ip in clientes_info.keys():
        print(f"  - IP: {ip}")
    print("-----------------------")

def detalhar_cliente(ip_cliente):
    """
    Mostra todos os dados de um cliente específico.
    """
    if ip_cliente in clientes_info:
        dados = clientes_info[ip_cliente]
        print(f"\n--- Detalhes do Cliente {ip_cliente} ---")
        print(json.dumps(dados, indent=4))
        print("---------------------------------------")
    else:
        print(f"Erro: Cliente com o IP '{ip_cliente}' não encontrado.")

def calcular_media_ram():
    """
    Calcula a média simples da RAM livre de todos os clientes armazenados.
    """
    soma_ram = 0
    total_clientes = len(clientes_info)

    if total_clientes == 0:
        return 0

    for dados in clientes_info.values():
        soma_ram += float(dados['ram_livre'])

    media = soma_ram / total_clientes
    return f"{media:.2f}"

def iniciar_servidor_unificado():
    """
    Servidor que faz a descoberta de clientes via UDP, recebe dados via TCP e tem uma CLI.
    """
    print("Iniciando servidor unificado...")
    
    s_tcp = None
    s_udp = None
    
    try:
        s_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s_tcp.bind((HOST_IP, PORT))
        s_tcp.listen(1)

        print(f"Servidor aguardando conexões em {HOST_IP}:{PORT}...")

        s_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s_udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

        print("Iniciando fase de descoberta (UDP)...")  #atendendo a um dos critérios comentados em sala
        for i in range(10):
            print(f"Enviando broadcast ({i+1}/10)...")
            s_udp.sendto(BROADCAST_MESSAGE, ('255.255.255.255', PORT))
            time.sleep(3)
        
        print("\nFase de descoberta finalizada. Aguardando conexão TCP...")
        
        conn, addr = s_tcp.accept()
        print(f"Conexão do endereço {addr} foi ESTABELECIDA")

        msg = conn.recv(4096)
        if msg:
            try:
                received_nonce = msg[:16]
                received_tag = msg[16:32]
                ciphertext = msg[32:]
                
                cipher = AES.new(chave, AES.MODE_EAX, nonce=received_nonce)
                dados_descriptografados = cipher.decrypt_and_verify(ciphertext, received_tag)
                
                dados_cliente = json.loads(dados_descriptografados.decode("utf-8"))
                ip_cliente = addr[0]

                clientes_info[ip_cliente] = dados_cliente
                print(f"Dados do cliente {ip_cliente} recebidos e armazenados.")
                
            except (ValueError, KeyError) as e:
                print(f"Erro ao descriptografar os dados do cliente: {e}")
                print("Dados recebidos não puderam ser processados.")
            
        conn.close()
        print("Conexão encerrada.")

    except Exception as e:
        print(f"Erro no servidor: {e}")

    finally:
        if s_tcp:
            s_tcp.close()
        if s_udp:
            s_udp.close()
    
    print("\n--- Modo Interativo ---")
    while True:
        comando = input("Digite um comando (list, detail [IP], media, exit): ").lower()

        if comando == 'list':
            listar_clientes()
        elif comando.startswith('detail'):
            partes = comando.split()
            if len(partes) == 2:
                ip = partes[1]
                detalhar_cliente(ip)
            else:
                print("Comando inválido. Use 'detail [IP]'.")
        elif comando == 'media':
            if clientes_info:
                media_ram = calcular_media_ram()
                print(f"\n--- Média de RAM Livre de todos os clientes: {media_ram} GB ---")
            else:
                print("Nenhum cliente para calcular a média.")
        elif comando == 'exit':
            print("Encerrando modo interativo...")
            break
        else:
            print("Comando desconhecido. Tente novamente.")

if __name__ == "__main__":
    iniciar_servidor_unificado()