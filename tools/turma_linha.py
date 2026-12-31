#!/usr/bin/env python3
"""Só o que mudou em servidor/turma.sql, em uma linha e sem comentários, para colar no editor do Supabase pelo celular.
O editor de lá acrescenta ")" quando uma linha colada termina em "(", e com uma linha só isso não acontece.
Escreve também a conferência: uma consulta que só lê e responde TUDO CERTO ou o que falta.
Uso: python3 tools/turma_linha.py REF_DO_GIT_JA_NO_SERVIDOR PASTA_DE_SAIDA   (ex.: v1.0.0-beta.89 /tmp/servidor)"""
import hashlib, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def comandos(sql):
    """Separa os comandos, tira os comentários e junta os espaços, sem tocar no que está entre aspas."""
    fora, atual, corpo = [], '', False
    for p in re.findall(r"--[^\n]*|'(?:[^']|'')*'|\$\$|\s+|;|[^-'$\s;]+|.", sql):
        if p.startswith('--'):
            continue
        if p.isspace():
            atual += '' if not atual or atual.endswith(' ') else ' '
            continue
        assert not (p[0] == "'" and '\n' in p), 'texto entre aspas com quebra de linha'
        corpo ^= p == '$$'
        atual += p
        if p == ';' and not corpo:
            fora.append(atual)
            atual = ''
    assert not atual.strip() and not corpo, 'arquivo terminou no meio de um comando'
    return fora


def gera(novo, antigo):
    antes = set(comandos(antigo))
    # regras de acesso rodam sempre: valem também para o que acabou de ser criado
    linha = [c for c in comandos(novo) if c not in antes or re.match(r'do |revoke |grant |notify ', c)]
    tabelas = re.findall(r'create table if not exists turma\.(\w+)', ' '.join(linha))
    ultima = max(i for i, c in enumerate(linha) if c.startswith('create table'))
    linha[ultima + 1:ultima + 1] = [f'alter table turma.{t} enable row level security;' for t in tabelas]
    funcoes = re.findall(r'create or replace function (\w+)\.(\w+)\(.*?\$\$(.*?)\$\$;', '\n'.join(linha))
    sql = ' '.join(linha)
    assert '\n' not in sql
    lista = ','.join(f"('{e}','{n}','{hashlib.md5(c.encode()).hexdigest()}')" for e, n, c in funcoes)
    confere = (f"with f(e,n,h) as (values {lista}), t(n) as (values {','.join(f'({chr(39)}{t}{chr(39)})' for t in tabelas)}), "
               "p as (select s.nspname e, p.proname n, md5(p.prosrc) h, p.oid from pg_proc p join pg_namespace s on s.oid = p.pronamespace where s.nspname in ('turma','public')), "
               "x as (select 'função '||f.n q from f where not exists (select 1 from p where p.e = f.e and p.n = f.n and p.h = f.h) "
               "union all select 'tabela '||t.n from t where not exists (select 1 from pg_class c join pg_namespace s on s.oid = c.relnamespace where s.nspname = 'turma' and c.relname = t.n and c.relrowsecurity) "
               "union all select 'acesso '||p.n from p where p.e = 'public' and p.n like 'tm\\_%' and (not has_function_privilege('authenticated', p.oid, 'execute') or (p.n <> 'tm_mensagem' and p.n not like 'tm\\_aovivo\\_%' and has_function_privilege('anon', p.oid, 'execute'))) "
               "union all select 'acesso '||p.n from p where p.e = 'turma' and (has_function_privilege('authenticated', p.oid, 'execute') or has_function_privilege('anon', p.oid, 'execute'))) "
               "select case when count(*) = 0 then 'TUDO CERTO' else 'FALTA: '||string_agg(q, ', ' order by q) end as resultado from x;")
    return sql, confere


if __name__ == '__main__':
    ref, saida = sys.argv[1], Path(sys.argv[2])
    antigo = subprocess.run(['git', 'show', f'{ref}:servidor/turma.sql'], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    sql, confere = gera((ROOT / 'servidor/turma.sql').read_text(encoding='utf-8'), antigo)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / 'servidor-uma-linha.txt').write_text(sql, encoding='utf-8')
    (saida / 'conferencia-uma-linha.txt').write_text(confere, encoding='utf-8')
    print(f'{len(sql)} caracteres; conferência com {len(confere)}')
