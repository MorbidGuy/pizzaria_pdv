"""
Entrada do Sistema - Execute isto para iniciar
"""

import sys
from PyQt5.QtWidgets import QApplication
from ui_main import JanelaPrincipal

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    janela = JanelaPrincipal()
    janela.show()
    
    sys.exit(app.exec_())
