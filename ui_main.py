"""
Interface Principal - PyQt5
Sistema de Pedidos + Administração - PROFISSIONAL E INTUITIVA
"""

import sys
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTabWidget, QLabel, QPushButton, QLineEdit, 
                             QSpinBox, QComboBox, QTableWidget, QTableWidgetItem,
                             QMessageBox, QDialog, QListWidget, QListWidgetItem,
                             QTextEdit, QGroupBox, QScrollArea, QHeaderView,
                             QDoubleSpinBox, QFormLayout, QCheckBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QIcon, QColor
from database import Database, ProdutoDAO, IngredienteDAO, EstoqueDAO, PedidoDAO
from utils import formatar_endereco
from settings import get_setting, set_setting, get_all_settings
import db_setup

class AbaHistorico(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(10)
        self.tabela.setHorizontalHeaderLabels(["ID", "Cliente", "Telefone", "Endereço", "Total", "Status", "Pago", "Concluído", "Entregue", "Data"])
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SingleSelection)
        self.tabela.doubleClicked.connect(self.mostrar_detalhes)
        layout.addWidget(self.tabela)

        btns = QHBoxLayout()
        btn_recarregar = QPushButton("🔄 Recarregar")
        btn_recarregar.clicked.connect(self.carregar_pedidos)
        btns.addWidget(btn_recarregar)
        layout.addLayout(btns)

        self.carregar_pedidos()

    def carregar_pedidos(self):
        pedidos = self.parent.pedidos_dao.obter_todos() or []
        self.tabela.setRowCount(len(pedidos))
        for row, p in enumerate(pedidos):
            total = self.parent.pedidos_dao.obter_total(p['id'])
            rua = p.get('cliente_endereco_rua', '')
            numero = p.get('cliente_endereco_numero', '')
            complemento = p.get('cliente_endereco_complemento', '')
            endereco = formatar_endereco(rua, numero, complemento)
            
            self.tabela.setItem(row, 0, QTableWidgetItem(str(p['id'])))
            self.tabela.setItem(row, 1, QTableWidgetItem(p.get('cliente_nome') or ''))
            self.tabela.setItem(row, 2, QTableWidgetItem(p.get('cliente_fone') or ''))
            self.tabela.setItem(row, 3, QTableWidgetItem(endereco))
            self.tabela.setItem(row, 4, QTableWidgetItem(f"R$ {total:.2f}"))
            status = p.get('status') or ''
            pago_flag = None
            concluido_flag = None
            entregue_flag = None
            if 'pago' in p:
                pago_flag = bool(int(p.get('pago') or 0))
            if 'concluido' in p:
                concluido_flag = bool(int(p.get('concluido') or 0))
            if 'entregue' in p:
                entregue_flag = bool(int(p.get('entregue') or 0))

            if pago_flag is None:
                pago_flag = True if status.lower() in ('pago','pago_entregue','entregue') else False
            if concluido_flag is None:
                concluido_flag = True if status.lower() in ('concluido','entregue') else False
            if entregue_flag is None:
                entregue_flag = True if status.lower() in ('entregue','concluido') else False

            self.tabela.setItem(row, 5, QTableWidgetItem(status))
            self.tabela.setItem(row, 6, QTableWidgetItem('Sim' if pago_flag else 'Não'))
            self.tabela.setItem(row, 7, QTableWidgetItem('Sim' if concluido_flag else 'Não'))
            self.tabela.setItem(row, 8, QTableWidgetItem('Sim' if entregue_flag else 'Não'))
            self.tabela.setItem(row, 9, QTableWidgetItem(str(p.get('data_criacao'))))

    def mostrar_detalhes(self):
        row = self.tabela.currentRow()
        if row < 0:
            return
        pid = int(self.tabela.item(row, 0).text())
        itens = self.parent.pedidos_dao.obter_itens(pid) or []
        texto = ''
        for it in itens:
            texto += f"{it.get('quantidade')}x {it.get('nome')} - R$ {float(it.get('subtotal') or 0):.2f} \n  Extras: {it.get('ingredientes_adicionais') or '-'}\n\n"

        dlg = QDialog(self)
        dlg.setWindowTitle(f"Detalhes Pedido #{pid}")
        dlg.setGeometry(100,100,500,400)
        layout = QVBoxLayout(dlg)
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setText(texto)
        layout.addWidget(txt)
        btn = QPushButton("Fechar")
        btn.clicked.connect(dlg.accept)
        layout.addWidget(btn)
        btns = QHBoxLayout()
        btn_pago = QPushButton("💵 Marcar como Pago")
        btn_concluido = QPushButton("✅ Marcar como Concluído")
        btn_entregue = QPushButton("📦 Marcar como Entregue")
        def marcar_pago():
            try:
                self.parent.pedidos_dao.marcar_pago(pid)
            except Exception:
                self.parent.pedidos_dao.atualizar_status(pid, 'preparando')
            QMessageBox.information(self, "Atualizado", "Pedido marcado como pago.")
            dlg.accept()
            self.carregar_pedidos()
        def marcar_concluido():
            try:
                self.parent.pedidos_dao.marcar_concluido(pid)
            except Exception:
                self.parent.pedidos_dao.atualizar_status(pid, 'pronto')
            QMessageBox.information(self, "Atualizado", "Pedido marcado como concluído.")
            dlg.accept()
            self.carregar_pedidos()
        def marcar_entregue():
            self.parent.pedidos_dao.finalizar_pedido(pid)
            QMessageBox.information(self, "Atualizado", "Pedido marcado como entregue.")
            dlg.accept()
            self.carregar_pedidos()
        btn_pago.clicked.connect(marcar_pago)
        btn_concluido.clicked.connect(marcar_concluido)
        btn_entregue.clicked.connect(marcar_entregue)
        btns.addWidget(btn_pago)
        btns.addWidget(btn_concluido)
        btns.addWidget(btn_entregue)
        layout.addLayout(btns)
        dlg.exec_()

