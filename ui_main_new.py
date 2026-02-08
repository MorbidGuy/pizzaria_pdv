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
                             QDoubleSpinBox, QFormLayout)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QIcon, QColor
from database import Database, ProdutoDAO, IngredienteDAO, EstoqueDAO, PedidoDAO

# ========== ESTILOS ==========
ESTILO_GLOBAL = """
    QMainWindow { background-color: #f8f9fa; }
    
    QTabWidget::pane { border: 1px solid #dee2e6; background-color: #ffffff; }
    
    QTabBar { background-color: #f8f9fa; }
    
    QTabBar::tab { 
        background-color: #e9ecef; color: #495057; padding: 12px 24px;
        margin-right: 2px; border: 1px solid #dee2e6; border-bottom: none; font-weight: bold;
    }
    
    QTabBar::tab:selected { background-color: #0d6efd; color: white; border: 1px solid #0d6efd; }
    
    QTabBar::tab:hover { background-color: #0d6efd; color: white; }
    
    QPushButton { 
        background-color: #0d6efd; color: white; border: none; 
        padding: 10px 16px; border-radius: 5px; font-weight: bold; font-size: 11px;
    }
    
    QPushButton:hover { background-color: #0b5ed7; }
    
    QPushButton:pressed { background-color: #0a58ca; }
    
    QLineEdit { padding: 8px; border: 1px solid #dee2e6; border-radius: 4px; background-color: #ffffff; }
    
    QLineEdit:focus { border: 2px solid #0d6efd; }
    
    QSpinBox, QDoubleSpinBox { padding: 8px; border: 1px solid #dee2e6; border-radius: 4px; }
    
    QSpinBox:focus, QDoubleSpinBox:focus { border: 2px solid #0d6efd; }
    
    QComboBox { padding: 8px; border: 1px solid #dee2e6; border-radius: 4px; background-color: #ffffff; }
    
    QComboBox:focus { border: 2px solid #0d6efd; }
    
    QTextEdit { border: 1px solid #dee2e6; border-radius: 4px; }
    
    QTextEdit:focus { border: 2px solid #0d6efd; }
    
    QLabel { color: #212529; font-size: 11px; }
    
    QGroupBox {
        color: #212529; border: 1px solid #dee2e6; border-radius: 4px;
        margin-top: 8px; padding-top: 8px;
    }
    
    QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; }
    
    QTableWidget { border: 1px solid #dee2e6; gridline-color: #dee2e6; background-color: #ffffff; }
    
    QHeaderView::section { 
        background-color: #e9ecef; color: #212529; padding: 5px;
        border: none; font-weight: bold;
    }
    
    QScrollBar { background-color: #f8f9fa; }
"""


class JanelaPrincipal(QMainWindow):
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
        
        self.setStyleSheet(ESTILO_GLOBAL)


