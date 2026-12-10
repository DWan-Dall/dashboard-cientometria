# Estudo piloto com usuários — instrumento (SUS + perguntas do domínio)

Este é o único teste da avaliação que **não pode ser executado pelo código**: precisa de pessoas. Aqui estão o
protocolo sugerido, o questionário e o cálculo (`cientometria.avaliacao.sus_escore` e
`python scripts/avaliacao_experimental.py --sus respostas.csv`).

## Protocolo sugerido (piloto, 5 a 10 participantes)

1. Perfil: pós-graduandos ou pesquisadores sem contato prévio com a ferramenta. Registrar área, nível e
   experiência com revisão de literatura (sim/não) e com bibliometria (sim/não).
2. Tarefa (≈ 30 min), com um tema novo para o participante e exportações já baixadas de 2 bases:
   criar o projeto → importar → executar a triagem → identificar os 5 primeiros artigos do Núcleo A → abrir a
   galeria e responder, por escrito, "qual é o tema motor?" e "a produção está crescendo?" → exportar o ZIP.
3. Registrar: conclusão de cada passo (sim/não), tempo total, pedidos de ajuda.
4. Aplicar o questionário abaixo logo após a tarefa (sem o avaliador ao lado).
5. Ética: termo de consentimento; verificar com o CEP da instituição se a pesquisa precisa de parecer
   (avaliações de usabilidade com adultos, anônimas e sem risco costumam se enquadrar em dispensa, mas a decisão
   é do CEP).

## Questionário SUS (1 = discordo totalmente … 5 = concordo totalmente)

Recomenda-se usar uma tradução brasileira **validada** do SUS e citar a validação no artigo. A redação abaixo é
uma tradução livre, para referência.

1. Eu acho que gostaria de usar este sistema com frequência.
2. Eu achei o sistema desnecessariamente complexo.
3. Eu achei o sistema fácil de usar.
4. Eu acho que precisaria do apoio de um técnico para conseguir usar este sistema.
5. Eu achei que as várias funções do sistema estão bem integradas.
6. Eu achei que há muita inconsistência neste sistema.
7. Eu imagino que a maioria das pessoas aprenderia a usar este sistema rapidamente.
8. Eu achei o sistema muito complicado de usar.
9. Eu me senti muito confiante usando o sistema.
10. Eu precisei aprender muitas coisas antes de conseguir usar este sistema.

Cálculo (Brooke, 1996): itens ímpares valem (resposta − 1); pares, (5 − resposta); a soma × 2,5 dá 0–100.
Referência usual: 68 é a média de muitos estudos (Sauro & Lewis); com 5–10 participantes, relatar média,
desvio-padrão e intervalo de confiança e evitar conclusões fortes.

## Perguntas do domínio (mesma escala de 1 a 5)

11. Os estratos (Núcleo A/B, Periférico, Descarte) me ajudaram a decidir o que ler primeiro.
12. Eu confio na ordem de leitura sugerida pelo escore.
13. Eu entendi por que um artigo ficou em determinado estrato.
14. Os gráficos e o mapa temático estavam claros.
15. A leitura guiada ao lado dos gráficos me ajudou a interpretar os dados.
16. Eu conseguiria explicar a outra pessoa como o resultado foi obtido (rastreabilidade).

Abertas: o que mais ajudou? O que atrapalhou? O que faltou?

## Formato do arquivo de respostas

CSV com uma linha por participante e as colunas `q1` … `q10` (SUS) e, opcionalmente, `q11` … `q16`.
