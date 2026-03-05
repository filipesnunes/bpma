# Templates BPMA (Derivado das Fontes)

## 1) Recebimento / Rastreabilidade (ANEXO 1)
- Frequência: por recebimento
- Campos principais:
  - `data`
  - `produto`
  - `fornecedor`
  - `nota_fiscal`
  - `lote_ou_data_fabricacao`
  - `data_validade`
  - `sif`
  - `temperatura_c`
  - `transporte_entregador_status` (`C`/`NC`)
  - `aspecto_sensorial_status` (`C`/`NC`)
  - `embalagem_status` (`C`/`NC`)
  - `acao_corretiva`
  - `responsavel_recebimento`
- Regras:
  - Se qualquer status for `NC`, exigir `acao_corretiva`
  - Temperatura de referência por categoria:
    - congelados: `-12°C`
    - pescados: `3°C`
    - carnes: `7°C`
    - alimentos prontos com carnes/pescados crus: `5°C`
    - demais produtos: `10°C` ou conforme fabricante
    - panificação/confeitaria com recheio refrigerado: `5°C`

## 2) Temperatura de Equipamentos (ANEXO 2)
- Frequência: diária por turno (`manhã` e `tarde`)
- Campos principais:
  - `data`
  - `equipamento`
  - `categoria_equipamento` (`refrigerated`, `freezer`, `hot`)
  - `turno`
  - `temperatura_c`
  - `acao_corretiva`
  - `responsavel`
- Regras:
  - Refrigerados ideal: até `4°C`
  - Variação aceitável refrigerados: `5°C` a `8°C`
  - Fora da faixa crítica refrigerados: abrir NC
  - Freezer ideal: até `-18°C`
  - Variação aceitável freezer: `-17°C` a `-14°C`
  - Limite crítico freezer: `TODO` (fonte extraída ambígua entre “acima/abaixo de -13°C”)
  - Equipamentos quentes ideal: acima de `80°C`
  - Abaixo de `80°C`: ação corretiva obrigatória e alerta

## 3) Higienização de Hortifruti (ANEXO 3)
- Frequência: por operação/lote
- Campos principais:
  - `data`
  - `hortifruti`
  - `produto_utilizado`
  - `inicio_processo`
  - `termino_processo`
  - `responsavel`
- Regras:
  - Campos obrigatórios de rastreabilidade (produto, horário início/fim, responsável)

## 4) Limpeza Diária - Almox (ANEXO 3.1)
- Frequência: diária por turno (`manhã`, `tarde`)
- Itens de referência:
  - prateleiras, paredes, piso, lixeiras, pallets, porta, rodapés
- Campos principais:
  - `data`
  - `turno`
  - `itens` (checklist C/NC)
  - `responsavel`
  - `supervisao`
  - `plano_acao_nc`

## 5) Limpeza Diária - Área de Louças / Cozinha Fria (ANEXO 3.1)
- Frequência: diária por turno (`manhã`, `tarde`, `madrugada`)
- Itens de referência:
  - bancadas, prateleiras, pias, equipamentos de preparo, geladeira, utensílios, lixeiras, pisos/ralos
- Campos principais:
  - `data`
  - `turno`
  - `itens` (checklist C/NC)
  - `responsavel`
  - `supervisao`
  - `plano_acao_nc`

## 6) Limpeza Semanal - Almox (ANEXO 3.2)
- Frequência: semanal
- Itens de referência:
  - caixas plásticas, prateleiras, lixeiras, piso/paredes/teto, estrados
- Produto de limpeza registrado na fonte:
  - `Oasis Pro Peroxide + Álcool A&B`
- Campos principais:
  - `semana_referencia`
  - `data`
  - `item`
  - `produto`
  - `quando`
  - `quem`
  - `responsavel`
  - `visto_supervisor`
  - `plano_acao_nc`

## 7) Limpeza Semanal - Bar/Restaurante (ANEXO 3.2)
- Frequência: semanal
- Itens de referência:
  - geladeiras, armários, caixas, pias, prateleiras/bancadas, lixeiras, microondas, máquina de café, placa indução, pista fria
- Produto de limpeza registrado na fonte:
  - `Oasis Pro Peroxide + Álcool A&B`
- Campos principais:
  - `semana_referencia`
  - `data`
  - `item`
  - `produto`
  - `quando`
  - `quem`
  - `responsavel`
  - `visto_supervisor`
  - `plano_acao_nc`

## 8) Qualidade do Óleo (ANEXO 4)
- Frequência:
  - `temperatura`: diária (quando fritadeira utilizada)
  - `fita`: a cada `3 dias`
- Campos principais:
  - `data`
  - `%_fita_oleo`
  - `temperatura_c`
  - `responsavel`
  - `observacao`
- Regras:
  - Temperatura do óleo não deve ultrapassar `180°C`
  - Registro de fita deve ocorrer de `3 em 3 dias`
  - Se > `180°C`, abrir NC automática
  - Se fita atrasada (>3 dias), gerar alerta no dashboard

## 9) Buffet Café da Manhã (ANEXO 7)
- Frequência: diária por item de buffet
- Campos principais:
  - `data`
  - `produto`
  - `tipo_produto` (`hot`, `cold`, `raw_meat_or_fish`)
  - `temperatura_produto_c`
  - `equipamento`
  - `temperatura_equipamento_c`
  - `temperatura_referencia_c` (`TODO`: coluna repetida “T°C” na fonte)
  - `horas_exposicao` (`TODO`: campo operacional para aplicar regras de tempo)
  - `acao_corretiva_codigo` (`1`, `2`, `3`)
  - `responsavel_verificacao`
- Legenda ação corretiva:
  - `1`: alimentos expostos por menos de 1 hora
  - `2`: alimentos expostos por menos de 2 horas
  - `3`: alimento descartado
- Regras:
  - Quentes: acima de `60°C` por até `6h`
  - Quentes abaixo de `60°C`: no máximo `1h` (depois ação)
  - Frios: até `10°C` por até `4h`
  - Frios entre `10°C` e `21°C`: até `2h`
  - Preparações com carnes/pescados crus: `5°C` por até `2h`

## Regras Transversais
- Se item crítico estiver `NC`, exigir `acao_corretiva`
- Temperatura fora de faixa crítica: abrir NC automática
- Toda NC deve ter: descrição, responsável, prazo, status e evidência opcional
