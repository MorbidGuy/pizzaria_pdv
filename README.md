# 🍕 Sistema de Gestão para Pizzaria (PDV & Admin)

Este é um sistema robusto de gerenciamento comercial e **Ponto de Venda (PDV)** desenvolvido especificamente para atender às necessidades de pizzarias e estabelecimentos de alimentação. O sistema integra uma interface gráfica moderna com um banco de dados relacional para controlo total da operação.

## 🚀 Tecnologias Utilizadas

* [cite_start]**Linguagem:** Python[cite: 15].
* [cite_start]**Interface Gráfica (GUI):** PyQt5 (proporcionando uma experiência de usuário nativa e fluida)[cite: 17, 20].
* [cite_start]**Banco de Dados:** MySQL (através do `mysql-connector-python`)[cite: 17].
* [cite_start]**Gerenciamento de Dados:** SQL Nativo para consultas e persistência[cite: 1].

## 📁 Estrutura do Projeto

O sistema é modularizado para facilitar a manutenção e escalabilidade:

* [cite_start]**`main.py`**: Ponto de entrada da aplicação, responsável por orquestrar a inicialização do sistema[cite: 15].
* [cite_start]**`ui_main.py`**: Contém a definição da interface visual desenvolvida em Qt[cite: 20].
* **`database.py` & `db_config.py`**: Lógica de conexão e interação com o banco de dados MySQL[cite: 1, 8].
* **`db_setup.py`**: Script de configuração inicial para criação automática das tabelas e esquemas necessários[cite: 9].
* **`settings.py` & `pdv_settings.json`**: Gerenciamento de preferências do utilizador e configurações do sistema[cite: 15, 17].
* **`iniciar.bat`**: Arquivo executável para facilitar a inicialização no ambiente Windows[cite: 14].

## 🛠️ Funcionalidades Principais

1.  **Frente de Caixa (PDV):** Interface otimizada para lançamentos rápidos de pedidos[cite: 15, 20].
2.  **Gestão de Banco de Dados:** Configuração simplificada de conexão com servidor local ou remoto[cite: 1, 8].
3.  **Ambiente de Testes:** Inclui um módulo de teste (`test_sistema.py`) para garantir a integridade das funções principais[cite: 19].
4.  **Customização:** Configurações ajustáveis via arquivo JSON, permitindo adaptar o comportamento do PDV sem alterar o código[cite: 15].

## 🔧 Como Instalar

1.  **Requisitos:** Certifique-se de ter o Python instalado.
2.  **Dependências:** Instale as bibliotecas necessárias utilizando o comando:
    ```bash
    pip install -r requirements.txt
    ```
    As dependências principais são `PyQt5==5.15.7` e `mysql-connector-python==8.0.33`[cite: 17].
3.  **Banco de Dados:** Execute o script `db_setup.py` para preparar o seu banco de dados MySQL[cite: 9, 10].
4.  **Execução:** Inicie o sistema através do comando `python main.py` ou clicando no arquivo `iniciar.bat`[cite: 14, 15].

---
*Este sistema foi identificado como uma solução de Gestão Comercial Completa devido à sua arquitetura modular e scripts de automação.*