import os
import random
import time
import matplotlib.pyplot as plt

# diagonal positiva: k = i - Si, intervalo (1 - n, n - 1)
# diagonal negativa: k = i + Si, intervalo (2, 2n)


# solucao inicial
def solucao_inicial(n):
    coluna = list(range(n))
    random.shuffle(coluna)
    return coluna


# conflitos
def calcular_conflito(solucao):
    n = len(solucao)

    # dicionario por causa dos indices negativos
    diagonal_positivo = {}
    diagonal_negativa = {}

    for i in range(n):
        k_positivo = i - solucao[i]
        k_negativa = i + solucao[i]
        diagonal_positivo[k_positivo] = diagonal_positivo.get(k_positivo, 0) + 1
        diagonal_negativa[k_negativa] = diagonal_negativa.get(k_negativa, 0) + 1

    conflitos = 0

    for contagem in diagonal_positivo.values():
        if contagem > 1:
            conflitos += contagem * (contagem - 1) // 2
    for contagem in diagonal_negativa.values():
        if contagem > 1:
            conflitos += contagem * (contagem - 1) // 2

    return conflitos


# avaliacao incremental (delta em O(1) por vizinho)
def inicializar_diagonais(solucao):
    diagonal_positivo = {}
    diagonal_negativa = {}
    for i, coluna in enumerate(solucao):
        k_positivo = i - coluna
        k_negativa = i + coluna
        diagonal_positivo[k_positivo] = diagonal_positivo.get(k_positivo, 0) + 1
        diagonal_negativa[k_negativa] = diagonal_negativa.get(k_negativa, 0) + 1
    return diagonal_positivo, diagonal_negativa


def _tirar_rainha(diagonal_positivo, diagonal_negativa, linha, coluna):
    k_positivo = linha - coluna
    k_negativa = linha + coluna
    pares_removidos = (diagonal_positivo[k_positivo] - 1) + (diagonal_negativa[k_negativa] - 1)
    diagonal_positivo[k_positivo] -= 1
    diagonal_negativa[k_negativa] -= 1
    return pares_removidos


def _colocar_rainha(diagonal_positivo, diagonal_negativa, linha, coluna):
    k_positivo = linha - coluna
    k_negativa = linha + coluna
    pares_criados = diagonal_positivo.get(k_positivo, 0) + diagonal_negativa.get(k_negativa, 0)
    diagonal_positivo[k_positivo] = diagonal_positivo.get(k_positivo, 0) + 1
    diagonal_negativa[k_negativa] = diagonal_negativa.get(k_negativa, 0) + 1
    return pares_criados


def delta_custo_troca(diagonal_positivo, diagonal_negativa, solucao, movimento):
    i, j = movimento
    coluna_i, coluna_j = solucao[i], solucao[j]

    removidos = _tirar_rainha(diagonal_positivo, diagonal_negativa, i, coluna_i)
    removidos += _tirar_rainha(diagonal_positivo, diagonal_negativa, j, coluna_j)
    criados = _colocar_rainha(diagonal_positivo, diagonal_negativa, i, coluna_j)
    criados += _colocar_rainha(diagonal_positivo, diagonal_negativa, j, coluna_i)

    # desfaz a troca temporaria
    _tirar_rainha(diagonal_positivo, diagonal_negativa, i, coluna_j)
    _tirar_rainha(diagonal_positivo, diagonal_negativa, j, coluna_i)
    _colocar_rainha(diagonal_positivo, diagonal_negativa, i, coluna_i)
    _colocar_rainha(diagonal_positivo, diagonal_negativa, j, coluna_j)

    return criados - removidos


def aplicar_troca_nas_diagonais(diagonal_positivo, diagonal_negativa, solucao, movimento):
    i, j = movimento
    coluna_i, coluna_j = solucao[i], solucao[j]
    _tirar_rainha(diagonal_positivo, diagonal_negativa, i, coluna_i)
    _tirar_rainha(diagonal_positivo, diagonal_negativa, j, coluna_j)
    _colocar_rainha(diagonal_positivo, diagonal_negativa, i, coluna_j)
    _colocar_rainha(diagonal_positivo, diagonal_negativa, j, coluna_i)


# vizinhanca (troca de colunas entre duas linhas)
def gerar_movimentos(n):
    movimentos = []
    for i in range(n):
        for j in range(i + 1, n):
            movimentos.append((i, j))
    return movimentos


