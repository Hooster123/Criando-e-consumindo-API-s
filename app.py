from flask import Flask
from flask import request
from flask import render_template

from datetime import date
import sqlite3
from sqlite3 import Error

#######################################################
# Instancia da Aplicacao Flask

app = Flask(__name__)

#######################################################
# 1. Cadastrar produtos
@app.route('/produtos/cadastrar', methods=['GET', 'POST'])
def cadastrar():

    if request.method == 'POST':
        descricao = request.form['descricao']
        precocompra = request.form['precocompra']
        precovenda = request.form['precovenda']
        datacriacao = date.today()

        mensagem = 'Erro - nao cadastrado'
        if descricao and precocompra and precovenda and datacriacao: 
            registro = (descricao, precocompra, precovenda, datacriacao)
            try:
                conn = sqlite3.connect('database/db-produtos.db')
                sql = '''INSERT INTO produtos(descricao, precocompra,precovenda, datacriacao)VALUES(?,?,?,?)'''
                cur = conn.cursor()

                cur.execute(sql, registro)

                conn.commit()

                mensagem = 'Sucesso - cadastrado'

            except Error as e:
                print(e)
            finally:
                conn.close()
    return render_template('cadastrar.html')

####################################################### 
# 2. Listar produtos

@app.route('/produtos/listar', methods=['GET'])
def listar():
    conn = None
    try:
        conn = sqlite3.connect('database/db-produtos.db')
        print("✅ Conexão com banco estabelecida!")  # ← ADICIONE ESTA LINHA
        sql = '''SELECT * FROM produtos'''
        cur = conn.cursor()
        cur.execute(sql)
        registros = cur.fetchall()
        print(f"✅ {len(registros)} produtos encontrados")  # ← E ESTA
        return render_template('listar.html', regs=registros)
    except Error as e:
        print(f"❌ Erro no banco: {e}")  # ← VAI MOSTRAR O ERRO REAL
        return "Erro ao carregar produtos"
    finally:
        if conn:
            conn.close()

#######################################################
# 3. Excluir produto (DELETE)
@app.route('/produtos/deletar/<int:idproduto>', methods=['DELETE'])
def deletar(idproduto):
    try:
        conn = sqlite3.connect('database/db-produtos.db')
        sql = 'DELETE FROM produtos WHERE idproduto = ?'
        cur = conn.cursor()
        cur.execute(sql, (idproduto,))
        conn.commit()
        return {'mensagem': 'Produto excluído com sucesso'}, 200
    except Error as e:
        print(e)
        return {'erro': 'Falha ao excluir produto'}, 500
    finally:
        conn.close()

#######################################################
# 4. Alterar produto (PUT)
@app.route('/produtos/alterar/<int:idproduto>', methods=['PUT'])
def alterar(idproduto):
    # Para PUT, usamos request.get_json() em vez de request.form
    dados = request.get_json()
    
    if not dados:
        return {'erro': 'Dados JSON necessários'}, 400
        
    descricao = dados.get('descricao')
    precocompra = dados.get('precocompra')
    precovenda = dados.get('precovenda')

    if not all([descricao, precocompra, precovenda]):
        return {'erro': 'Dados incompletos'}, 400

    try:
        conn = sqlite3.connect('database/db-produtos.db')
        sql = '''UPDATE produtos 
                 SET descricao = ?, precocompra = ?, precovenda = ? 
                 WHERE idproduto = ?'''
        cur = conn.cursor()
        cur.execute(sql, (descricao, precocompra, precovenda, idproduto))
        conn.commit()
        return {'mensagem': 'Produto atualizado com sucesso'}, 200
    except Error as e:
        print(e)
        return {'erro': 'Falha ao atualizar produto'}, 500
    finally:
        conn.close()

####################################################### 
# # Rota de Erro

@app.errorhandler(404)
def pagina_nao_encontrada(e):
      return render_template('404.html'), 404

#######################################################
# Execucao da Aplicacao

if __name__ == '__main__':
      app.run()