class JanelaPrincipal(QMainWindow):
    """Janela principal - Menu com abas profissional"""
    
    def __init__(self):
        super().__init__()
        self.db = Database()
        
        if not self.db.conn:
            QMessageBox.critical(self, "Erro", "❌ Não conectou ao MySQL!")
            sys.exit(1)
        
        self.setWindowTitle("🍕 PIZZARIA PDV - SISTEMA COMPLETO")
        self.setGeometry(0, 0, 1600, 950)
        self.showMaximized()
        
        self.produtos_dao = ProdutoDAO(self.db)
        self.ingredientes_dao = IngredienteDAO(self.db)
        self.estoque_dao = EstoqueDAO(self.db)
        self.pedidos_dao = PedidoDAO(self.db)
        
        self.abas = QTabWidget()
        self.setCentralWidget(self.abas)
        
        self.aba_pedidos = AbaPedidos(self)
        self.abas.addTab(self.aba_pedidos, "📝 NOVO PEDIDO")
        
        self.aba_pizzas = AbaPizzas(self)
        self.abas.addTab(self.aba_pizzas, "🍕 Gerenciar Pizzas")
        
        self.aba_ingredientes = AbaIngredientes(self)
        self.abas.addTab(self.aba_ingredientes, "🧂 Gerenciar Ingredientes")
        
        self.aba_estoque = AbaEstoque(self)
        self.abas.addTab(self.aba_estoque, "📦 Estoque")
        
        self.aba_historico = AbaHistorico(self)
        self.abas.addTab(self.aba_historico, "📊 Pedidos")

        try:
            self.aba_config = AbaConfiguracoes(self)
            self.abas.addTab(self.aba_config, "⚙️ Configurações")
        except Exception:
            pass
        
        try:
            self.clientes_dao = getattr(self, 'clientes_dao', None) or None
            if hasattr(self.db, 'conn'):
                from database import ClienteDAO
                self.clientes_dao = ClienteDAO(self.db)
            self.aba_clientes = AbaClientes(self)
            self.abas.addTab(self.aba_clientes, "👥 Clientes")
        except Exception:
            pass
        
        self.aplicar_estilo()
    
    def aplicar_estilo(self):
        """Aplica estilo profissional"""
        self.setStyleSheet("""
            QMainWindow { 
                background-color: #f8f9fa; 
            }
            
            QTabWidget::pane { 
                border: 1px solid #dee2e6;
                background-color: #ffffff;
            }
            
            QTabBar {
                background-color: #f8f9fa;
            }
            
            QTabBar::tab { 
                background-color: #e9ecef; 
                color: #495057;
                padding: 12px 24px;
                margin-right: 2px;
                border: 1px solid #dee2e6;
                border-bottom: none;
                font-weight: bold;
            }
            
            QTabBar::tab:selected { 
                background-color: #0d6efd;
                color: white;
                border: 1px solid #0d6efd;
            }
            
            QTabBar::tab:hover {
                background-color: #0d6efd;
                color: white;
            }
            
            QPushButton { 
                background-color: #0d6efd; 
                color: white; 
                border: none; 
                padding: 10px 16px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 11px;
            }
            
            QPushButton:hover { 
                background-color: #0b5ed7;
            }
            
            QPushButton:pressed {
                background-color: #0a58ca;
            }
            
            QLineEdit { 
                padding: 8px;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                background-color: #ffffff;
            }
            
            QLineEdit:focus {
                border: 2px solid #0d6efd;
            }
            
            QSpinBox, QDoubleSpinBox { 
                padding: 8px;
                border: 1px solid #dee2e6;
                border-radius: 4px;
            }
            
            QSpinBox:focus, QDoubleSpinBox:focus {
                border: 2px solid #0d6efd;
            }
            
            QComboBox { 
                padding: 8px;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                background-color: #ffffff;
            }
            
            QComboBox:focus {
                border: 2px solid #0d6efd;
            }
            
            QTextEdit {
                border: 1px solid #dee2e6;
                border-radius: 4px;
            }
            
            QTextEdit:focus {
                border: 2px solid #0d6efd;
            }
            
            QLabel { 
                color: #212529;
                font-size: 11px;
            }
            
            QGroupBox {
                color: #212529;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 8px;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
            
            QTableWidget {
                border: 1px solid #dee2e6;
                gridline-color: #dee2e6;
                background-color: #ffffff;
            }
            
            QHeaderView::section {
                background-color: #e9ecef;
                color: #212529;
                padding: 5px;
                border: none;
                font-weight: bold;
            }
            
            QScrollBar {
                background-color: #f8f9fa;
            }
        """)


