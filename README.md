# Migo — Testes automatizados (QA) / Automated testing (QA)

Este repositório contém apenas o automatizador de testes de qualidade (Playwright) usado no
desenvolvimento do Migo, um tutor educacional. Ele roda testes automáticos contra a versão já
publicada do site e grava o resultado medido (falhas por tela, erros de JavaScript) em resultados/.

Não há aqui conteúdo de aula, áudio, imagem, dado de aluno ou qualquer material de negócio — só
código de automação de teste. Está em um repositório separado, público, para usar os minutos
gratuitos do GitHub Actions em repositórios públicos.

---

This repository holds only the automated quality-testing tool (Playwright) used while building
Migo, an educational tutor app. It runs automated checks against the already-published site and
logs the measured result (failures per screen size, JS errors) into resultados/.

No lesson content, audio, images, student data or business material lives here — test automation
code only. It is a separate, public repository, used to take advantage of GitHub Actions' free
minutes on public repositories.

## Estrutura / Structure
- testes/ : scripts de teste (Playwright) / test scripts (Playwright)
- - roda.py : orquestrador que testa os modulos um a um, com checkpoint / orchestrator that tests modules one by one, with checkpointing
  - - resultados/ : progresso e resumo medidos, gerados automaticamente / measured progress and summary, auto-generated
    - - .github/workflows/ : o workflow que roda tudo isso / the workflow that runs it all
      - 