# lista tabu
def eh_tabu(memoria_curta, movimento, iteracao_atual):
    prazo = memoria_curta.get(movimento, 0)
    return prazo > iteracao_atual


def pegar_frequencia(memoria_longa, movimento):
    return memoria_longa.get(movimento, 0)


def registrar_movimento(memoria_curta, memoria_longa, movimento, iteracao_atual, tenure):
    memoria_curta[movimento] = iteracao_atual + tenure
    memoria_longa[movimento] = memoria_longa.get(movimento, 0) + 1


# busca tabu
def busca_tabu(n, max_iteracoes, tenure, limite_estagnacao, verboso=True):
    inicio_cronometro = time.time()

    vetor_inicial = solucao_inicial(n)
    atual = vetor_inicial.copy()
    custo_atual = calcular_conflito(atual)
    diagonal_positivo, diagonal_negativa = inicializar_diagonais(atual)

    melhor = atual.copy()
    melhor_custo = custo_atual
    historico_custos = [melhor_custo]

    memoria_curta = {}   # prazo do tabu
    memoria_longa = {}   # frequencia dos movimentos

    movimentos = gerar_movimentos(n)

    sem_melhora = 0
    iteracao = 0
    motivo_parada = "bateu o numero maximo de iteracoes"

    while iteracao < max_iteracoes and melhor_custo > 0:
        iteracao += 1

        # estagnacao: forca o movimento menos usado
        if sem_melhora >= limite_estagnacao:
            movimento_escolhido = min(movimentos, key=lambda m: pegar_frequencia(memoria_longa, m))
            custo_escolhido = custo_atual + delta_custo_troca(diagonal_positivo, diagonal_negativa, atual, movimento_escolhido)
            if verboso:
                print(f"  [iter {iteracao}] estagnou, forcando movimento {movimento_escolhido}")
            sem_melhora = 0

        else:
            melhor_custo_vizinho = None
            movimento_escolhido = None

            for movimento in movimentos:
                delta = delta_custo_troca(diagonal_positivo, diagonal_negativa, atual, movimento)
                custo_candidato = custo_atual + delta

                tabu = eh_tabu(memoria_curta, movimento, iteracao)
                aspiracao = custo_candidato < melhor_custo

                if tabu and not aspiracao:
                    continue

                if melhor_custo_vizinho is None or custo_candidato < melhor_custo_vizinho:
                    melhor_custo_vizinho = custo_candidato
                    movimento_escolhido = movimento

            # todos tabu
            if movimento_escolhido is None:
                movimento_escolhido = min(movimentos, key=lambda m: pegar_frequencia(memoria_longa, m))
                melhor_custo_vizinho = custo_atual + delta_custo_troca(diagonal_positivo, diagonal_negativa, atual, movimento_escolhido)

            custo_escolhido = melhor_custo_vizinho

        # aplica o movimento
        i_escolhido, j_escolhido = movimento_escolhido
        aplicar_troca_nas_diagonais(diagonal_positivo, diagonal_negativa, atual, movimento_escolhido)
        atual[i_escolhido], atual[j_escolhido] = atual[j_escolhido], atual[i_escolhido]
        custo_atual = custo_escolhido

        registrar_movimento(memoria_curta, memoria_longa, movimento_escolhido, iteracao, tenure)

        if custo_atual < melhor_custo:
            melhor = atual.copy()
            melhor_custo = custo_atual
            sem_melhora = 0
            if verboso:
                print(f"  [iter {iteracao}] melhorou, conflitos = {melhor_custo}")
        else:
            sem_melhora += 1

        historico_custos.append(melhor_custo)

    if melhor_custo == 0:
        motivo_parada = "achou solucao com 0 conflitos"

    tempo_total = time.time() - inicio_cronometro

    return {
        "n": n,
        "vetor_inicial": vetor_inicial,
        "custo_inicial": calcular_conflito(vetor_inicial),
        "melhor_solucao": melhor,
        "melhor_custo": melhor_custo,
        "iteracoes": iteracao,
        "max_iteracoes": max_iteracoes,
        "tenure": tenure,
        "limite_estagnacao": limite_estagnacao,
        "motivo_parada": motivo_parada,
        "tempo_total": tempo_total,
        "historico_custos": historico_custos,
    }