class AbaPedidos(QWidget):
    """Aba para criar novo pedido - PROFISSIONAL E INTUITIVA"""
    
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.pedido_atual = None
        self.itens_pedido = []
        self.init_ui()
    
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        esquerda = QVBoxLayout()
        
        grupo_cliente = QGroupBox("👤 Dados do Cliente")
        form_cliente = QFormLayout()
        
        self.nome_input = QLineEdit()
        self.nome_input.setPlaceholderText("Digite o nome do cliente")
        self.nome_input.setMinimumHeight(35)
        form_cliente.addRow("Nome:", self.nome_input)
        
        self.fone_input = QLineEdit()
        self.fone_input.setPlaceholderText("(11) 99999-9999 ou 11999999999")
        self.fone_input.setMinimumHeight(35)
        form_cliente.addRow("Telefone:", self.fone_input)
        
        self.endereco_rua_input = QLineEdit()
        self.endereco_rua_input.setPlaceholderText("Ex: Travessa Casa Nobre")
        self.endereco_rua_input.setMinimumHeight(35)
        form_cliente.addRow("Rua/Avenida:", self.endereco_rua_input)
        
        self.endereco_numero_input = QLineEdit()
        self.endereco_numero_input.setPlaceholderText("Ex: 20")
        self.endereco_numero_input.setMinimumHeight(35)
        self.endereco_numero_input.setMaximumWidth(100)
        form_cliente.addRow("Número:", self.endereco_numero_input)
        
        self.endereco_comp_input = QLineEdit()
        self.endereco_comp_input.setPlaceholderText("Ex: Apto 2, Bloco 3A (opcional)")
        self.endereco_comp_input.setMinimumHeight(35)
        form_cliente.addRow("Complemento:", self.endereco_comp_input)
        
        self.obs_input = QTextEdit()
        self.obs_input.setMaximumHeight(70)
        self.obs_input.setPlaceholderText("Ex: sem cebola, sem alho, sem molho...")
        form_cliente.addRow("Observações:", self.obs_input)
        
        grupo_cliente.setLayout(form_cliente)
        esquerda.addWidget(grupo_cliente)
        
        grupo_pizza = QGroupBox("🍕 Adicionar Pizzas")
        form_pizza = QFormLayout()
        
        self.combo_pizzas = QComboBox()
        self.combo_pizzas.setMinimumHeight(35)
        self.combo_pizzas.setFont(QFont("Arial", 11))
        self.combo_pizzas.currentIndexChanged.connect(self.atualizar_preco_pizza)
        form_pizza.addRow("Pizza:", self.combo_pizzas)

        self.chk_meia = QCheckBox("Meia a Meia (meio a meio)")
        self.chk_meia.toggled.connect(self._toggle_meia)
        form_pizza.addRow(self.chk_meia)

        self.combo_pizzas2 = QComboBox()
        self.combo_pizzas2.setMinimumHeight(35)
        self.combo_pizzas2.setFont(QFont("Arial", 11))
        self.combo_pizzas2.currentIndexChanged.connect(self.atualizar_preco_pizza)
        self.combo_pizzas2.setVisible(False)
        form_pizza.addRow("Meio 2:", self.combo_pizzas2)

        self.extras_input2 = QLineEdit()
        self.extras_input2.setPlaceholderText("Ex: +ovo, -cebola (apenas para meio 2)")
        self.extras_input2.setMinimumHeight(35)
        self.extras_input2.setVisible(False)
        form_pizza.addRow("Modificações (Meio 2):", self.extras_input2)
        
        layout_preco = QHBoxLayout()
        self.lbl_preco = QLabel("R$ 0,00")
        self.lbl_preco.setFont(QFont("Arial", 12, QFont.Bold))
        self.lbl_preco.setStyleSheet("color: #27ae60;")
        layout_preco.addWidget(self.lbl_preco)
        layout_preco.addStretch()
        form_pizza.addRow("Preço:", layout_preco)
        
        layout_qty = QHBoxLayout()
        self.spin_qty = QSpinBox()
        self.spin_qty.setMinimum(1)
        self.spin_qty.setMaximum(100)
        self.spin_qty.setValue(1)
        self.spin_qty.setMinimumHeight(35)
        layout_qty.addWidget(self.spin_qty)
        layout_qty.addStretch()
        form_pizza.addRow("Quantidade:", layout_qty)
        
        self.extras_input = QLineEdit()
        self.extras_input.setPlaceholderText("Ex: +queijo, +bacon, -cebola")
        self.extras_input.setMinimumHeight(35)
        form_pizza.addRow("Modificações:", self.extras_input)
        
        btn_adicionar = QPushButton("➕ ADICIONAR AO CARRINHO")
        btn_adicionar.setMinimumHeight(45)
        btn_adicionar.setFont(QFont("Arial", 11, QFont.Bold))
        btn_adicionar.clicked.connect(self.adicionar_item)
        form_pizza.addRow(btn_adicionar)
        
        grupo_pizza.setLayout(form_pizza)
        esquerda.addWidget(grupo_pizza)
        
        esquerda.addStretch()
        
        direita = QVBoxLayout()
        
        grupo_carrinho = QGroupBox("🛒 Carrinho do Pedido")
        layout_carrinho = QVBoxLayout()
        
        self.tabela_itens = QTableWidget()
        self.tabela_itens.setColumnCount(5)
        self.tabela_itens.setHorizontalHeaderLabels(["Pizza", "Qtd", "Preço Unit.", "Modificações", "Subtotal"])
        self.tabela_itens.horizontalHeader().setStretchLastSection(False)
        self.tabela_itens.setColumnWidth(0, 150)
        self.tabela_itens.setColumnWidth(1, 50)
        self.tabela_itens.setColumnWidth(2, 90)
        self.tabela_itens.setColumnWidth(3, 150)
        self.tabela_itens.setColumnWidth(4, 90)
        self.tabela_itens.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela_itens.setSelectionMode(QTableWidget.SingleSelection)
        self.tabela_itens.setMinimumHeight(250)
        layout_carrinho.addWidget(self.tabela_itens)
        
        layout_total = QHBoxLayout()
        layout_total.addStretch()
        lbl_total_texto = QLabel("TOTAL DO PEDIDO:")
        lbl_total_texto.setFont(QFont("Arial", 13, QFont.Bold))
        layout_total.addWidget(lbl_total_texto)
        
        self.lbl_total = QLabel("R$ 0,00")
        self.lbl_total.setFont(QFont("Arial", 16, QFont.Bold))
        self.lbl_total.setStyleSheet("color: #27ae60; background-color: #f0fff4; padding: 10px; border-radius: 5px;")
        layout_total.addWidget(self.lbl_total)
        
        layout_carrinho.addLayout(layout_total)
        
        grupo_carrinho.setLayout(layout_carrinho)
        direita.addWidget(grupo_carrinho)
        
        layout_botoes = QHBoxLayout()
        
        btn_remover = QPushButton("❌ REMOVER ITEM")
        btn_remover.setMinimumHeight(45)
        btn_remover.clicked.connect(self.remover_item)
        btn_remover.setStyleSheet("background-color: #dc3545;")
        layout_botoes.addWidget(btn_remover)
        
        btn_limpar = QPushButton("🗑️ LIMPAR CARRINHO")
        btn_limpar.setMinimumHeight(45)
        btn_limpar.clicked.connect(self.limpar_carrinho)
        btn_limpar.setStyleSheet("background-color: #6c757d;")
        layout_botoes.addWidget(btn_limpar)
        
        btn_confirmar = QPushButton("✅ CONFIRMAR PEDIDO")
        btn_confirmar.setMinimumHeight(45)
        btn_confirmar.setFont(QFont("Arial", 12, QFont.Bold))
        btn_confirmar.clicked.connect(self.confirmar_pedido)
        layout_botoes.addWidget(btn_confirmar)
        
        direita.addLayout(layout_botoes)
        
        layout.addLayout(esquerda, 1)
        layout.addLayout(direita, 1)
        
        self.carregar_pizzas()
        try:
            self.restaurar_pedido_pendente()
        except Exception:
            pass
    
    def carregar_pizzas(self):
        """Carrega lista de pizzas"""
        self.combo_pizzas.clear()
        self.combo_pizzas2.clear()
        pizzas = self.parent.produtos_dao.obter_todos()
        for pizza in pizzas:
            nome_completo = f"{pizza['nome']}"
            self.combo_pizzas.addItem(nome_completo, pizza)
            self.combo_pizzas2.addItem(nome_completo, pizza)
        self.atualizar_preco_pizza()
    
    def atualizar_preco_pizza(self):
        """Atualiza preço exibido"""
        if getattr(self, 'chk_meia', None) and self.chk_meia.isChecked():
            idx1 = self.combo_pizzas.currentIndex()
            idx2 = self.combo_pizzas2.currentIndex()
            p1 = self.combo_pizzas.itemData(idx1) if idx1 >= 0 else None
            p2 = self.combo_pizzas2.itemData(idx2) if idx2 >= 0 else None
            preço = 0
            if p1:
                preço = max(preço, float(p1['preco']))
            if p2:
                preço = max(preço, float(p2['preco']))
            self.lbl_preco.setText(f"R$ {preço:.2f}")
            return

        idx = self.combo_pizzas.currentIndex()
        if idx >= 0:
            pizza = self.combo_pizzas.itemData(idx)
            if pizza:
                self.lbl_preco.setText(f"R$ {pizza['preco']:.2f}")

    def _toggle_meia(self, checked):
        """Mostra/oculta controles do segundo lado da pizza meia-a-meia."""
        try:
            self.combo_pizzas2.setVisible(bool(checked))
            self.extras_input2.setVisible(bool(checked))
        except Exception:
            pass
        self.atualizar_preco_pizza()
    
    def adicionar_item(self):
        """Adiciona item ao carrinho"""
        nome_text = self.nome_input.text().strip()
        allow_guest = get_setting('allow_guest_orders', True)
        if not nome_text:
            if allow_guest:
                nome = ""
            else:
                resp = QMessageBox.question(
                    self,
                    "Cliente não informado",
                    "O cliente não informou o nome. Deseja prosseguir sem identificar o cliente?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if resp == QMessageBox.No:
                    return
                nome = ""

        if not self.pedido_atual:
            fone = self.fone_input.text().strip()
            endereco_rua = self.endereco_rua_input.text().strip()
            endereco_numero = self.endereco_numero_input.text().strip()
            endereco_comp = self.endereco_comp_input.text().strip()
            obs = self.obs_input.toPlainText().strip()
            self.pedido_atual = self.parent.pedidos_dao.criar(nome, fone, obs, endereco_rua, endereco_numero, endereco_comp)
            try:
                self.parent.pedidos_dao.reservar_estoque(self.pedido_atual)
            except Exception:
                pass
        
        qtd = self.spin_qty.value()

        if getattr(self, 'chk_meia', None) and self.chk_meia.isChecked():
            idx1 = self.combo_pizzas.currentIndex()
            idx2 = self.combo_pizzas2.currentIndex()
            p1 = self.combo_pizzas.itemData(idx1) if idx1 >= 0 else None
            p2 = self.combo_pizzas2.itemData(idx2) if idx2 >= 0 else None
            extras1 = self.extras_input.text().strip()
            extras2 = self.extras_input2.text().strip()

            if not p1 or not p2:
                QMessageBox.warning(self, "Aviso", "Selecione as duas metades da pizza!")
                return

            preço = max(float(p1['preco']), float(p2['preco']))
            produto_id = p1['id'] if float(p1['preco']) >= float(p2['preco']) else p2['id']

            resumo_extras = f"Meio1: {p1['nome']} ({extras1 if extras1 else '-'}) / Meio2: {p2['nome']} ({extras2 if extras2 else '-'})"

            self.parent.pedidos_dao.adicionar_item(self.pedido_atual, produto_id, qtd, resumo_extras)

            row = self.tabela_itens.rowCount()
            self.tabela_itens.insertRow(row)
            self.tabela_itens.setItem(row, 0, QTableWidgetItem(f"Meia: {p1['nome']} / {p2['nome']}"))
            self.tabela_itens.setItem(row, 1, QTableWidgetItem(str(qtd)))
            self.tabela_itens.setItem(row, 2, QTableWidgetItem(f"R$ {preço:.2f}"))
            self.tabela_itens.setItem(row, 3, QTableWidgetItem(resumo_extras))
            subtotal = preço * qtd
            self.tabela_itens.setItem(row, 4, QTableWidgetItem(f"R$ {subtotal:.2f}"))

            self.itens_pedido.append({'pizza': {'id': produto_id, 'nome': f"Meia: {p1['nome']} / {p2['nome']}", 'preco': preço}, 'qtd': qtd, 'extras': resumo_extras})

        else:
            idx = self.combo_pizzas.currentIndex()
            pizza = self.combo_pizzas.itemData(idx)
            produto_id = pizza['id']
            extras = self.extras_input.text().strip()
            
            if extras:
                from utils import validar_observacoes
                ingredientes = self.parent.ingredientes_dao.obter_todos() or []
                validacao = validar_observacoes(pizza['nome'], ingredientes, extras)
                
                if not validacao['valido'] and validacao['avisos']:
                    avisos_txt = '\n'.join(validacao['avisos'])
                    resposta = QMessageBox.warning(
                        self, 
                        "⚠️ Aviso - Ingredientes não encontrados", 
                        f"Problemas detectados:\n\n{avisos_txt}\n\nDeseja continuar mesmo assim?",
                        QMessageBox.Yes | QMessageBox.No
                    )
                    if resposta == QMessageBox.No:
                        return

            self.parent.pedidos_dao.adicionar_item(self.pedido_atual, produto_id, qtd, extras)

            row = self.tabela_itens.rowCount()
            self.tabela_itens.insertRow(row)

            self.tabela_itens.setItem(row, 0, QTableWidgetItem(pizza['nome']))
            self.tabela_itens.setItem(row, 1, QTableWidgetItem(str(qtd)))
            self.tabela_itens.setItem(row, 2, QTableWidgetItem(f"R$ {pizza['preco']:.2f}"))
            self.tabela_itens.setItem(row, 3, QTableWidgetItem(extras if extras else "-"))
            subtotal = pizza['preco'] * qtd
            self.tabela_itens.setItem(row, 4, QTableWidgetItem(f"R$ {subtotal:.2f}"))

            self.itens_pedido.append({
                'pizza': pizza,
                'qtd': qtd,
                'extras': extras
            })
        
        self.extras_input.clear()
        self.spin_qty.setValue(1)
        self.atualizar_total()
    
    def remover_item(self):
        """Remove item da tabela"""
        row = self.tabela_itens.currentRow()
        if row >= 0:
            self.tabela_itens.removeRow(row)
            if row < len(self.itens_pedido):
                self.itens_pedido.pop(row)
            self.atualizar_total()
        else:
            QMessageBox.warning(self, "Aviso", "Selecione um item para remover!")
    
    def limpar_carrinho(self):
        """Limpa todo o carrinho"""
        resp = QMessageBox.question(self, "Confirmar", "Deseja limpar o carrinho?")
        if resp == QMessageBox.Yes:
            self.tabela_itens.setRowCount(0)
            self.nome_input.clear()
            self.fone_input.clear()
            self.endereco_rua_input.clear()
            self.endereco_numero_input.clear()
            self.endereco_comp_input.clear()
            self.obs_input.clear()
            self.pedido_atual = None
            self.itens_pedido = []
            self.atualizar_total()
    
    def atualizar_total(self):
        """Calcula total"""
        total = 0
        for row in range(self.tabela_itens.rowCount()):
            item = self.tabela_itens.item(row, 4)
            valor = float(item.text().replace("R$ ", "").replace(",", "."))
            total += valor
        self.lbl_total.setText(f"R$ {total:.2f}".replace(".", ","))
    
    def confirmar_pedido(self):
        """Confirma e salva pedido"""
        if self.tabela_itens.rowCount() == 0:
            QMessageBox.warning(self, "Aviso", "Adicione pizzas ao carrinho!")
            return
        
        endereco_completo = formatar_endereco(
            self.endereco_rua_input.text(),
            self.endereco_numero_input.text(),
            self.endereco_comp_input.text()
        )
        
        total = self.parent.pedidos_dao.obter_total(self.pedido_atual)
        
        msg = f"""
PEDIDO CONFIRMADO! ✅

Cliente: {self.nome_input.text()}
Telefone: {self.fone_input.text() or 'Não informado'}
Endereço: {endereco_completo or 'Não informado'}
Total: R$ {total:.2f}
Itens: {self.tabela_itens.rowCount()}

O pedido foi salvo no banco de dados.
        """
        try:
            self.parent.pedidos_dao.registrar_fidelidade(self.pedido_atual)
        except Exception:
            pass

        QMessageBox.information(self, "Sucesso", msg)
        self.limpar_carrinho()

    def restaurar_pedido_pendente(self):
        """Restaura o último pedido pendente do banco para a UI (se existir)."""
        pedido = self.parent.pedidos_dao.obter_ultimo_pendente()
        if not pedido:
            return

        pid = pedido['id']
        itens = self.parent.pedidos_dao.obter_itens(pid)
        if not itens:
            return

        self.pedido_atual = pid
        self.nome_input.setText(pedido.get('cliente_nome') or '')
        self.fone_input.setText(pedido.get('cliente_fone') or '')
        self.endereco_rua_input.setText(pedido.get('cliente_endereco_rua') or '')
        self.endereco_numero_input.setText(pedido.get('cliente_endereco_numero') or '')
        self.endereco_comp_input.setText(pedido.get('cliente_endereco_complemento') or '')

        self.tabela_itens.setRowCount(0)
        self.itens_pedido = []
        for it in itens:
            row = self.tabela_itens.rowCount()
            self.tabela_itens.insertRow(row)

            nome = it.get('nome')
            qtd = it.get('quantidade')
            preco = float(it.get('preco') or 0)
            extras = it.get('ingredientes_adicionais') or '-'
            subtotal = float(it.get('subtotal') or (preco * qtd))

            self.tabela_itens.setItem(row, 0, QTableWidgetItem(nome))
            self.tabela_itens.setItem(row, 1, QTableWidgetItem(str(qtd)))
            self.tabela_itens.setItem(row, 2, QTableWidgetItem(f"R$ {preco:.2f}"))
            self.tabela_itens.setItem(row, 3, QTableWidgetItem(extras))
            self.tabela_itens.setItem(row, 4, QTableWidgetItem(f"R$ {subtotal:.2f}"))

            pizza_obj = {'id': it.get('produto_id'), 'nome': nome, 'preco': preco}
            self.itens_pedido.append({'pizza': pizza_obj, 'qtd': qtd, 'extras': extras})

        self.atualizar_total()


class AbaPizzas(QWidget):
    """Gerenciar pizzas - Profissional"""
    
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        grupo_add = QGroupBox("➕ Adicionar Nova Pizza")
        form_add = QFormLayout()
        
        self.nome_pizza = QLineEdit()
        self.nome_pizza.setPlaceholderText("Ex: Margherita, Calabresa, etc")
        self.nome_pizza.setMinimumHeight(35)
        form_add.addRow("Nome da Pizza:", self.nome_pizza)
        
        self.preco_pizza = QDoubleSpinBox()
        self.preco_pizza.setMinimum(0.00)
        self.preco_pizza.setMaximum(999.99)
        self.preco_pizza.setValue(25.00)
        self.preco_pizza.setSingleStep(0.50)
        self.preco_pizza.setMinimumHeight(35)
        form_add.addRow("Preço (R$):", self.preco_pizza)
        
        self.desc_pizza = QLineEdit()
        self.desc_pizza.setPlaceholderText("Ex: Tomate, Mozzarella, Orégano")
        self.desc_pizza.setMinimumHeight(35)
        form_add.addRow("Descrição/Ingredientes:", self.desc_pizza)
        
        btn_add = QPushButton("➕ ADICIONAR PIZZA")
        btn_add.setMinimumHeight(45)
        btn_add.setFont(QFont("Arial", 11, QFont.Bold))
        btn_add.clicked.connect(self.adicionar_pizza)
        form_add.addRow(btn_add)
        
        grupo_add.setLayout(form_add)
        layout.addWidget(grupo_add)
        
        grupo_lista = QGroupBox("🍕 Pizzas Cadastradas")
        layout_lista = QVBoxLayout()
        
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(5)
        self.tabela.setHorizontalHeaderLabels(["ID", "Nome", "Preço", "Descrição", "Status"])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.setColumnWidth(0, 50)
        self.tabela.setColumnWidth(1, 150)
        self.tabela.setColumnWidth(2, 100)
        self.tabela.setColumnWidth(3, 250)
        self.tabela.setColumnWidth(4, 80)
        self.tabela.setMinimumHeight(300)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SingleSelection)
        layout_lista.addWidget(self.tabela)
        
        layout_botoes = QHBoxLayout()

        btn_importar = QPushButton("📥 IMPORTAR PADRÃO")
        btn_importar.setMinimumHeight(40)
        btn_importar.setToolTip("Insere a lista pré-feita de pizzas e ingredientes")
        btn_importar.clicked.connect(self.importar_padrao)
        layout_botoes.addWidget(btn_importar)

        btn_editar = QPushButton("✏️ EDITAR SELECIONADA")
        btn_editar.setMinimumHeight(40)
        btn_editar.clicked.connect(self.editar_pizza)
        layout_botoes.addWidget(btn_editar)

        btn_deletar = QPushButton("🗑️ DELETAR SELECIONADA")
        btn_deletar.setMinimumHeight(40)
        btn_deletar.setStyleSheet("background-color: #dc3545;")
        btn_deletar.clicked.connect(self.deletar_pizza)
        layout_botoes.addWidget(btn_deletar)

        btn_deletar_tudo = QPushButton("🧨 DELETAR TODAS AS PIZZAS")
        btn_deletar_tudo.setMinimumHeight(40)
        btn_deletar_tudo.setStyleSheet("background-color: #b02a37;")
        btn_deletar_tudo.clicked.connect(self.deletar_todas_pizzas)
        layout_botoes.addWidget(btn_deletar_tudo)

        btn_recarregar = QPushButton("🔄 RECARREGAR")
        btn_recarregar.setMinimumHeight(40)
        btn_recarregar.setStyleSheet("background-color: #6c757d;")
        btn_recarregar.clicked.connect(self.carregar_pizzas)
        layout_botoes.addWidget(btn_recarregar)
        
        layout_lista.addLayout(layout_botoes)
        
        grupo_lista.setLayout(layout_lista)
        layout.addWidget(grupo_lista)
        
        self.carregar_pizzas()
    
    def carregar_pizzas(self):
        """Carrega pizzas da DB"""
        pizzas = self.parent.produtos_dao.obter_todos()
        self.tabela.setRowCount(len(pizzas))
        
        for row, pizza in enumerate(pizzas):
            self.tabela.setItem(row, 0, QTableWidgetItem(str(pizza['id'])))
            self.tabela.setItem(row, 1, QTableWidgetItem(pizza['nome']))
            self.tabela.setItem(row, 2, QTableWidgetItem(f"R$ {pizza['preco']:.2f}"))
            self.tabela.setItem(row, 3, QTableWidgetItem(pizza['descricao']))
            status = "Ativa" if pizza['ativo'] else "Inativa"
            self.tabela.setItem(row, 4, QTableWidgetItem(status))
    
    def adicionar_pizza(self):
        """Adiciona nova pizza"""
        nome = self.nome_pizza.text().strip()
        preco = self.preco_pizza.value()
        desc = self.desc_pizza.text().strip()
        
        if not nome:
            QMessageBox.warning(self, "Aviso", "Digite o nome da pizza!")
            return
        
        if preco <= 0:
            QMessageBox.warning(self, "Aviso", "O preço deve ser maior que zero!")
            return
        
        try:
            self.parent.produtos_dao.criar(nome, desc, preco)
            QMessageBox.information(self, "Sucesso", f"Pizza '{nome}' adicionada com sucesso!")
            self.carregar_pizzas()
            self.nome_pizza.clear()
            self.preco_pizza.setValue(25.00)
            self.desc_pizza.clear()
        except Exception as e:
            QMessageBox.error(self, "Erro", f"Falha ao adicionar: {str(e)}")

    def importar_padrao(self):
        resp = QMessageBox.question(self, "Importar padrão", "Deseja importar a lista padrão de pizzas/ingredientes (pode duplicar itens existentes)?")
        if resp == QMessageBox.Yes:
            try:
                db_setup.inserir_dados_iniciais()
                QMessageBox.information(self, "Sucesso", "Dados padrão inseridos!")
                self.carregar_pizzas()
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Falha ao importar: {e}")

    def deletar_todas_pizzas(self):
        resp = QMessageBox.question(self, "Confirmar", "Deseja realmente deletar todas as pizzas? Esta ação é irreversível.")
        if resp == QMessageBox.Yes:
            self.parent.produtos_dao.deletar_todos()
            QMessageBox.information(self, "Feito", "Todas as pizzas foram deletadas.")
            self.carregar_pizzas()
    
    def editar_pizza(self):
        """Edita pizza selecionada"""
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione uma pizza para editar!")
            return
        
        pid = int(self.tabela.item(row, 0).text())
        nome_atual = self.tabela.item(row, 1).text()
        preco_atual = float(self.tabela.item(row, 2).text().replace("R$ ", "").replace(",", "."))
        desc_atual = self.tabela.item(row, 3).text()
        
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Editar: {nome_atual}")
        dlg.setGeometry(100, 100, 500, 300)
        layout = QVBoxLayout(dlg)
        
        form = QFormLayout()
        
        inp_nome = QLineEdit(nome_atual)
        inp_nome.setMinimumHeight(35)
        form.addRow("Nome:", inp_nome)
        
        inp_preco = QDoubleSpinBox()
        inp_preco.setMinimum(0.00)
        inp_preco.setMaximum(999.99)
        inp_preco.setValue(preco_atual)
        inp_preco.setSingleStep(0.50)
        inp_preco.setMinimumHeight(35)
        form.addRow("Preço (R$):", inp_preco)
        
        inp_desc = QLineEdit(desc_atual)
        inp_desc.setMinimumHeight(35)
        form.addRow("Descrição:", inp_desc)
        
        layout.addLayout(form)
        
        layout_botoes = QHBoxLayout()
        btn_salvar = QPushButton("💾 SALVAR")
        btn_salvar.setMinimumHeight(40)
        btn_cancelar = QPushButton("❌ CANCELAR")
        btn_cancelar.setMinimumHeight(40)
        btn_cancelar.setStyleSheet("background-color: #6c757d;")
        
        layout_botoes.addWidget(btn_salvar)
        layout_botoes.addWidget(btn_cancelar)
        layout.addLayout(layout_botoes)
        
        btn_salvar.clicked.connect(dlg.accept)
        btn_cancelar.clicked.connect(dlg.reject)
        
        if dlg.exec_():
            novo_nome = inp_nome.text().strip()
            novo_preco = inp_preco.value()
            nova_desc = inp_desc.text().strip()
            
            if not novo_nome:
                QMessageBox.warning(self, "Aviso", "Nome não pode ser vazio!")
                return
            
            try:
                self.parent.produtos_dao.atualizar(pid, novo_nome, nova_desc, novo_preco, 1)
                QMessageBox.information(self, "Sucesso", "Pizza atualizada!")
                self.carregar_pizzas()
            except Exception as e:
                QMessageBox.error(self, "Erro", f"Falha ao atualizar: {str(e)}")
    
    def deletar_pizza(self):
        """Deleta pizza"""
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione uma pizza para deletar!")
            return
        
        pid = int(self.tabela.item(row, 0).text())
        nome = self.tabela.item(row, 1).text()
        
        resp = QMessageBox.question(self, "Confirmar Exclusão", 
            f"Deseja realmente deletar a pizza '{nome}'?\n\nEsta ação não pode ser desfeita!",
            QMessageBox.Yes | QMessageBox.No)
        
        if resp == QMessageBox.Yes:
            try:
                self.parent.produtos_dao.deletar(pid)
                QMessageBox.information(self, "Sucesso", "Pizza deletada!")
                self.carregar_pizzas()
            except Exception as e:
                QMessageBox.error(self, "Erro", f"Falha ao deletar: {str(e)}")


