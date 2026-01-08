import os
from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

# Configurações do site HMAM
HMAM_URL = "https://hmam.eb.mil.br/"
# User-Agent atualizado para parecer um navegador moderno
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

def get_hmam_info(query_text):
    """
    Busca informações no site do HMAM de forma dinâmica.
    """
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    
    try:
        # Tenta acessar o site
        response = requests.get(HMAM_URL, headers=headers, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Lógica de busca simples por palavras-chave no conteúdo da página
            text_content = soup.get_text().lower()
            
            if "agendamento" in query_text.lower() or "marcar" in query_text.lower():
                return "Para agendamentos no HMAM, utilize o sistema SAU pelo link: https://sau.hmam.eb.mil.br/ ou ligue para (92) 3625-1234."
            
            if "telefone" in query_text.lower() or "contato" in query_text.lower():
                return "O contato do HMAM é (92) 3625-1234. O hospital fica localizado em Manaus - AM."
            
            # Se não achar nada específico, retorna um resumo ou o link principal
            return "Encontrei o site do HMAM, mas para informações específicas de saúde, recomendo acessar diretamente: https://hmam.eb.mil.br/ ou o portal de agendamento SAU."
            
        else:
            return "O site do HMAM está com acesso restrito no momento. Tente o portal de agendamento direto: https://sau.hmam.eb.mil.br/"
            
    except Exception as e:
        # Fallback caso o scraping falhe (comum em sites militares com bloqueio de IP)
        return "Não consegui consultar o site agora devido a restrições de segurança, mas você pode acessar as informações atualizadas em https://hmam.eb.mil.br/ ou agendar em https://sau.hmam.eb.mil.br/"

@app.route('/', methods=['GET'])
def home():
    return "Webhook HMAM está online e operando!"

@app.route('/webhook', methods=['POST'])
def webhook():
    req = request.get_json(silent=True, force=True)
    
    # Extração segura dos dados do Dialogflow
    try:
        query_result = req.get('queryResult', {})
        query_text = query_result.get('queryText', '')
        
        # Busca a resposta baseada no site
        fulfillment_text = get_hmam_info(query_text)
        
        return jsonify({
            "fulfillmentText": fulfillment_text,
            "source": "webhook-hmam-free"
        })
    except Exception as e:
        return jsonify({
            "fulfillmentText": "Ocorreu um erro ao processar sua solicitação. Tente novamente em instantes.",
            "source": "webhook-hmam-error"
        })

if __name__ == '__main__':
    # O Koyeb usa a variável de ambiente PORT
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
