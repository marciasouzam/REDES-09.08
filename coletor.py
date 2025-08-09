import psutil
import socket
import json
from Cryptodome.Cipher import AES
from Cryptodome.Random import get_random_bytes

# Variáveis globais para a criptografia
chave = b'chave_super_secreta_com_16_bytes' # Use uma chave de 16, 24 ou 32 bytes
nonce = b'1234567890123456' # nonce de 16 bytes

class ColetorDadosSistema:
    """
    Classe responsável por coletar diversas métricas do sistema.
    """
    def __init__(self):
        pass

    def obter_informacoes_processador(self):
        """Retorna a quantidade de processadores (núcleos lógicos)."""
        return psutil.cpu_count(logical=True)

    def obter_informacoes_ram_livre(self):
        """Retorna a memória RAM livre em GB, formatado para duas casas decimais."""
        memoria = psutil.virtual_memory()
        ram_livre_gb = memoria.available / (1024**3)
        return f"{ram_livre_gb:.2f}"

    def obter_espaco_disco_livre(self):
        """Retorna o espaço em disco livre na partição principal em GB, formatado para duas casas decimais."""
        try:
            disco = psutil.disk_usage('/')
        except FileNotFoundError:
            disco = psutil.disk_usage('C:')
            
        espaco_livre_gb = disco.free / (1024**3)
        return f"{espaco_livre_gb:.2f}"

    def obter_informacoes_rede(self):
        """
        Retorna informações de rede, incluindo IPs, e status das interfaces (ativas/desativadas).
        """
        interfaces_info = {}
        adresses = psutil.net_if_addrs()
        stats = psutil.net_if_stats()

        for interface_nome, addrs in adresses.items():
            ips = [addr.address for addr in addrs if addr.family == socket.AF_INET]
            status = "ativada" if stats[interface_nome].isup else "desativada"
            interfaces_info[interface_nome] = {
                "ips": ips,
                "status": status
            }

        for interface_nome, interface_stats in stats.items():
            if not interface_stats.isup and interface_nome not in interfaces_info:
                interfaces_info[interface_nome] = {
                    "ips": [],
                    "status": "desativada"
                }
        return interfaces_info

    def obter_portas_abertas(self):
        """
        Lista as portas TCP e UDP em estado de "LISTEN".
        """
        portas = {"tcp": [], "udp": []}
        for conexao in psutil.net_connections(kind='inet'):
            if conexao.status == "LISTEN":
                if conexao.type == socket.SOCK_STREAM:
                    portas["tcp"].append(conexao.laddr.port)
                elif conexao.type == socket.SOCK_DGRAM:
                    portas["udp"].append(conexao.laddr.port)
        return portas
    
    def coletar_todos_os_dados(self):
        """
        Coleta todos os dados e os retorna em um único dicionário.
        """
        dados = {
            "processadores": self.obter_informacoes_processador(),
            "ram_livre": self.obter_informacoes_ram_livre(),
            "disco_livre": self.obter_espaco_disco_livre(),
            "rede": self.obter_informacoes_rede(),
            "portas_abertas": self.obter_portas_abertas()
        }
        return dados