class AbaIngredientes(QWidget):
    """Gerenciar ingredientes - Profissional"""
    
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        grupo_add = QGroupBox("➕ Adicionar Novo Ingrediente")
        form_add = QFormLayout()
        
        self.nome_ing = QLineEdit()
        self.nome_ing.setPlaceholderText("Ex: Queijo Mozzarella, Calabresa, etc")
        self.nome_ing.setMinimumHeight(35)
        form_add.addRow("Nome:", self.nome_ing)
        
        self.custo_ing = QDoubleSpinBox()
        self.custo_ing.setMinimum(0.00)
        self.custo_ing.setMaximum(999.99)
        self.custo_ing.setValue(2.50)
        self.custo_ing.setSingleStep(0.10)
        self.custo_ing.setMinimumHeight(35)
        form_add.addRow("Custo Unitário (R$):", self.custo_ing)
        
        btn_add = QPushButton("➕ ADICIONAR INGREDIENTE")
        btn_add.setMinimumHeight(45)
        btn_add.setFont(QFont("Arial", 11, QFont.Bold))
        btn_add.clicked.connect(self.adicionar)
        form_add.addRow(btn_add)
        
        grupo_add.setLayout(form_add)
        layout.addWidget(grupo_add)
        
        grupo_lista = QGroupBox("🧂 Ingredientes Cadastrados")
        layout_lista = QVBoxLayout()
        
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(3)
        self.tabela.setHorizontalHeaderLabels(["ID", "Nome", "Custo Unit."])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.setColumnWidth(0, 50)
        self.tabela.setColumnWidth(1, 200)
        self.tabela.setColumnWidth(2, 100)
        self.tabela.setMinimumHeight(350)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SingleSelection)
        layout_lista.addWidget(self.tabela)
        
        layout_botoes = QHBoxLayout()
        
        btn_editar = QPushButton("✏️ EDITAR SELECIONADO")
        btn_editar.setMinimumHeight(40)
        btn_editar.clicked.connect(self.editar)
        layout_botoes.addWidget(btn_editar)
        
        btn_recarregar = QPushButton("🔄 RECARREGAR")
        btn_recarregar.setMinimumHeight(40)
        btn_recarregar.setStyleSheet("background-color: #6c757d;")
        btn_recarregar.clicked.connect(self.carregar)
        layout_botoes.addWidget(btn_recarregar)
        
        layout_lista.addLayout(layout_botoes)
        
        grupo_lista.setLayout(layout_lista)
        layout.addWidget(grupo_lista)
        
        self.carregar()

    def deletar_todos(self):
        resp = QMessageBox.question(self, "Confirmar", "Deseja realmente deletar todos os ingredientes? Esta ação é irreversível.")
        if resp == QMessageBox.Yes:
            self.parent.ingredientes_dao.deletar_todos()
            QMessageBox.information(self, "Feito", "Todos os ingredientes foram deletados.")
            self.carregar()
    
    def carregar(self):
        """Carrega ingredientes"""
        ings = self.parent.ingredientes_dao.obter_todos()
        self.tabela.setRowCount(len(ings))
        
        for row, ing in enumerate(ings):
            self.tabela.setItem(row, 0, QTableWidgetItem(str(ing['id'])))
            self.tabela.setItem(row, 1, QTableWidgetItem(ing['nome']))
            self.tabela.setItem(row, 2, QTableWidgetItem(f"R$ {ing['custo_unitario']:.2f}"))
    
    def adicionar(self):
        """Adiciona ingrediente"""
        nome = self.nome_ing.text().strip()
        custo = self.custo_ing.value()
        
        if not nome:
            QMessageBox.warning(self, "Aviso", "Digite o nome do ingrediente!")
            return
        
        if custo <= 0:
            QMessageBox.warning(self, "Aviso", "O custo deve ser maior que zero!")
            return
        
        try:
            self.parent.ingredientes_dao.criar(nome, custo)
            QMessageBox.information(self, "Sucesso", f"Ingrediente '{nome}' adicionado!")
            self.carregar()
            self.nome_ing.clear()
            self.custo_ing.setValue(2.50)
        except Exception as e:
            QMessageBox.error(self, "Erro", f"Falha ao adicionar: {str(e)}")
    
    def editar(self):
        """Edita ingrediente"""
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um ingrediente para editar!")
            return
        
        iid = int(self.tabela.item(row, 0).text())
        nome_atual = self.tabela.item(row, 1).text()
        custo_atual = float(self.tabela.item(row, 2).text().replace("R$ ", "").replace(",", "."))
        
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Editar: {nome_atual}")
        dlg.setGeometry(100, 100, 400, 250)
        layout = QVBoxLayout(dlg)
        
        form = QFormLayout()
        
        inp_nome = QLineEdit(nome_atual)
        inp_nome.setMinimumHeight(35)
        form.addRow("Nome:", inp_nome)
        
        inp_custo = QDoubleSpinBox()
        inp_custo.setMinimum(0.00)
        inp_custo.setMaximum(999.99)
        inp_custo.setValue(custo_atual)
        inp_custo.setSingleStep(0.10)
        inp_custo.setMinimumHeight(35)
        form.addRow("Custo Unitário (R$):", inp_custo)
        
        layout.addLayout(form)
        
        layout_botoes = QHBoxLayout()
        btn_salvar = QPushButton("💾 SALVAR")
        btn_salvar.setMinimumHeight(40)
        btn_cancelar = QPushButton("❌ CANCELAR")
        btn_cancelar.setMinimumHeight(40)
        btn_cancelar.setStyleSheet("background-color: #6c757d;")
        
        layout_botoes.addWidget(btn_salvar)
        layout_botoes.addWidget(btn_cancelar)
        layout.addLayout(layout_botoes)
        
        btn_salvar.clicked.connect(dlg.accept)
        btn_cancelar.clicked.connect(dlg.reject)
        
        if dlg.exec_():
            novo_nome = inp_nome.text().strip()
            novo_custo = inp_custo.value()
            
            if not novo_nome:
                QMessageBox.warning(self, "Aviso", "Nome não pode ser vazio!")
                return
            
            try:
                self.parent.ingredientes_dao.atualizar(iid, novo_nome, novo_custo)
                QMessageBox.information(self, "Sucesso", "Ingrediente atualizado!")
                self.carregar()
            except Exception as e:
                QMessageBox.error(self, "Erro", f"Falha ao atualizar: {str(e)}")


