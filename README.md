# Script para extrair dados de proventos (dividendos, JCP, rendimentos, etc.)

## **Passo a Passo para Configurar o Ambiente**

### **1. Criar o Ambiente Virtual**

Na raiz do projeto, execute:

```bash
python -m venv venv
```

Ative o ambiente virtual:

- **Windows**:
  ```bash
  source venv/Scripts/activate
  ```
- **Linux/Mac**:
  ```bash
  source venv/bin/activate
  ```

### **2. Instalar as Dependências**

```bash
pip install -r requirements.txt
```

Caso o arquivo `requirements.txt` não exista, execute os comandos abaixo:

```bash
pip install pandas beautifulsoup4 requests
pip freeze > requirements.txt
```

### **3. Executar a Aplicação**

No terminal, execute:

```bash
python run.py
```

Quando solicitado, forneça o ticker (por exemplo, BBAS3) e o ano desejado (ex.: 2025).

O script fará a requisição ao Status Invest, extrairá o JSON de proventos e mostrará os pagamentos do ano indicado. Caso não haja proventos, informará na tela.

#Márcio Michalski