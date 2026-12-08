# Resumo dos resultados - ring


## Cenario: `cold`

| TTL | Algoritmo | Mensagens (media) | Nos (media) | Sucesso |
|----:|-----------|------------------:|------------:|--------:|
| 1 | flooding | 2.52 | 2.86 | 60.0% |
| 1 | informed_flooding | 2.52 | 2.86 | 60.0% |
| 1 | informed_random_walk | 0.94 | 1.78 | 38.0% |
| 1 | random_walk | 0.90 | 1.78 | 34.0% |
| 2 | flooding | 7.52 | 4.54 | 66.0% |
| 2 | informed_flooding | 7.52 | 4.54 | 66.0% |
| 2 | informed_random_walk | 1.88 | 2.58 | 36.0% |
| 2 | random_walk | 2.00 | 2.66 | 34.0% |
| 3 | flooding | 8.42 | 4.14 | 94.0% |
| 3 | informed_flooding | 8.42 | 4.14 | 94.0% |
| 3 | informed_random_walk | 2.76 | 2.94 | 52.0% |
| 3 | random_walk | 2.70 | 3.00 | 42.0% |
| 4 | flooding | 9.82 | 4.64 | 96.0% |
| 4 | informed_flooding | 9.82 | 4.64 | 96.0% |
| 4 | informed_random_walk | 3.52 | 3.36 | 50.0% |
| 4 | random_walk | 3.20 | 3.30 | 46.0% |
| 5 | flooding | 10.84 | 4.84 | 100.0% |
| 5 | informed_flooding | 10.84 | 4.84 | 100.0% |
| 5 | informed_random_walk | 4.62 | 3.88 | 46.0% |
| 5 | random_walk | 5.12 | 4.06 | 56.0% |

## Cenario: `warm`

| TTL | Algoritmo | Mensagens (media) | Nos (media) | Sucesso |
|----:|-----------|------------------:|------------:|--------:|
| 1 | flooding | 2.68 | 3.22 | 46.0% |
| 1 | informed_flooding | 2.62 | 2.96 | 56.0% |
| 1 | informed_random_walk | 0.84 | 1.76 | 32.0% |
| 1 | random_walk | 0.82 | 1.78 | 26.0% |
| 2 | flooding | 6.86 | 4.08 | 62.0% |
| 2 | informed_flooding | 5.56 | 3.52 | 70.0% |
| 2 | informed_random_walk | 1.80 | 2.52 | 38.0% |
| 2 | random_walk | 2.00 | 2.62 | 38.0% |
| 3 | flooding | 9.68 | 4.64 | 90.0% |
| 3 | informed_flooding | 5.72 | 3.16 | 92.0% |
| 3 | informed_random_walk | 2.52 | 2.78 | 52.0% |
| 3 | random_walk | 2.82 | 3.10 | 42.0% |
| 4 | flooding | 11.40 | 5.14 | 94.0% |
| 4 | informed_flooding | 5.34 | 2.90 | 98.0% |
| 4 | informed_random_walk | 3.08 | 3.06 | 56.0% |
| 4 | random_walk | 3.88 | 3.48 | 48.0% |
| 5 | flooding | 10.76 | 4.76 | 100.0% |
| 5 | informed_flooding | 5.18 | 2.74 | 100.0% |
| 5 | informed_random_walk | 3.00 | 2.74 | 80.0% |
| 5 | random_walk | 4.52 | 3.70 | 60.0% |