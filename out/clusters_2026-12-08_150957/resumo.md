# Resumo dos resultados - clusters


## Cenario: `cold`

| TTL | Algoritmo | Mensagens (media) | Nos (media) | Sucesso |
|----:|-----------|------------------:|------------:|--------:|
| 1 | flooding | 2.20 | 2.32 | 80.0% |
| 1 | informed_flooding | 2.20 | 2.32 | 80.0% |
| 1 | informed_random_walk | 1.02 | 1.74 | 54.0% |
| 1 | random_walk | 1.02 | 1.74 | 54.0% |
| 2 | flooding | 3.72 | 3.28 | 86.0% |
| 2 | informed_flooding | 3.72 | 3.28 | 86.0% |
| 2 | informed_random_walk | 1.80 | 2.24 | 66.0% |
| 2 | random_walk | 1.88 | 2.30 | 64.0% |
| 3 | flooding | 3.66 | 2.96 | 88.0% |
| 3 | informed_flooding | 3.66 | 2.96 | 88.0% |
| 3 | informed_random_walk | 2.16 | 2.38 | 80.0% |
| 3 | random_walk | 2.26 | 2.46 | 78.0% |
| 4 | flooding | 4.64 | 3.34 | 98.0% |
| 4 | informed_flooding | 4.64 | 3.34 | 98.0% |
| 4 | informed_random_walk | 2.80 | 2.72 | 84.0% |
| 4 | random_walk | 2.88 | 2.68 | 88.0% |
| 5 | flooding | 4.78 | 3.36 | 100.0% |
| 5 | informed_flooding | 4.78 | 3.36 | 100.0% |
| 5 | informed_random_walk | 2.66 | 2.52 | 90.0% |
| 5 | random_walk | 2.96 | 2.72 | 88.0% |

## Cenario: `warm`

| TTL | Algoritmo | Mensagens (media) | Nos (media) | Sucesso |
|----:|-----------|------------------:|------------:|--------:|
| 1 | flooding | 2.16 | 2.42 | 70.0% |
| 1 | informed_flooding | 1.40 | 1.82 | 86.0% |
| 1 | informed_random_walk | 0.84 | 1.62 | 60.0% |
| 1 | random_walk | 1.06 | 1.80 | 46.0% |
| 2 | flooding | 3.66 | 3.12 | 84.0% |
| 2 | informed_flooding | 2.04 | 2.24 | 86.0% |
| 2 | informed_random_walk | 1.20 | 1.84 | 76.0% |
| 2 | random_walk | 2.16 | 2.36 | 72.0% |
| 3 | flooding | 3.56 | 2.82 | 88.0% |
| 3 | informed_flooding | 1.76 | 1.80 | 98.0% |
| 3 | informed_random_walk | 1.32 | 1.96 | 80.0% |
| 3 | random_walk | 2.30 | 2.54 | 74.0% |
| 4 | flooding | 4.00 | 3.12 | 92.0% |
| 4 | informed_flooding | 1.60 | 1.78 | 98.0% |
| 4 | informed_random_walk | 1.20 | 1.76 | 92.0% |
| 4 | random_walk | 2.56 | 2.48 | 90.0% |
| 5 | flooding | 2.98 | 2.34 | 100.0% |
| 5 | informed_flooding | 1.22 | 1.52 | 100.0% |
| 5 | informed_random_walk | 0.86 | 1.48 | 98.0% |
| 5 | random_walk | 2.60 | 2.50 | 92.0% |