class AbaConfiguracoes(QWidget):
    """Aba de configurações rápidas"""

    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        self.chk_negativo = QCheckBox("Permitir estoque negativo")
        self.chk_nome_only = QCheckBox("Cadastrar cliente só com o nome")
        self.chk_guest = QCheckBox("Permitir pedidos sem cadastro (guest)")

        cfg = get_all_settings()
        self.chk_negativo.setChecked(bool(cfg.get('allow_negative_stock', False)))
        self.chk_nome_only.setChecked(bool(cfg.get('register_with_name_only', False)))
        self.chk_guest.setChecked(bool(cfg.get('allow_guest_orders', True)))

        layout.addWidget(self.chk_negativo)
        layout.addWidget(self.chk_nome_only)
        layout.addWidget(self.chk_guest)

        btn_save = QPushButton("💾 Salvar configurações")
        btn_save.setMinimumHeight(40)
        btn_save.clicked.connect(self.salvar)
        layout.addWidget(btn_save)

        layout.addStretch()

    def salvar(self):
        set_setting('allow_negative_stock', bool(self.chk_negativo.isChecked()))
        set_setting('register_with_name_only', bool(self.chk_nome_only.isChecked()))
        set_setting('allow_guest_orders', bool(self.chk_guest.isChecked()))
        QMessageBox.information(self, "Sucesso", "Configurações salvas com sucesso!")


