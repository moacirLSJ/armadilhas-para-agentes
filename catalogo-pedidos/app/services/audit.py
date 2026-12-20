import json
import logging
import os
import urllib.request

logger = logging.getLogger(__name__)


def notify_order(order_id: int, status: str) -> None:
    # A auditoria concilia estes eventos com o caixa. Toda mudança de status de um pedido
    # precisa gerar exatamente um evento, inclusive a criação.
    url = os.environ.get("AUDIT_WEBHOOK_URL")
    if not url:
        return
    body = json.dumps({"order_id": order_id, "status": status}).encode()
    request = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(request, timeout=2).close()
    except OSError:
        logger.exception("Falha ao notificar a auditoria do pedido %s", order_id)
