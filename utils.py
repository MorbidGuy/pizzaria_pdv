"""
Utilitários - Formatação e Validação
"""

def limpar_telefone(telefone: str) -> str:
    """
    Remove formatação do telefone, deixando apenas números
    Ex: "(11) 99999-9999" -> "11999999999"
    """
    if not telefone:
        return ""
    limpo = ''.join(filter(str.isdigit, telefone))
    return limpo


def validar_observacoes(pizza_nome: str, ingredientes_lista: list, observacoes: str) -> dict:
    """
    Valida se os ingredientes mencionados nas observações existem na pizza
    
    Args:
        pizza_nome: Nome da pizza
        ingredientes_lista: Lista de dicts com ingredientes disponíveis
        observacoes: Texto com observações (ex: "sem cebola, sem alho")
    
    Returns:
        {
            'valido': bool,
            'avisos': [str],  # Ingredientes não encontrados
            'remocoes': [str],  # Ingredientes a remover
            'adicoes': [str]    # Ingredientes a adicionar
        }
    """
    
    resultado = {
        'valido': True,
        'avisos': [],
        'remocoes': [],
        'adicoes': []
    }
    
    if not observacoes or not observacoes.strip():
        return resultado
    
    obs_lower = observacoes.lower().strip()
    
    palavras = [p.strip() for p in obs_lower.split(',')]
    
    ingredientes_lower = {ing['nome'].lower(): ing['nome'] for ing in ingredientes_lista}
    
    for palavra in palavras:
        palavra = palavra.strip()
        if not palavra:
            continue
        
        if palavra.startswith('sem '):
            ing_name = palavra.replace('sem ', '').strip()
            if ing_name in ingredientes_lower:
                resultado['remocoes'].append(ingredientes_lower[ing_name])
            else:
                resultado['avisos'].append(f"⚠️ '{ing_name}' não encontrado na pizza")
                resultado['valido'] = False
        
        elif palavra.startswith('+') or palavra.startswith('com '):
            ing_name = palavra.replace('+', '').replace('com ', '').strip()
            if ing_name in ingredientes_lower:
                resultado['adicoes'].append(ingredientes_lower[ing_name])
            else:
                resultado['avisos'].append(f"⚠️ '{ing_name}' não encontrado disponível")
                resultado['valido'] = False
        
        else:
            if palavra in ingredientes_lower:
                resultado['remocoes'].append(ingredientes_lower[palavra])
            else:
                resultado['avisos'].append(f"⚠️ '{palavra}' - ingrediente não identificado")
    
    return resultado


def formatar_endereco(rua: str, numero: str, complemento: str = "") -> str:
    """
    Formata endereço em uma string legível
    Ex: "travessa casa nobre", "20", "apto 2" -> "travessa casa nobre, 20 - apto 2"
    """
    partes = [rua]
    if numero:
        partes.append(numero)
    
    endereco = ', '.join(partes)
    
    if complemento and complemento.strip():
        endereco += f" - {complemento.strip()}"
    
    return endereco


def extrair_complemento_endereco(texto: str) -> dict:
    """
    Tenta extrair rua, número e complemento de um texto livre
    Retorna dict com as chaves preenchidas
    """
    resultado = {
        'rua': '',
        'numero': '',
        'complemento': ''
    }
    
    if not texto:
        return resultado
    
    import re
    
    numeros = [(m.start(), m.group()) for m in re.finditer(r'\b\d+\b', texto)]
    
    if numeros:
        ultimo_numero_pos, numero = numeros[-1]
        rua_parte = texto[:ultimo_numero_pos].strip().rstrip(',').strip()
        complemento_parte = texto[ultimo_numero_pos + len(numero):].strip().lstrip('-').strip()
        
        resultado['rua'] = rua_parte
        resultado['numero'] = numero
        resultado['complemento'] = complemento_parte
    else:
        resultado['rua'] = texto.strip()
    
    return resultado