class AbaPedidos(QWidget):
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
        self.fone_input.setPlaceholderText("(11) 99999-9999")
        self.fone_input.setMinimumHeight(35)
        form_cliente.addRow("Telefone:", self.fone_input)
        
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
        btn_confirmar.setStyleSheet("background-color: #28a745;")
        layout_botoes.addWidget(btn_confirmar)
        
        direita.addLayout(layout_botoes)
        
        layout.addLayout(esquerda, 1)
        layout.addLayout(direita, 1)
        
        self.carregar_pizzas()
    
    def carregar_pizzas(self):
        self.combo_pizzas.clear()
        pizzas = self.parent.produtos_dao.obter_todos()
        for pizza in pizzas:
            self.combo_pizzas.addItem(pizza['nome'], pizza)
        self.atualizar_preco_pizza()
    
    def atualizar_preco_pizza(self):
        idx = self.combo_pizzas.currentIndex()
        if idx >= 0:
            pizza = self.combo_pizzas.itemData(idx)
            if pizza:
                self.lbl_preco.setText(f"R$ {pizza['preco']:.2f}")
    
    def adicionar_item(self):
        if not self.nome_input.text().strip():
            QMessageBox.warning(self, "Aviso", "Digite o nome do cliente!")
            return
        
        if not self.pedido_atual:
            nome = self.nome_input.text().strip()
            fone = self.fone_input.text().strip()
            obs = self.obs_input.toPlainText().strip()
            self.pedido_atual = self.parent.pedidos_dao.criar(nome, fone, obs)
        
        idx = self.combo_pizzas.currentIndex()
        pizza = self.combo_pizzas.itemData(idx)
        produto_id = pizza['id']
        qtd = self.spin_qty.value()
        extras = self.extras_input.text().strip()
        
        self.parent.pedidos_dao.adicionar_item(self.pedido_atual, produto_id, qtd, extras)
        
        row = self.tabela_itens.rowCount()
        self.tabela_itens.insertRow(row)
        
        self.tabela_itens.setItem(row, 0, QTableWidgetItem(pizza['nome']))
        self.tabela_itens.setItem(row, 1, QTableWidgetItem(str(qtd)))
        self.tabela_itens.setItem(row, 2, QTableWidgetItem(f"R$ {pizza['preco']:.2f}"))
        self.tabela_itens.setItem(row, 3, QTableWidgetItem(extras if extras else "-"))
        subtotal = pizza['preco'] * qtd
        self.tabela_itens.setItem(row, 4, QTableWidgetItem(f"R$ {subtotal:.2f}"))
        
        self.itens_pedido.append({'pizza': pizza, 'qtd': qtd, 'extras': extras})
        
        self.extras_input.clear()
        self.spin_qty.setValue(1)
        self.atualizar_total()
    
    def remover_item(self):
        row = self.tabela_itens.currentRow()
        if row >= 0:
            self.tabela_itens.removeRow(row)
            if row < len(self.itens_pedido):
                self.itens_pedido.pop(row)
            self.atualizar_total()
        else:
            QMessageBox.warning(self, "Aviso", "Selecione um item para remover!")
    
    def limpar_carrinho(self):
        resp = QMessageBox.question(self, "Confirmar", "Deseja limpar o carrinho?")
        if resp == QMessageBox.Yes:
            self.tabela_itens.setRowCount(0)
            self.nome_input.clear()
            self.fone_input.clear()
            self.obs_input.clear()
            self.pedido_atual = None
            self.itens_pedido = []
            self.atualizar_total()
    
    def atualizar_total(self):
        total = 0
        for row in range(self.tabela_itens.rowCount()):
            item = self.tabela_itens.item(row, 4)
            valor = float(item.text().replace("R$ ", "").replace(",", "."))
            total += valor
        self.lbl_total.setText(f"R$ {total:.2f}".replace(".", ","))
    
    def confirmar_pedido(self):
        if self.tabela_itens.rowCount() == 0:
            QMessageBox.warning(self, "Aviso", "Adicione pizzas ao carrinho!")
            return
        
        total = self.parent.pedidos_dao.obter_total(self.pedido_atual)
        
        msg = f"""
PEDIDO CONFIRMADO! ✅

Cliente: {self.nome_input.text()}
Telefone: {self.fone_input.text() or 'Não informado'}
Total: R$ {total:.2f}
Itens: {self.tabela_itens.rowCount()}

O pedido foi salvo no banco de dados.
        """
        
        QMessageBox.information(self, "Sucesso", msg)
        self.limpar_carrinho()


class AbaPizzas(QWidget):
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
        
        btn_editar = QPushButton("✏️ EDITAR SELECIONADA")
        btn_editar.setMinimumHeight(40)
        btn_editar.clicked.connect(self.editar_pizza)
        layout_botoes.addWidget(btn_editar)
        
        btn_deletar = QPushButton("🗑️ DELETAR SELECIONADA")
        btn_deletar.setMinimumHeight(40)
        btn_deletar.setStyleSheet("background-color: #dc3545;")
        btn_deletar.clicked.connect(self.deletar_pizza)
        layout_botoes.addWidget(btn_deletar)
        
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
    
    def editar_pizza(self):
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
    
    def carregar(self):
        ings = self.parent.ingredientes_dao.obter_todos()
        self.tabela.setRowCount(len(ings))
        
        for row, ing in enumerate(ings):
            self.tabela.setItem(row, 0, QTableWidgetItem(str(ing['id'])))
            self.tabela.setItem(row, 1, QTableWidgetItem(ing['nome']))
            self.tabela.setItem(row, 2, QTableWidgetItem(f"R$ {ing['custo_unitario']:.2f}"))
    
    def adicionar(self):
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