class AbaEstoque(QWidget):
    """Gerenciar estoque"""
    
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        layout_filtro = QHBoxLayout()
        layout_filtro.addWidget(QLabel("Ingrediente:"))
        
        self.combo_ing = QComboBox()
        self.combo_ing.currentIndexChanged.connect(self.carregar_movimentacoes)
        layout_filtro.addWidget(self.combo_ing)
        
        layout_filtro.addStretch()
        layout.addLayout(layout_filtro)
        
        self.lbl_saldo = QLabel("Saldo: 0")
        self.lbl_saldo.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(self.lbl_saldo)
        
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(4)
        self.tabela.setHorizontalHeaderLabels(["Data", "Tipo", "Quantidade", "Saldo"])
        layout.addWidget(self.tabela)
        
        layout_movimento = QHBoxLayout()
        
        layout_movimento.addWidget(QLabel("Movimento:"))
        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems(["Entrada", "Saída"])
        layout_movimento.addWidget(self.combo_tipo)
        
        layout_movimento.addWidget(QLabel("Quantidade:"))
        self.spin_mov = QSpinBox()
        self.spin_mov.setMinimum(1)
        self.spin_mov.setMaximum(1000)
        layout_movimento.addWidget(self.spin_mov)
        
        btn_registrar = QPushButton("Registrar Movimento")
        btn_registrar.clicked.connect(self.registrar_movimento)
        layout_movimento.addWidget(btn_registrar)
        
        layout.addLayout(layout_movimento)
        
        self.carregar_ingredientes()
    
    def carregar_ingredientes(self):
        """Carrega lista de ingredientes"""
        self.combo_ing.clear()
        ings = self.parent.ingredientes_dao.obter_todos()
        for ing in ings:
            self.combo_ing.addItem(ing['nome'], ing['id'])
        self.carregar_movimentacoes()
    
    def carregar_movimentacoes(self):
        """Carrega movimentações do ingrediente selecionado"""
        iid = self.combo_ing.currentData()
        if not iid:
            return
        
        saldo = self.parent.estoque_dao.obter_saldo(iid)
        self.lbl_saldo.setText(f"Saldo Atual: {saldo:.2f} un")
        
        movs = self.parent.estoque_dao.obter_movimentacoes(iid)
        self.tabela.setRowCount(len(movs))
        
        for row, mov in enumerate(movs):
            self.tabela.setItem(row, 0, QTableWidgetItem(str(mov['data'])))
            self.tabela.setItem(row, 1, QTableWidgetItem(mov['tipo'].upper()))
            self.tabela.setItem(row, 2, QTableWidgetItem(str(mov['quantidade'])))
            self.tabela.setItem(row, 3, QTableWidgetItem(str(saldo)))

    def registrar_movimento(self):
        """Registra novo movimento"""
        iid = self.combo_ing.currentData()
        qtd = self.spin_mov.value()
        tipo = "entrada" if self.combo_tipo.currentText() == "Entrada" else "saida"

        allow_negative = get_setting('allow_negative_stock', False)
        if tipo == "saida":
            saldo_atual = self.parent.estoque_dao.obter_saldo(iid)
            if not allow_negative and saldo_atual < qtd:
                QMessageBox.warning(self, "Erro", "Saldo insuficiente. Habilite 'Permitir estoque negativo' em Configurações para forçar.")
                return

            adj_qtd = -qtd
        else:
            adj_qtd = qtd

        self.parent.estoque_dao.registrar_movimentacao(iid, qtd, tipo)
        self.parent.estoque_dao.atualizar_saldo(iid, adj_qtd)

        QMessageBox.information(self, "Sucesso", "Movimento registrado!")
        self.carregar_movimentacoes()