# grafico de convergencia
def gerar_grafico_convergencia(resultado, caminho_arquivo="convergencia.png"):
    historico = resultado["historico_custos"]
    n = resultado["n"]

    plt.figure(figsize=(8, 5))
    plt.plot(range(len(historico)), historico, color="tab:blue", linewidth=1.5)
    plt.title(f"Convergencia da Busca Tabu (N = {n})")
    plt.xlabel("Iteracao")
    plt.ylabel("Numero de conflitos (melhor solucao)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(caminho_arquivo, dpi=150)
    plt.close()

    print(f"grafico de convergencia salvo em: {caminho_arquivo}")


# tabuleiro em texto
def desenhar_tabuleiro(solucao):
    n = len(solucao)
    linhas = []
    for i in range(n):
        linha = ["." for _ in range(n)]
        linha[solucao[i]] = "D"
        linhas.append(" ".join(linha))
    return "\n".join(linhas)


# relatorio
def formatar_relatorio(resultado):
    linhas = []
    linhas.append("=" * 60)
    linhas.append("RELATORIO - N-RAINHAS COM BUSCA TABU")
    linhas.append("=" * 60)

    linhas.append(f"\nN (numero de rainhas)....: {resultado['n']}")
    linhas.append(f"Max iteracoes............: {resultado['max_iteracoes']}")
    linhas.append(f"Tenure (lista tabu)......: {resultado['tenure']}")
    linhas.append(f"Limite de estagnacao.....: {resultado['limite_estagnacao']}")

    linhas.append("\n--- configuracao inicial (sorteada) ---")
    linhas.append(f"vetor: {resultado['vetor_inicial']}")
    linhas.append(f"conflitos: {resultado['custo_inicial']}")
    linhas.append(desenhar_tabuleiro(resultado['vetor_inicial']))

    linhas.append("\n--- melhor configuracao encontrada ---")
    linhas.append(f"vetor: {resultado['melhor_solucao']}")
    linhas.append(f"conflitos: {resultado['melhor_custo']}")
    linhas.append(desenhar_tabuleiro(resultado['melhor_solucao']))

    linhas.append("\n--- estatisticas ---")
    linhas.append(f"motivo da parada..: {resultado['motivo_parada']}")
    linhas.append(f"iteracoes usadas..: {resultado['iteracoes']} de {resultado['max_iteracoes']}")
    linhas.append(f"tempo gasto.......: {resultado['tempo_total']:.4f} segundos")

    if resultado['melhor_custo'] == 0:
        linhas.append("\n>> achou solucao sem nenhum conflito! <<")
    else:
        linhas.append("\n>> nao zerou os conflitos dentro do limite de iteracoes, "
                      "pode tentar aumentar max_iteracoes ou mudar os parametros da lista tabu <<")

    linhas.append("=" * 60)
    return "\n".join(linhas)


def imprimir_relatorio(resultado):
    print(formatar_relatorio(resultado))


# salvar execucao (uma pasta por execucao)
def salvar_execucao(resultado, pasta_raiz="execucoes"):
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    pasta = os.path.join(pasta_raiz, f"n{resultado['n']}_{timestamp}")
    os.makedirs(pasta, exist_ok=True)

    caminho_relatorio = os.path.join(pasta, "relatorio.txt")
    with open(caminho_relatorio, "w") as f:
        f.write(formatar_relatorio(resultado))

    caminho_grafico = os.path.join(pasta, "convergencia.png")
    gerar_grafico_convergencia(resultado, caminho_arquivo=caminho_grafico)

    print(f"execucao salva em: {pasta}")
    return pasta


# entrada
def ler_n():
    while True:
        entrada = input("Digite o numero de rainhas (N): ")
        try:
            n = int(entrada)
        except ValueError:
            print("isso nao é um numero inteiro, tenta de novo")
            continue
        if n < 1:
            print("N tem que ser >= 1")
            continue
        return n


# execucao
def main():
    print("N-Rainhas resolvido com Busca Tabu")

    n = ler_n()

    # parametros
    max_iteracoes = 1000
    tenure = max(n, 5)
    limite_estagnacao = 10 * n

    if n < 4:
        print("aviso: pra N < 4 nao existe solucao valida (exceto N = 1), "
              "vai rodar mesmo assim mas provavelmente nao zera os conflitos")

    print(f"\nrodando busca tabu pra n = {n} rainhas...\n")

    resultado = busca_tabu(n, max_iteracoes, tenure, limite_estagnacao, verboso=True)

    print()
    imprimir_relatorio(resultado)
    salvar_execucao(resultado)


if __name__ == "__main__":
    main()