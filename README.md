# Migo — Testes automatizados (QA) / Automated testing (QA)

Este repositorio contem apenas o automatizador de testes de qualidade (Playwright) usado no
desenvolvimento do Migo, um tutor educacional. Ele roda testes automaticos contra a versao ja
publicada do site e grava o resultado medido (falhas por tela, erros de JavaScript) em resultados/.

Nao ha aqui conteudo de aula, audio, imagem, dado de aluno ou qualquer material de negocio, so
codigo de automacao de teste. Esta em um repositorio separado, publico, para usar os minutos
gratuitos do GitHub Actions em repositorios publicos.

This repository holds only the automated quality-testing tool (Playwright) used while building
Migo, an educational tutor app. It runs automated checks against the already-published site and
logs the measured result (failures per screen size, JS errors) into resultados/.

No lesson content, audio, images, student data or business material lives here, test automation
code only. It is a separate, public repository, used to take advantage of GitHub Actions free
minutes on public repositories.

## Estrutura / Structure

testes/ : scripts de teste (Playwright) / test scripts (Playwright)

roda.py : orquestrador que testa os modulos um a um, com checkpoint / orchestrator that tests modules one by one, with checkpointing

resultados/ : progresso e resumo medidos, gerados automaticamente / measured progress and summary, auto-generated

.github/workflows/ : o workflow que roda tudo isso / the workflow that runs it all
