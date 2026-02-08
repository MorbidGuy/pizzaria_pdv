"""
Setup do Banco de Dados - Cria schema e dados iniciais
Execute isto APENAS UMA VEZ para setup inicial
"""

import mysql.connector
from mysql.connector import Error
from db_config import DB_CONFIG

def criar_schema():
    """Cria o schema completo do banco"""
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = conn.cursor()
        
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        print(f"✓ Banco de dados '{DB_CONFIG['database']}' criado/verificado")
        
        cursor.execute(f"USE {DB_CONFIG['database']}")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ingredientes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL UNIQUE,
                custo_unitario DECIMAL(10, 2),
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Tabela 'ingredientes' criada")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS estoque (
                ingrediente_id INT PRIMARY KEY,
                saldo DECIMAL(10, 2) DEFAULT 0,
                alerta_minimo DECIMAL(10, 2) DEFAULT 10,
                FOREIGN KEY (ingrediente_id) REFERENCES ingredientes(id) ON DELETE CASCADE
            )
        """)
        print("✓ Tabela 'estoque' criada")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS movimento_estoque (
                id INT AUTO_INCREMENT PRIMARY KEY,
                ingrediente_id INT NOT NULL,
                quantidade DECIMAL(10, 2),
                tipo ENUM('entrada', 'saida') DEFAULT 'entrada',
                data TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ingrediente_id) REFERENCES ingredientes(id) ON DELETE CASCADE
            )
        """)
        print("✓ Tabela 'movimento_estoque' criada")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL UNIQUE,
                descricao TEXT,
                preco DECIMAL(10, 2) NOT NULL,
                ativo TINYINT DEFAULT 1,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Tabela 'produtos' criada")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pedidos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                cliente_nome VARCHAR(100),
                cliente_fone VARCHAR(20),
                cliente_endereco_rua VARCHAR(150),
                cliente_endereco_numero VARCHAR(10),
                cliente_endereco_complemento VARCHAR(100),
                observacoes TEXT,
                status ENUM('pendente', 'preparando', 'pronto', 'entregue') DEFAULT 'pendente',
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Tabela 'pedidos' criada")
        try:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN cliente_endereco_rua VARCHAR(150)")
            print("✓ Coluna 'cliente_endereco_rua' adicionada")
        except Exception as e:
            if 'Duplicate column' in str(e) or 'already exists' in str(e):
                print("✓ Coluna 'cliente_endereco_rua' já existe")
            else:
                print(f"⚠ Aviso: {e}")
        
        try:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN cliente_endereco_numero VARCHAR(10)")
            print("✓ Coluna 'cliente_endereco_numero' adicionada")
        except Exception as e:
            if 'Duplicate column' in str(e) or 'already exists' in str(e):
                print("✓ Coluna 'cliente_endereco_numero' já existe")
            else:
                print(f"⚠ Aviso: {e}")
        
        try:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN cliente_endereco_complemento VARCHAR(100)")
            print("✓ Coluna 'cliente_endereco_complemento' adicionada")
        except Exception as e:
            if 'Duplicate column' in str(e) or 'already exists' in str(e):
                print("✓ Coluna 'cliente_endereco_complemento' já existe")
            else:
                print(f"⚠ Aviso: {e}")
        conn.commit()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS itens_pedido (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pedido_id INT NOT NULL,
                produto_id INT NOT NULL,
                quantidade INT DEFAULT 1,
                subtotal DECIMAL(10, 2),
                ingredientes_adicionais TEXT,
                FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
                FOREIGN KEY (produto_id) REFERENCES produtos(id)
            )
        """)
        print("✓ Tabela 'itens_pedido' criada")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vendas (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pedido_id INT,
                total DECIMAL(10, 2),
                data_venda TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (pedido_id) REFERENCES pedidos(id)
            )
        """)
        print("✓ Tabela 'vendas' criada")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pizzas_customizadas (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                preco DECIMAL(10, 2),
                ingredientes_base TEXT,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Tabela 'pizzas_customizadas' criada")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(150),
                telefone VARCHAR(40) UNIQUE,
                endereco TEXT,
                order_count INT DEFAULT 0,
                fidelidade TINYINT DEFAULT 0,
                favoritos TEXT,
                last_order_at TIMESTAMP NULL,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Tabela 'customers' criada")
        
        conn.commit()
        cursor.close()
        conn.close()
        print("\n✓✓✓ SCHEMA CRIADO COM SUCESSO ✓✓✓")
        return True
        
    except Error as e:
        print(f"✗ Erro ao criar schema: {e}")
        return False

def inserir_dados_iniciais():
    """Insere pizzas e ingredientes iniciais"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        ingredientes = [
            ('Queijo Mozzarella', 2.50),
            ('Tomate', 1.20),
            ('Calabresa', 3.50),
            ('Bacon', 4.00),
            ('Frango', 3.80),
            ('Presunto', 2.80),
            ('Cebola', 0.80),
            ('Pimentão Vermelho', 1.50),
            ('Cogumelo', 2.20),
            ('Azeitona Preta', 2.50),
            ('Brócolis', 1.80),
            ('Banana', 1.00),
            ('Chocolate', 3.00),
            ('Ovos', 1.50),
            ('Alho', 0.50),
            ('Orégano', 0.30),
            ('Maionese', 0.80),
            ('Ketchup', 0.50),
            ('Catchup', 0.50),
            ('Mostarda', 0.50),
            ('Mel', 2.00),
            ('Canela', 0.80),
            ('Leite Condensado', 2.50),
            ('Goiabada', 1.50),
            ('Carne Seca', 5.00),
            ('Milho', 1.20),
            ('Ervilha', 1.00),
            ('Abacaxi', 1.80),
            ('Ameixa', 1.50),
            ('Castanha', 4.50),
        ]
        
        for nome, custo in ingredientes:
            try:
                cursor.execute(
                    "INSERT INTO ingredientes (nome, custo_unitario) VALUES (%s, %s)",
                    (nome, custo)
                )
                cursor.execute(
                    "INSERT INTO estoque (ingrediente_id, saldo, alerta_minimo) VALUES (LAST_INSERT_ID(), 100, 10)"
                )
            except:
                pass 
        
        pizzas = [
            ('Margherita', 'Tomate, Mozzarella, Orégano', 28.00),
            ('Calabresa', 'Calabresa, Cebola, Queijo', 32.00),
            ('Frango com Catupiry', 'Frango, Milho, Catupiry, Queijo', 35.00),
            ('Presunto e Abacaxi', 'Presunto, Abacaxi, Queijo', 33.00),
            ('4 Queijos', 'Mozzarella, Parmesão, Gorgonzola, Ricota', 38.00),
            ('Bacon com Ovos', 'Bacon, Ovos, Cebola, Queijo', 34.00),
            ('Vegetariana', 'Brócolis, Cogumelo, Pimentão, Azeitona, Queijo', 30.00),
            ('Rodeio', 'Calabresa, Bacon, Ovos, Cebola', 36.00),
            ('Brigadeiro', 'Chocolate, Granulado, Leite Condensado', 25.00),
            ('Banana com Canela', 'Banana, Canela, Açúcar, Queijo', 26.00),
            ('Carne Seca e Cebola', 'Carne Seca, Cebola, Queijo, Manteiga', 37.00),
            ('Meia Chocolate Meia Doce', 'Chocolate + Banana com Canela', 28.00),
            ('Cogumelo', 'Cogumelo, Alho, Cebola, Queijo', 32.00),
            ('Goiabada com Queijo', 'Goiabada, Queijo, Mel', 27.00),
            ('Abobrinha e Berinjela', 'Abobrinha, Berinjela, Alho, Queijo', 31.00),
            ('Tuna e Cebola', 'Tuna, Cebola, Azeitona, Queijo', 34.00),
            ('Broto', 'Frango, Bacon, Milho, Catupiry, Queijo', 38.00),
            ('Havaiana', 'Presunto, Abacaxi, Bacon, Queijo', 35.00),
            ('Caprichosa', 'Calabresa, Frango, Ovos, Cogumelo, Queijo', 37.00),
            ('Nordestina', 'Carne Seca, Calabresa, Bacon, Cebola, Queijo', 39.00),
        ]
        
        for nome, desc, preco in pizzas:
            try:
                cursor.execute(
                    "INSERT INTO produtos (nome, descricao, preco, ativo) VALUES (%s, %s, %s, 1)",
                    (nome, desc, preco)
                )
            except:
                pass  # Já existe

        adicionais_ingredientes = [
            'Calabresa', 'Cebola', 'Mussarela', 'Tomate', 'Frango', 'Milho', 'Provolone',
            'Requeijão Scala', 'Parmesão', 'Atum', 'Presunto', 'Ovo', 'Bacon', 'Palmito',
            'Pepperoni', 'Escarola', 'Champignon', 'Mussarela Búfala', 'Catupiry', 'Carne Seca',
            'Alho Frito', 'Banana', 'Chocolate', 'Morango', 'Nutella', 'Goiabada'
        ]

        for nome in adicionais_ingredientes:
            try:
                cursor.execute("INSERT INTO ingredientes (nome, custo_unitario) VALUES (%s, %s)", (nome, 2.50))
                cursor.execute("INSERT INTO estoque (ingrediente_id, saldo, alerta_minimo) VALUES (LAST_INSERT_ID(), 100, 10)")
            except:
                pass

        adicionais_pizzas = [
            ('Calabresa', 'Calabresa e cebola', 44.00),
            ('Calaboca', 'Calabresa, mussarela e tomate', 44.00),
            ('Caipira', 'Frango, milho e mussarela', 44.00),
            ('Mussarela', 'Mussarela, orégano e azeitona', 44.00),
            ('Quatro Queijos', 'Mussarela, provolone, requeijão Scala e parmesão', 53.00),
            ('Atum', 'Atum, mussarela e cebola', 30.00),
            ('Calabresa (Simples)', 'Calabresa e cebola', 24.00),
            ('Portuguesa', 'Mussarela, presunto, cebola e ovo', 24.00),

            ("A Moda da Chic's Esp.", 'Brócolis, champignon, mussarela búfala, catupiry e cebola', 60.00),
            ('Carne-Seca Especial', 'Carne-seca, tomate, champignon, mussarela e alho-frito', 64.00),
            ('Mineira Especial', 'Mussarela, bacon, palmito, pepperoni e catupiry', 58.00),
            ('Vegetariana (Especial)', 'Escarola, milho, champignon, palmito, tomate e mussarela búfala', 56.00),

            ('Banana c/ Chocolate', 'Banana e chocolate', 42.00),
            ('Morango', 'Morango e chocolate', 47.00),
            ('Nutella', 'Chocolate Nutella com morango (ou banana)', 56.00),

            ('Fogazza 1 Ingrediente', 'Fogazza 1 Ingrediente', 24.00),
            ('Fogazza 2 Ingredientes', 'Fogazza 2 Ingredientes', 26.00),
            ('Fogazza 3 Ingredientes', 'Fogazza 3 Ingredientes', 28.00),
            ('Fogazza 4 Ingredientes', 'Fogazza 4 Ingredientes', 30.00),
        ]

        for nome, desc, preco in adicionais_pizzas:
            try:
                cursor.execute(
                    "INSERT INTO produtos (nome, descricao, preco, ativo) VALUES (%s, %s, %s, 1)",
                    (nome, desc, preco)
                )
            except:
                pass
        
        conn.commit()
        cursor.close()
        conn.close()
        print("\n✓ Dados iniciais inseridos (20 pizzas + 30 ingredientes)")
        return True
        
    except Error as e:
        print(f"✗ Erro ao inserir dados: {e}")
        return False

if __name__ == '__main__':
    print("=" * 50)
    print("SETUP BANCO DE DADOS - PIZZARIA PDV")
    print("=" * 50)
    
    if criar_schema():
        inserir_dados_iniciais()
        print("\n✓✓✓ TUDO PRONTO! ✓✓✓")
        print("Execute: python main.py")