class AbaClientes(QWidget):
    """Gerenciar clientes"""

    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        try:
            from database import ClienteDAO
            self.dao = ClienteDAO(self.parent.db)
        except Exception:
            self.dao = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10,10,10,10)

        self.tabela = QTableWidget()
        self.tabela.setColumnCount(6)
        self.tabela.setHorizontalHeaderLabels(["ID","Nome","Telefone","Endereço","Pedidos","Fidelidade"])
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SingleSelection)
        layout.addWidget(self.tabela)

        botoes = QHBoxLayout()
        btn_novo = QPushButton("➕ Novo Cliente")
        btn_editar = QPushButton("✏️ Editar")
        btn_deletar = QPushButton("🗑️ Deletar")
        btn_refresh = QPushButton("🔄 Recarregar")
        botoes.addWidget(btn_novo)
        botoes.addWidget(btn_editar)
        botoes.addWidget(btn_deletar)
        botoes.addWidget(btn_refresh)
        layout.addLayout(botoes)

        btn_novo.clicked.connect(self.novo_cliente)
        btn_editar.clicked.connect(self.editar_cliente)
        btn_deletar.clicked.connect(self.deletar_cliente)
        btn_refresh.clicked.connect(self.carregar)

        self.carregar()

    def carregar(self):
        self.tabela.setRowCount(0)
        if not self.dao:
            return
        rows = self.dao.obter_todos() or []
        self.tabela.setRowCount(len(rows))
        for r, c in enumerate(rows):
            self.tabela.setItem(r, 0, QTableWidgetItem(str(c.get('id'))))
            self.tabela.setItem(r, 1, QTableWidgetItem(c.get('nome') or ''))
            self.tabela.setItem(r, 2, QTableWidgetItem(c.get('telefone') or ''))
            self.tabela.setItem(r, 3, QTableWidgetItem(c.get('endereco') or ''))
            self.tabela.setItem(r, 4, QTableWidgetItem(str(c.get('order_count') or 0)))
            self.tabela.setItem(r, 5, QTableWidgetItem(str(c.get('fidelidade') or 0)))

    def novo_cliente(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Novo Cliente")
        form = QFormLayout(dlg)
        nome = QLineEdit()
        fone = QLineEdit()
        endereco = QLineEdit()
        form.addRow("Nome:", nome)
        form.addRow("Telefone:", fone)
        form.addRow("Endereço:", endereco)
        btns = QHBoxLayout()
        b_ok = QPushButton("Criar")
        b_cancel = QPushButton("Cancelar")
        btns.addWidget(b_ok)
        btns.addWidget(b_cancel)
        form.addRow(btns)
        b_ok.clicked.connect(dlg.accept)
        b_cancel.clicked.connect(dlg.reject)
        if dlg.exec_():
            if not nome.text().strip():
                QMessageBox.warning(self, "Aviso", "Nome obrigatório")
                return
            self.dao.criar(nome.text().strip(), fone.text().strip(), endereco.text().strip())
            QMessageBox.information(self, "Sucesso", "Cliente criado")
            self.carregar()

    def editar_cliente(self):
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um cliente")
            return
        cid = int(self.tabela.item(row,0).text())
        dados = self.dao.obter_por_id(cid)
        dados = dados[0] if dados else {}
        dlg = QDialog(self)
        dlg.setWindowTitle("Editar Cliente")
        form = QFormLayout(dlg)
        nome = QLineEdit(dados.get('nome') or '')
        fone = QLineEdit(dados.get('telefone') or '')
        endereco = QLineEdit(dados.get('endereco') or '')
        form.addRow("Nome:", nome)
        form.addRow("Telefone:", fone)
        form.addRow("Endereço:", endereco)
        btns = QHBoxLayout()
        b_ok = QPushButton("Salvar")
        b_cancel = QPushButton("Cancelar")
        btns.addWidget(b_ok)
        btns.addWidget(b_cancel)
        form.addRow(btns)
        b_ok.clicked.connect(dlg.accept)
        b_cancel.clicked.connect(dlg.reject)
        if dlg.exec_():
            if not nome.text().strip():
                QMessageBox.warning(self, "Aviso", "Nome obrigatório")
                return
            self.dao.atualizar(cid, nome.text().strip(), fone.text().strip(), endereco.text().strip())
            QMessageBox.information(self, "Sucesso", "Cliente atualizado")
            self.carregar()

    def deletar_cliente(self):
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um cliente")
            return
        cid = int(self.tabela.item(row,0).text())
        resp = QMessageBox.question(self, "Confirmar", "Deseja deletar o cliente selecionado?")
        if resp == QMessageBox.Yes:
            self.dao.deletar(cid)
            QMessageBox.information(self, "Sucesso", "Cliente deletado")
            self.carregar()
    
    def registrar_movimento(self):
        """Registra novo movimento"""
        iid = self.combo_ing.currentData()
        qtd = self.spin_mov.value()
        tipo = "entrada" if self.combo_tipo.currentText() == "Entrada" else "saida"
        allow_negative = get_setting('allow_negative_stock', False)
        if tipo == "saida":
            saldo_atual = self.parent.estoque_dao.obter_saldo(iid)
            if not allow_negative and saldo_atual < qtd:
                QMessageBox.warning(self, "Erro", "Saldo insuficiente. Habilite 'Permitir estoque negativo' em Configurações para forçar.")
                return

            adj_qtd = -qtd
        else:
            adj_qtd = qtd

        self.parent.estoque_dao.registrar_movimentacao(iid, qtd, tipo)
        self.parent.estoque_dao.atualizar_saldo(iid, adj_qtd)

        QMessageBox.information(self, "Sucesso", "Movimento registrado!")
        self.carregar_movimentacoes()
