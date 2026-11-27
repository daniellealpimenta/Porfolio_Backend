import os

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

# Atrás de um proxy (Render, Railway, Nginx...) o IP da conexão é o do proxy, e
# todo visitante pareceria o mesmo. Com TRUST_PROXY=true, vale o primeiro IP do
# X-Forwarded-For. Só ligue se a API estiver mesmo atrás de um proxy: sem ele,
# o cliente pode mandar esse cabeçalho com qualquer valor.
TRUST_PROXY = os.getenv("TRUST_PROXY", "false").lower() == "true"


def client_ip(request: Request) -> str:
    if TRUST_PROXY:
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return get_remote_address(request)


limiter = Limiter(key_func=client_ip)
