import mysql.connector
from mysql.connector import Error
from db_config import DB_CONFIG
from datetime import datetime
from settings import get_setting

class Database:
    """Gerencia conexão com MySQL"""
    
    def __init__(self):
        try:
            self.conn = mysql.connector.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor(dictionary=True, buffered=True)
            print("✓ Conectado ao MySQL")
        except Error as e:
            print(f"✗ Erro de conexão: {e}")
            self.conn = None
            self.cursor = None
    
    def executar(self, query, params=None):
        """Executa query e retorna resultados"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.conn.commit()
            return self.cursor.fetchall() if query.strip().upper().startswith('SELECT') else True
        except Error as e:
            print(f"✗ Erro na query: {e}")
            return [] if query.strip().upper().startswith('SELECT') else False
    
    def close(self):
        if self.conn:
            self.conn.close()


class ProdutoDAO:
    """Gerencia Pizzas/Produtos"""
    
    def __init__(self, db):
        self.db = db
    
    def obter_todos(self):
        """Retorna todas as pizzas"""
        return self.db.executar("SELECT * FROM produtos ORDER BY nome")
    
    def obter_por_id(self, pid):
        """Retorna pizza por ID"""
        return self.db.executar("SELECT * FROM produtos WHERE id = %s", (pid,))
    
    def criar(self, nome, descricao, preco, ativo=1):
        """Cria nova pizza"""
        query = "INSERT INTO produtos (nome, descricao, preco, ativo) VALUES (%s, %s, %s, %s)"
        return self.db.executar(query, (nome, descricao, preco, ativo))
    
    def atualizar(self, pid, nome, descricao, preco, ativo):
        """Atualiza pizza"""
        query = "UPDATE produtos SET nome=%s, descricao=%s, preco=%s, ativo=%s WHERE id=%s"
        return self.db.executar(query, (nome, descricao, preco, ativo, pid))
    
    def deletar(self, pid):
        """Deleta pizza"""
        return self.db.executar("DELETE FROM produtos WHERE id=%s", (pid,))

    def deletar_todos(self):
        """Deleta todas as pizzas (cuidado)"""
        return self.db.executar("DELETE FROM produtos")


class IngredienteDAO:
    """Gerencia Ingredientes"""
    
    def __init__(self, db):
        self.db = db
    
    def obter_todos(self):
        """Retorna todos os ingredientes"""
        return self.db.executar("SELECT * FROM ingredientes ORDER BY nome")
    
    def obter_por_id(self, iid):
        """Retorna ingrediente por ID"""
        return self.db.executar("SELECT * FROM ingredientes WHERE id = %s", (iid,))
    
    def criar(self, nome, custo_unitario):
        """Cria novo ingrediente"""
        query = "INSERT INTO ingredientes (nome, custo_unitario) VALUES (%s, %s)"
        return self.db.executar(query, (nome, custo_unitario))
    
    def atualizar(self, iid, nome, custo_unitario):
        """Atualiza ingrediente"""
        query = "UPDATE ingredientes SET nome=%s, custo_unitario=%s WHERE id=%s"
        return self.db.executar(query, (nome, custo_unitario, iid))

    def deletar_todos(self):
        """Deleta todos os ingredientes (cuidado)"""
        return self.db.executar("DELETE FROM ingredientes")


class EstoqueDAO:
    """Gerencia Stock de Ingredientes"""
    
    def __init__(self, db):
        self.db = db
    
    def obter_saldo(self, ingrediente_id):
        """Retorna quantidade em estoque"""
        result = self.db.executar(
            "SELECT saldo FROM estoque WHERE ingrediente_id=%s", 
            (ingrediente_id,)
        )
        return result[0]['saldo'] if result else 0
    
    def atualizar_saldo(self, ingrediente_id, quantidade):
        """Atualiza saldo"""
        query = """
            INSERT INTO estoque (ingrediente_id, saldo) 
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE saldo = saldo + %s
        """
        return self.db.executar(query, (ingrediente_id, quantidade, quantidade))
    
    def obter_movimentacoes(self, ingrediente_id):
        """Retorna histórico de movimentações"""
        query = """
            SELECT * FROM movimento_estoque 
            WHERE ingrediente_id=%s 
            ORDER BY data DESC LIMIT 50
        """
        return self.db.executar(query, (ingrediente_id,))
    
    def registrar_movimentacao(self, ingrediente_id, quantidade, tipo='entrada'):
        """Registra movimento de estoque"""
        query = """
            INSERT INTO movimento_estoque (ingrediente_id, quantidade, tipo, data)
            VALUES (%s, %s, %s, NOW())
        """
        return self.db.executar(query, (ingrediente_id, quantidade, tipo))

    def deletar_todos(self):
        """Limpa tabela de estoque e movimentações"""
        self.db.executar("DELETE FROM movimento_estoque")
        return self.db.executar("DELETE FROM estoque")

    def set_saldo(self, ingrediente_id, novo_saldo):
        """Define saldo absoluto (substitui)"""
        # Se não existe, insere
        query = """
            INSERT INTO estoque (ingrediente_id, saldo)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE saldo = %s
        """
        return self.db.executar(query, (ingrediente_id, novo_saldo, novo_saldo))


class PedidoDAO:
    """Gerencia Pedidos"""
    
    def __init__(self, db):
        self.db = db
    
    def obter_todos(self):
        """Retorna todos os pedidos"""
        return self.db.executar("""
            SELECT * FROM pedidos 
            ORDER BY data_criacao DESC LIMIT 100
        """)
    
    def obter_por_id(self, pedido_id):
        """Retorna pedido com itens"""
        resultado = self.db.executar("""
            SELECT p.*, COUNT(i.id) as total_itens, SUM(i.subtotal) as total
            FROM pedidos p
            LEFT JOIN itens_pedido i ON p.id = i.pedido_id
            WHERE p.id = %s
            GROUP BY p.id
        """, (pedido_id,))
        return resultado[0] if resultado else None
    
    def criar(self, cliente_nome, cliente_fone, observacoes='', cliente_endereco_rua='', cliente_endereco_numero='', cliente_endereco_complemento=''):
        """Cria novo pedido com dados de endereço separados"""
        from utils import limpar_telefone
        
        fone_limpo = limpar_telefone(cliente_fone)
        
        query = """
            INSERT INTO pedidos (cliente_nome, cliente_fone, cliente_endereco_rua, cliente_endereco_numero, cliente_endereco_complemento, observacoes, status, data_criacao)
            VALUES (%s, %s, %s, %s, %s, %s, 'pendente', NOW())
        """
        try:
            self.db.cursor.execute(query, (cliente_nome, fone_limpo, cliente_endereco_rua, cliente_endereco_numero, cliente_endereco_complemento, observacoes))
            self.db.conn.commit()
            pid = self.db.cursor.lastrowid
            return pid if pid else None
        except Exception as e:
            print(f"✗ Erro ao criar pedido: {e}")
            return None
    
    def adicionar_item(self, pedido_id, produto_id, quantidade, ingredientes_adicionais=''):
        """Adiciona item ao pedido"""
        resultado = self.db.executar(
            "SELECT preco FROM produtos WHERE id=%s",
            (produto_id,)
        )
        preco = resultado[0]['preco'] if resultado else 0
        subtotal = preco * quantidade
        
        query = """
            INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, subtotal, ingredientes_adicionais)
            VALUES (%s, %s, %s, %s, %s)
        """
        return self.db.executar(query, (pedido_id, produto_id, quantidade, subtotal, ingredientes_adicionais))

    def registrar_fidelidade(self, pedido_id):
        """Registra/atualiza cliente fidelidade baseado no pedido (telefone obrigatório)
        - incrementa order_count
        - se order_count >= 3 marca como fidelidade
        - atualiza favoritos com resumo do pedido
        """
        from utils import formatar_endereco
        
        pedido = self.db.executar("SELECT * FROM pedidos WHERE id=%s", (pedido_id,))
        if not pedido:
            return False
        pedido = pedido[0]
        telefone = pedido.get('cliente_fone')
        nome = pedido.get('cliente_nome')
        rua = pedido.get('cliente_endereco_rua', '')
        numero = pedido.get('cliente_endereco_numero', '')
        complemento = pedido.get('cliente_endereco_complemento', '')
        
        if not telefone:
            if not get_setting('register_with_name_only', False):
                return False

        endereco = formatar_endereco(rua, numero, complemento)

        itens = self.obter_itens(pedido_id)
        resumo = []
        for it in itens:
            nome_item = it.get('nome')
            qtd = it.get('quantidade')
            extras = it.get('ingredientes_adicionais') or ''
            resumo.append(f"{qtd}x {nome_item} ({extras})")
        favoritos = '; '.join(resumo)

        existe = None
        if telefone:
            existe = self.db.executar("SELECT * FROM customers WHERE telefone=%s", (telefone,))
        if not existe and nome:
            existe = self.db.executar("SELECT * FROM customers WHERE nome=%s", (nome,))

        if existe:
            if telefone:
                self.db.executar(
                    "UPDATE customers SET order_count = order_count + 1, favoritos=%s, last_order_at=NOW(), endereco=%s WHERE telefone=%s",
                    (favoritos, endereco, telefone)
                )
                self.db.executar("UPDATE customers SET fidelidade=1 WHERE telefone=%s AND order_count>=3", (telefone,))
            else:
                self.db.executar(
                    "UPDATE customers SET order_count = order_count + 1, favoritos=%s, last_order_at=NOW(), endereco=%s WHERE nome=%s",
                    (favoritos, endereco, nome)
                )
                self.db.executar("UPDATE customers SET fidelidade=1 WHERE nome=%s AND order_count>=3", (nome,))
        else:
            self.db.executar(
                "INSERT INTO customers (nome, telefone, endereco, order_count, fidelidade, favoritos, last_order_at) VALUES (%s,%s,%s,1,CASE WHEN 1>=3 THEN 1 ELSE 0 END,%s,NOW())",
                (nome, telefone or '', endereco, favoritos)
            )
        return True
    
    def obter_itens(self, pedido_id):
        """Retorna itens de um pedido"""
        query = """
            SELECT i.*, p.nome, p.preco
            FROM itens_pedido i
            JOIN produtos p ON i.produto_id = p.id
            WHERE i.pedido_id = %s
        """
        return self.db.executar(query, (pedido_id,))

    def obter_ultimo_pendente(self):
        """Retorna o pedido pendente mais recente, se houver"""
        resultado = self.db.executar(
            "SELECT * FROM pedidos WHERE status='pendente' ORDER BY data_criacao DESC LIMIT 1"
        )
        return resultado[0] if resultado else None
    
    def atualizar_status(self, pedido_id, status):
        """Atualiza status do pedido"""
        query = "UPDATE pedidos SET status=%s WHERE id=%s"
        return self.db.executar(query, (status, pedido_id))
    
    def obter_total(self, pedido_id):
        """Calcula total do pedido"""
        result = self.db.executar(
            "SELECT SUM(subtotal) as total FROM itens_pedido WHERE pedido_id=%s",
            (pedido_id,)
        )
        return result[0]['total'] if result and result[0]['total'] else 0

    def reservar_estoque(self, pedido_id):
        """Reserva (registra saída) dos ingredientes do pedido com base na descrição do produto.
        Cria a coluna 'estoque_reservado' em pedidos se não existir.
        """
        try:
            try:
                self.db.cursor.execute("ALTER TABLE pedidos ADD COLUMN estoque_reservado TINYINT DEFAULT 0")
                self.db.conn.commit()
            except Exception:
                pass

            pedido = self.db.executar("SELECT * FROM pedidos WHERE id=%s", (pedido_id,))
            if not pedido:
                return False
            pedido = pedido[0]
            if int(pedido.get('estoque_reservado') or 0) == 1:
                return True

            itens = self.obter_itens(pedido_id)
            for it in itens:
                produto_id = it.get('produto_id')
                qtd_item = int(it.get('quantidade') or 1)
                prod = self.db.executar("SELECT descricao FROM produtos WHERE id=%s", (produto_id,))
                desc = prod[0]['descricao'] if prod else ''
                nomes = [n.strip() for n in (desc or '').split(',') if n.strip()]
                for nome in nomes:
                    ing = self.db.executar("SELECT id FROM ingredientes WHERE nome LIKE %s LIMIT 1", (f"%{nome}%",))
                    if not ing:
                        continue
                    iid = ing[0]['id']
                    try:
                        self.db.executar("INSERT INTO movimento_estoque (ingrediente_id, quantidade, tipo) VALUES (%s,%s,%s)", (iid, float(qtd_item), 'saida'))
                    except Exception:
                        pass
                    try:
                        self.db.executar("INSERT INTO estoque (ingrediente_id, saldo) VALUES (%s, %s) ON DUPLICATE KEY UPDATE saldo = saldo + %s", (iid, -float(qtd_item), -float(qtd_item)))
                    except Exception:
                        pass

            self.db.executar("UPDATE pedidos SET estoque_reservado=1 WHERE id=%s", (pedido_id,))
            return True
        except Exception as e:
            print(f"Erro ao reservar estoque: {e}")
            return False

    def marcar_pago(self, pedido_id):
        """Marca pedido como pago (adiciona coluna se necessário)"""
        try:
            try:
                self.db.cursor.execute("ALTER TABLE pedidos ADD COLUMN pago TINYINT DEFAULT 0")
                self.db.conn.commit()
            except Exception:
                pass
            self.db.executar("UPDATE pedidos SET pago=1 WHERE id=%s", (pedido_id,))
            return True
        except Exception as e:
            print(f"Erro ao marcar pago: {e}")
            return False

    def marcar_concluido(self, pedido_id):
        """Marca pedido como concluído (adiciona coluna se necessário)"""
        try:
            try:
                self.db.cursor.execute("ALTER TABLE pedidos ADD COLUMN concluido TINYINT DEFAULT 0")
                self.db.conn.commit()
            except Exception:
                pass
            self.db.executar("UPDATE pedidos SET concluido=1 WHERE id=%s", (pedido_id,))
            return True
        except Exception as e:
            print(f"Erro ao marcar concluido: {e}")
            return False

    def finalizar_pedido(self, pedido_id):
        """Marca pedido como entregue/concluído e registra venda. Se estoque não tiver sido reservado, reserva antes."""
        try:
            pedido = self.db.executar("SELECT * FROM pedidos WHERE id=%s", (pedido_id,))
            if not pedido:
                return False
            pedido = pedido[0]
            if int(pedido.get('estoque_reservado') or 0) == 0:
                self.reservar_estoque(pedido_id)

            total = self.obter_total(pedido_id)
            try:
                self.db.executar("INSERT INTO vendas (pedido_id, total) VALUES (%s, %s)", (pedido_id, total))
            except Exception:
                pass

            self.atualizar_status(pedido_id, 'entregue')
            return True
        except Exception as e:
            print(f"Erro ao finalizar pedido: {e}")
            return False

    def registrar_devolucao(self, pedido_id, motivo='devolucao'):
        """Registra que o pedido teve devolução: marca status e registra saída para desperdício."""
        try:
            itens = self.obter_itens(pedido_id)
            for it in itens:
                produto_id = it.get('produto_id')
                qtd_item = int(it.get('quantidade') or 1)
                prod = self.db.executar("SELECT descricao FROM produtos WHERE id=%s", (produto_id,))
                desc = prod[0]['descricao'] if prod else ''
                nomes = [n.strip() for n in (desc or '').split(',') if n.strip()]
                for nome in nomes:
                    ing = self.db.executar("SELECT id FROM ingredientes WHERE nome LIKE %s LIMIT 1", (f"%{nome}%",))
                    if not ing:
                        continue
                    iid = ing[0]['id']
                    try:
                        self.db.executar("INSERT INTO movimento_estoque (ingrediente_id, quantidade, tipo) VALUES (%s,%s,%s)", (iid, float(qtd_item), 'saida'))
                    except Exception:
                        pass
                    try:
                        self.db.executar("INSERT INTO estoque (ingrediente_id, saldo) VALUES (%s, %s) ON DUPLICATE KEY UPDATE saldo = saldo + %s", (iid, -float(qtd_item), -float(qtd_item)))
                    except Exception:
                        pass

            self.atualizar_status(pedido_id, 'devolvido')
            return True
        except Exception as e:
            print(f"Erro ao registrar devolução: {e}")
            return False


class ClienteDAO:
    """Gerencia clientes/customers"""

    def __init__(self, db):
        self.db = db

    def obter_todos(self):
        """Retorna todos os customers"""
        return self.db.executar("SELECT * FROM customers ORDER BY nome")

    def obter_por_id(self, cid):
        return self.db.executar("SELECT * FROM customers WHERE id=%s", (cid,))

    def criar(self, nome, telefone='', endereco=''):
        return self.db.executar(
            "INSERT INTO customers (nome, telefone, endereco, order_count, fidelidade, favoritos, last_order_at) VALUES (%s,%s,%s,0,0,'',NOW())",
            (nome, telefone or '', endereco or '')
        )

    def atualizar(self, cid, nome, telefone, endereco):
        return self.db.executar(
            "UPDATE customers SET nome=%s, telefone=%s, endereco=%s WHERE id=%s",
            (nome, telefone or '', endereco or '', cid)
        )

    def deletar(self, cid):
        return self.db.executar("DELETE FROM customers WHERE id=%s", (cid,))