class AbaEstoque(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        grupo_filtro = QGroupBox("🔍 Selecionar Ingrediente")
        layout_filtro = QFormLayout()
        
        self.combo_ing = QComboBox()
        self.combo_ing.setMinimumHeight(35)
        self.combo_ing.currentIndexChanged.connect(self.carregar_movimentacoes)
        layout_filtro.addRow("Ingrediente:", self.combo_ing)
        
        grupo_filtro.setLayout(layout_filtro)
        layout.addWidget(grupo_filtro)
        
        grupo_info = QGroupBox("📊 Informações")
        layout_info = QHBoxLayout()
        
        self.lbl_saldo = QLabel("Saldo: 0 un")
        self.lbl_saldo.setFont(QFont("Arial", 13, QFont.Bold))
        self.lbl_saldo.setStyleSheet("color: #0d6efd;")
        layout_info.addWidget(self.lbl_saldo)
        
        layout_info.addStretch()
        
        grupo_info.setLayout(layout_info)
        layout.addWidget(grupo_info)
        
        grupo_hist = QGroupBox("📈 Últimas Movimentações")
        layout_hist = QVBoxLayout()
        
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(4)
        self.tabela.setHorizontalHeaderLabels(["Data", "Tipo", "Quantidade", "Observação"])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.setColumnWidth(0, 150)
        self.tabela.setColumnWidth(1, 100)
        self.tabela.setColumnWidth(2, 100)
        self.tabela.setMinimumHeight(250)
        layout_hist.addWidget(self.tabela)
        
        grupo_hist.setLayout(layout_hist)
        layout.addWidget(grupo_hist)
        
        grupo_mov = QGroupBox("➕ Registrar Movimento")
        form_mov = QFormLayout()
        
        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems(["📥 Entrada de Estoque", "📤 Saída de Estoque"])
        self.combo_tipo.setMinimumHeight(35)
        form_mov.addRow("Tipo:", self.combo_tipo)
        
        self.spin_mov = QSpinBox()
        self.spin_mov.setMinimum(1)
        self.spin_mov.setMaximum(10000)
        self.spin_mov.setValue(10)
        self.spin_mov.setMinimumHeight(35)
        form_mov.addRow("Quantidade:", self.spin_mov)
        
        layout_botoes = QHBoxLayout()
        
        btn_registrar = QPushButton("✅ REGISTRAR MOVIMENTO")
        btn_registrar.setMinimumHeight(45)
        btn_registrar.setFont(QFont("Arial", 11, QFont.Bold))
        btn_registrar.clicked.connect(self.registrar_movimento)
        btn_registrar.setStyleSheet("background-color: #28a745;")
        layout_botoes.addWidget(btn_registrar)
        
        btn_recarregar = QPushButton("🔄 RECARREGAR")
        btn_recarregar.setMinimumHeight(45)
        btn_recarregar.setStyleSheet("background-color: #6c757d;")
        btn_recarregar.clicked.connect(self.carregar_ingredientes)
        layout_botoes.addWidget(btn_recarregar)
        
        form_mov.addRow(layout_botoes)
        
        grupo_mov.setLayout(form_mov)
        layout.addWidget(grupo_mov)
        
        self.carregar_ingredientes()
    
    def carregar_ingredientes(self):
        self.combo_ing.clear()
        ings = self.parent.ingredientes_dao.obter_todos()
        for ing in ings:
            self.combo_ing.addItem(ing['nome'], ing['id'])
        self.carregar_movimentacoes()
    
    def carregar_movimentacoes(self):
        iid = self.combo_ing.currentData()
        if not iid:
            return
        
        saldo = self.parent.estoque_dao.obter_saldo(iid)
        self.lbl_saldo.setText(f"Saldo Atual: {saldo:.2f} unidades")
        
        movs = self.parent.estoque_dao.obter_movimentacoes(iid)
        self.tabela.setRowCount(len(movs))
        
        for row, mov in enumerate(movs):
            data_str = str(mov['data'])[:10]
            self.tabela.setItem(row, 0, QTableWidgetItem(data_str))
            
            tipo_emoji = "📥 Entrada" if mov['tipo'] == 'entrada' else "📤 Saída"
            self.tabela.setItem(row, 1, QTableWidgetItem(tipo_emoji))
            
            self.tabela.setItem(row, 2, QTableWidgetItem(str(mov['quantidade'])))
            self.tabela.setItem(row, 3, QTableWidgetItem("-"))
    
    def registrar_movimento(self):
        iid = self.combo_ing.currentData()
        if not iid:
            QMessageBox.warning(self, "Aviso", "Selecione um ingrediente!")
            return
        
        qtd = self.spin_mov.value()
        tipo = "entrada" if "Entrada" in self.combo_tipo.currentText() else "saida"
        
        try:
            self.parent.estoque_dao.registrar_movimentacao(iid, qtd, tipo)
            
            if tipo == "saida":
                qtd = -qtd
            
            self.parent.estoque_dao.atualizar_saldo(iid, qtd)
            
            tipo_nome = "Entrada" if tipo == "entrada" else "Saída"
            QMessageBox.information(self, "Sucesso", 
                f"{tipo_nome} de {self.spin_mov.value()} unidades registrada!")
            
            self.carregar_movimentacoes()
        except Exception as e:
            QMessageBox.error(self, "Erro", f"Falha ao registrar: {str(e)}")


class AbaHistorico(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        grupo_filtros = QGroupBox("🔍 Filtros")
        layout_filtros = QHBoxLayout()
        
        layout_filtros.addWidget(QLabel("Status:"))
        self.combo_status = QComboBox()
        self.combo_status.addItems(["Todos", "Pendente", "Preparando", "Pronto", "Entregue"])
        self.combo_status.currentIndexChanged.connect(self.carregar_pedidos)
        layout_filtros.addWidget(self.combo_status)
        
        layout_filtros.addStretch()
        
        btn_atualizar = QPushButton("🔄 ATUALIZAR")
        btn_atualizar.setMinimumHeight(35)
        btn_atualizar.clicked.connect(self.carregar_pedidos)
        layout_filtros.addWidget(btn_atualizar)
        
        grupo_filtros.setLayout(layout_filtros)
        layout.addWidget(grupo_filtros)
        
        grupo_lista = QGroupBox("📝 Pedidos")
        layout_lista = QVBoxLayout()
        
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(6)
        self.tabela.setHorizontalHeaderLabels(["ID", "Cliente", "Telefone", "Total", "Status", "Data"])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.setColumnWidth(0, 50)
        self.tabela.setColumnWidth(1, 150)
        self.tabela.setColumnWidth(2, 120)
        self.tabela.setColumnWidth(3, 100)
        self.tabela.setColumnWidth(4, 100)
        self.tabela.setColumnWidth(5, 150)
        self.tabela.setMinimumHeight(400)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SingleSelection)
        layout_lista.addWidget(self.tabela)
        
        layout_botoes = QHBoxLayout()
        
        btn_detalhes = QPushButton("📋 VER DETALHES")
        btn_detalhes.setMinimumHeight(40)
        btn_detalhes.clicked.connect(self.ver_detalhes)
        layout_botoes.addWidget(btn_detalhes)
        
        btn_mudar_status = QPushButton("✏️ MUDAR STATUS")
        btn_mudar_status.setMinimumHeight(40)
        btn_mudar_status.clicked.connect(self.mudar_status)
        layout_botoes.addWidget(btn_mudar_status)
        
        layout_lista.addLayout(layout_botoes)
        
        grupo_lista.setLayout(layout_lista)
        layout.addWidget(grupo_lista)
        
        self.carregar_pedidos()
    
    def carregar_pedidos(self):
        todos_pedidos = self.parent.pedidos_dao.obter_todos()
        
        status_selecionado = self.combo_status.currentText()
        if status_selecionado != "Todos":
            status_mapa = {
                "Pendente": "pendente",
                "Preparando": "preparando",
                "Pronto": "pronto",
                "Entregue": "entregue"
            }
            pedidos = [p for p in todos_pedidos if p['status'] == status_mapa.get(status_selecionado)]
        else:
            pedidos = todos_pedidos
        
        self.tabela.setRowCount(len(pedidos))
        
        for row, pedido in enumerate(pedidos):
            self.tabela.setItem(row, 0, QTableWidgetItem(str(pedido['id'])))
            self.tabela.setItem(row, 1, QTableWidgetItem(pedido['cliente_nome']))
            self.tabela.setItem(row, 2, QTableWidgetItem(pedido['cliente_fone'] or "-"))
            
            total = self.parent.pedidos_dao.obter_total(pedido['id'])
            self.tabela.setItem(row, 3, QTableWidgetItem(f"R$ {total:.2f}"))
            
            status_emoji = {
                "pendente": "⏳ Pendente",
                "preparando": "👨‍🍳 Preparando",
                "pronto": "✅ Pronto",
                "entregue": "🚚 Entregue"
            }
            self.tabela.setItem(row, 4, QTableWidgetItem(status_emoji.get(pedido['status'], pedido['status'])))
            
            data = str(pedido['data_criacao'])[:10]
            self.tabela.setItem(row, 5, QTableWidgetItem(data))
    
    def ver_detalhes(self):
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um pedido!")
            return
        
        pedido_id = int(self.tabela.item(row, 0).text())
        pedido = self.parent.pedidos_dao.obter_por_id(pedido_id)
        itens = self.parent.pedidos_dao.obter_itens(pedido_id)
        total = self.parent.pedidos_dao.obter_total(pedido_id)
        
        msg = f"""
DETALHES DO PEDIDO #{pedido_id}

Cliente: {pedido['cliente_nome']}
Telefone: {pedido['cliente_fone'] or 'Não informado'}
Status: {pedido['status'].upper()}
Data: {pedido['data_criacao']}

ITENS:
"""
        for item in itens:
            msg += f"\n• {item['nome']} x{item['quantidade']} - R$ {item['subtotal']:.2f}"
        
        msg += f"\n\nTOTAL: R$ {total:.2f}"
        
        if pedido['observacoes']:
            msg += f"\n\nObservações: {pedido['observacoes']}"
        
        QMessageBox.information(self, "Detalhes do Pedido", msg)
    
    def mudar_status(self):
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um pedido!")
            return
        
        pedido_id = int(self.tabela.item(row, 0).text())
        
        dlg = QDialog(self)
        dlg.setWindowTitle("Alterar Status do Pedido")
        dlg.setGeometry(100, 100, 400, 200)
        layout = QVBoxLayout(dlg)
        
        layout.addWidget(QLabel("Novo Status:"))
        
        combo_novo = QComboBox()
        combo_novo.addItems(["Pendente", "Preparando", "Pronto", "Entregue"])
        combo_novo.setMinimumHeight(35)
        layout.addWidget(combo_novo)
        
        layout.addStretch()
        
        layout_botoes = QHBoxLayout()
        btn_ok = QPushButton("✅ CONFIRMAR")
        btn_ok.setMinimumHeight(40)
        btn_cancelar = QPushButton("❌ CANCELAR")
        btn_cancelar.setMinimumHeight(40)
        btn_cancelar.setStyleSheet("background-color: #6c757d;")
        
        layout_botoes.addWidget(btn_ok)
        layout_botoes.addWidget(btn_cancelar)
        layout.addLayout(layout_botoes)
        
        btn_ok.clicked.connect(dlg.accept)
        btn_cancelar.clicked.connect(dlg.reject)
        
        if dlg.exec_():
            status_map = {
                "Pendente": "pendente",
                "Preparando": "preparando",
                "Pronto": "pronto",
                "Entregue": "entregue"
            }
            novo_status = status_map[combo_novo.currentText()]
            self.parent.pedidos_dao.atualizar_status(pedido_id, novo_status)
            QMessageBox.information(self, "Sucesso", "Status atualizado!")
            self.carregar_pedidos()
