# N-Rainhas com Busca Tabu (Tabu Search) - Inteligência Artificial

> 🇺🇸 **English summary**
>
> **N-Queens with Tabu Search** solves the N-Queens problem with the Tabu Search metaheuristic, built for the Artificial Intelligence course. It uses a permutation representation, a tabu list with an aspiration criterion, long-term memory to escape local minima and O(1) incremental evaluation, which cuts each iteration from O(n³) to O(n²). It has a terminal version with a report and convergence plot, and a pygame board with custom sprites.
>
> **Tech:** Python · Matplotlib · Pygame

## Descrição do Projeto
Este documento apresenta o trabalho desenvolvido na disciplina de **Inteligência Artificial**, feito por Miguel Fellipe de Souza Teixeira, como parte do curso de Engenharia de Computação do Instituto Federal de Minas Gerais - Campus Bambuí (IFMG-Bambuí).

O projeto consiste na implementação da meta-heurística **Busca Tabu (Tabu Search)** para resolver o **problema das N-Rainhas**, que consiste em posicionar N rainhas em um tabuleiro N x N sem que nenhuma rainha ataque outra (mesma linha, coluna ou diagonal). O projeto inclui uma versão em terminal, com relatório e gráfico de convergência, e uma visualização gráfica do tabuleiro em pygame.

## Demonstração
<div align="center">
  <img src="N-Queens-Tabu-Search/resultado.png" width="45%" alt="Solução encontrada para N = 4">
  <p><i>Solução sem conflitos encontrada para N = 4</i></p>
</div>

## Funcionalidades Principais
O sistema inclui as seguintes implementações e recursos:

* Busca Tabu: a cada iteração avalia todas as trocas de coluna entre duas linhas e escolhe o melhor movimento que não está proibido, mesmo que ele piore a solução atual
* Representação por Permutação: a solução é um vetor em que o índice é a linha e o valor é a coluna da rainha (ex.: `[2, 0, 3, 1]` para a imagem acima), o que elimina conflitos de linha e coluna e deixa só os de diagonal
* Lista Tabu e Critério de Aspiração: um movimento usado fica proibido por `tenure` iterações, mas é liberado se gerar uma solução melhor que a melhor já encontrada
* Memória de Longo Prazo: conta quantas vezes cada movimento foi usado e, quando a busca estagna, força o movimento menos usado para sair do mínimo local
* Avaliação Incremental: o custo de cada vizinho é calculado só pela diferença causada pelas duas rainhas trocadas, em O(1), o que reduz cada iteração de O(n³) para O(n²)
* Relatório e Gráfico de Convergência: cada execução gera uma pasta própria em `execucoes/` com o `relatorio.txt` e o `convergencia.png`
* Visualização: tabuleiro gráfico em pygame com a melhor solução encontrada, usando sprites próprios

## Arquitetura do Projeto
O código e os recursos visuais estão organizados da seguinte forma:

### Componentes Principais
* **NRainhas.py:** Implementa a Busca Tabu, o cálculo de conflitos, a avaliação incremental, a lista tabu, o relatório e o gráfico de convergência
* **NRainhasPygame.py:** Executa a busca e exibe a melhor solução em um tabuleiro gráfico
* **rainha.png, tabuleiro2.png e tabuleiro3.png:** Sprites da rainha e das casas claras e escuras do tabuleiro
* **resultado.png:** Exemplo de tabuleiro resolvido usado neste README

### Parâmetros da Busca
* Máximo de iterações: `1000`
* Tenure (tempo tabu): `max(n, 5)`
* Limite de estagnação: `10 * n`

## Tecnologias Utilizadas
* Linguagem de Programação: Python 3.x
* Bibliotecas: `matplotlib` (gráfico de convergência) e `pygame` (visualização)
* Recursos Visuais: Sprites em PNG

## Execução
Para reproduzir ou testar o projeto localmente:

1. **Instalar as dependências:**

```bash
pip install matplotlib pygame
```

2. **Entrar na pasta do projeto:**

```bash
cd NQueens-TabuSearch
```

3. **Executar a versão em terminal** (relatório, tabuleiro em texto e gráfico de convergência):

```bash
python NRainhas.py
```

4. **Executar a versão gráfica:**

```bash
python NRainhasPygame.py
```

Nas duas versões, o programa pede o número de rainhas (N) antes de iniciar a busca. Para N = 2 e N = 3 não existe solução, então a busca termina sem zerar os conflitos.

## Autor

- Miguel Fellipe de Souza Teixeira

---
*Trabalho desenvolvido para a disciplina de Inteligência Artificial - IFMG Campus Bambuí, 2026.*
