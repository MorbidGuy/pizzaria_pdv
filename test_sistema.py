"""
Script de Teste - Valida o sistema de criação de pedidos
Execute: python test_sistema.py
"""

from database import Database, PedidoDAO, ProdutoDAO
from utils import limpar_telefone, validar_observacoes, formatar_endereco, extrair_complemento_endereco

print("=" * 60)
print("🧪 TESTE DO SISTEMA - PEDIDOS")
print("=" * 60)

db = Database()

if db.conn:
    print("✓ Conectado ao MySQL")
    
    pedidos_dao = PedidoDAO(db)
    
    print("\n📝 Criando pedido de teste...")
    pid = pedidos_dao.criar(
        cliente_nome="João Silva",
        cliente_fone="(11) 98765-4321",
        observacoes="sem cebola",
        cliente_endereco_rua="Travessa Casa Nobre",
        cliente_endereco_numero="20",
        cliente_endereco_complemento="Apto 2"
    )
    
    if pid:
        print(f"✓ Pedido criado com ID: {pid}")
        
        produtos_dao = ProdutoDAO(db)
        pizzas = produtos_dao.obter_todos()
        if pizzas:
            primeira_pizza = pizzas[0]
            print(f"\n🍕 Adicionando pizza: {primeira_pizza['nome']}")
            sucesso = pedidos_dao.adicionar_item(
                pedido_id=pid,
                produto_id=primeira_pizza['id'],
                quantidade=1,
                ingredientes_adicionais="sem cebola"
            )
            
            if sucesso:
                print(f"✓ Item adicionado ao pedido")
                
                total = pedidos_dao.obter_total(pid)
                print(f"✓ Total do pedido: R$ {total:.2f}")
                
                print("\n👥 Registrando fidelidade do cliente...")
                reg = pedidos_dao.registrar_fidelidade(pid)
                print(f"✓ Fidelidade registrada: {reg}")
                
                print("\n📋 Verificando dados salvos no banco...")
                pedido = pedidos_dao.obter_por_id(pid)
                if pedido:
                    print(f"✓ Cliente: {pedido.get('cliente_nome')}")
                    print(f"✓ Telefone: {pedido.get('cliente_fone')}")
                    print(f"✓ Rua: {pedido.get('cliente_endereco_rua')}")
                    print(f"✓ Número: {pedido.get('cliente_endereco_numero')}")
                    print(f"✓ Complemento: {pedido.get('cliente_endereco_complemento')}")
                    print(f"✓ Status: {pedido.get('status')}")
                else:
                    print("✗ Erro ao recuperar pedido")
            else:
                print("✗ Erro ao adicionar item")
    else:
        print("✗ Erro ao criar pedido")
    
    db.close()
    print("\n✅ TESTE CONCLUÍDO!")
else:
    print("✗ Erro de conexão")
