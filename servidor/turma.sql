-- Turma (RUN by MR, Ciclo 470): grupos fechados por convite. Rodar inteiro no SQL Editor do Supabase; pode rodar de novo sem perder dados.
-- As tabelas ficam no esquema "turma", que a API não publica. O app só alcança as funções tm_*, que conferem quem chama.
-- A pessoa entra com uma conta anônima (sem e-mail nem senha). O código da conta, guardado no app, devolve a conta em outro celular.
-- Nada de batimentos, peso, calorias, fotos, coordenadas ou horário do treino: tm_publicar só aceita os campos listados nela.

create schema if not exists turma;
revoke all on schema turma from public;

create table if not exists turma.pessoas(
  id uuid primary key default gen_random_uuid(),
  conta uuid unique references auth.users(id) on delete set null,
  chave text not null unique, -- sha256 do código da conta
  apelido text not null check (char_length(apelido) between 2 and 24),
  avatar jsonb,
  regras text not null, -- versão das regras aceitas
  criado timestamptz not null default now());
create table if not exists turma.grupos(
  id uuid primary key default gen_random_uuid(),
  nome text not null check (char_length(nome) between 2 and 40),
  codigo text not null unique,
  dono uuid not null references turma.pessoas(id),
  criado timestamptz not null default now());
create table if not exists turma.membros(
  grupo uuid not null references turma.grupos(id) on delete cascade,
  pessoa uuid not null references turma.pessoas(id) on delete cascade,
  ranking boolean not null default false,
  entrou timestamptz not null default now(),
  primary key (grupo, pessoa));
create index if not exists membros_pessoa on turma.membros(pessoa);
create table if not exists turma.publicacoes(
  id uuid primary key default gen_random_uuid(),
  grupo uuid not null references turma.grupos(id) on delete cascade,
  autor uuid not null references turma.pessoas(id) on delete cascade,
  texto text not null default '' check (char_length(texto) <= 280),
  dados jsonb not null default '{}',
  revista boolean not null default false, -- quem cuida do grupo conferiu e manteve
  criado timestamptz not null default now());
create index if not exists publicacoes_grupo on turma.publicacoes(grupo, criado desc);
create index if not exists publicacoes_autor on turma.publicacoes(autor, criado desc);
create table if not exists turma.incentivos(
  publicacao uuid not null references turma.publicacoes(id) on delete cascade,
  pessoa uuid not null references turma.pessoas(id) on delete cascade,
  tipo smallint not null check (tipo between 0 and 3),
  primary key (publicacao, pessoa));
create index if not exists incentivos_pessoa on turma.incentivos(pessoa);
create table if not exists turma.dias(
  pessoa uuid not null references turma.pessoas(id) on delete cascade,
  dia date not null,
  primary key (pessoa, dia));
create table if not exists turma.bloqueios(
  quem uuid not null references turma.pessoas(id) on delete cascade,
  alvo uuid not null references turma.pessoas(id) on delete cascade,
  primary key (quem, alvo));
create index if not exists bloqueios_alvo on turma.bloqueios(alvo);
-- A denúncia guarda uma cópia do texto: continua valendo se o autor apagar a publicação.
create table if not exists turma.denuncias(
  id uuid primary key default gen_random_uuid(),
  publicacao uuid references turma.publicacoes(id) on delete set null,
  grupo uuid references turma.grupos(id) on delete set null,
  autor uuid references turma.pessoas(id) on delete set null,
  quem uuid references turma.pessoas(id) on delete set null,
  motivo text not null check (motivo in ('ofensa','ameaca','sexual','spam','privacidade','outro')),
  texto text not null default '',
  situacao text not null default 'nova' check (situacao in ('nova','mantida','removida')),
  criado timestamptz not null default now(),
  unique (publicacao, quem));
-- Denúncia de uma pessoa (apelido, avatar, mensagens, comportamento), de qualquer tela da Turma. Quem confere é o responsável pelo app. Guarda o apelido da hora: continua valendo se a pessoa trocar.
create table if not exists turma.denuncias_pessoas(
  id uuid primary key default gen_random_uuid(),
  alvo uuid not null references turma.pessoas(id) on delete cascade,
  quem uuid references turma.pessoas(id) on delete set null,
  motivo text not null check (motivo in ('ofensa','ameaca','sexual','spam','privacidade','outro')),
  apelido text not null default '',
  situacao text not null default 'nova' check (situacao in ('nova','mantida','removida')),
  criado timestamptz not null default now(),
  constraint denuncias_pessoas_alvo_quem_key unique (alvo, quem));
create table if not exists turma.tentativas(conta uuid not null, em timestamptz not null default now());
create index if not exists tentativas_conta on turma.tentativas(conta, em);
-- Mensagens de "Problema ou sugestão": sem conta e sem ligação com a Turma. "ref" vem do app e evita gravar duas vezes a mesma tentativa.
create table if not exists turma.mensagens(
  ref uuid primary key,
  tipo text not null check (tipo in ('problema','ideia','duvida')),
  texto text not null check (char_length(texto) between 1 and 1500),
  contato text not null default '' check (char_length(contato) <= 80),
  aparelho text not null default '' check (char_length(aparelho) <= 300),
  lida boolean not null default false,
  criado timestamptz not null default now());
create index if not exists mensagens_criado on turma.mensagens(criado);

-- Dupla (Ciclo 532): duas pessoas com a mesma meta de dias ativos por semana. Do treino, guarda só quantos dias, por até 5 semanas.
create table if not exists turma.duplas(
  id uuid primary key default gen_random_uuid(),
  codigo text unique, -- some quando a segunda pessoa entra
  a uuid not null unique references turma.pessoas(id) on delete cascade,
  b uuid unique references turma.pessoas(id) on delete cascade,
  meta smallint not null check (meta between 2 and 5),
  semanas int not null default 0, -- semanas em que as duas cumpriram; nunca diminui
  inicio date, -- segunda-feira da semana em que a dupla se formou
  criado timestamptz not null default now(),
  check (a <> b));
create table if not exists turma.dupla_semanas(
  dupla uuid not null references turma.duplas(id) on delete cascade,
  semana date not null,
  dias_a smallint not null default 0 check (dias_a between 0 and 7),
  dias_b smallint not null default 0 check (dias_b between 0 and 7),
  inc_a smallint check (inc_a between 0 and 3), -- incentivo que a pessoa "a" mandou
  inc_b smallint check (inc_b between 0 and 3),
  contada boolean not null default false,
  primary key (dupla, semana));

-- Duelo (Ciclo 570): uma pessoa contra a outra, com prazo. De cada treino guarda só o número que vale no duelo, nunca o lugar nem o horário.
create table if not exists turma.duelos(
  id uuid primary key default gen_random_uuid(),
  codigo text unique, -- some quando a outra pessoa aceita
  a uuid not null references turma.pessoas(id) on delete cascade,
  b uuid references turma.pessoas(id) on delete cascade,
  para uuid references turma.pessoas(id) on delete cascade, -- revanche: o convite aparece direto para esta pessoa
  tipo text not null check (tipo in ('km','tempo','pontos','evol')),
  esporte text check (esporte in ('run','walk','ride','wheel','hand')), -- nulo nos pontos: vale qualquer esporte
  metros int check (metros between 1000 and 50000), -- no melhor tempo e na evolução
  prazo smallint not null check (prazo in (0,1,7,14)), -- 0: até domingo; 1: só hoje
  inicio timestamptz,
  fim timestamptz,
  visto_a boolean not null default false, -- já mandou os treinos depois do fim
  visto_b boolean not null default false,
  msg_a smallint check (msg_a between 0 and 7), -- última mensagem pronta que a pessoa "a" mandou; o texto fica no app
  msg_b smallint check (msg_b between 0 and 7),
  em_a timestamptz,
  em_b timestamptz,
  criado timestamptz not null default now(),
  check (a <> b and a <> para),
  check ((tipo = 'pontos') = (esporte is null)), check ((tipo in ('tempo','evol')) = (metros is not null)));
create index if not exists duelos_a on turma.duelos(a);
create index if not exists duelos_b on turma.duelos(b);
create index if not exists duelos_para on turma.duelos(para);
-- valor: metros (km), segundos (tempo), segundos a menos que o melhor de antes do duelo (evol; o de antes fica no celular) ou pontos. "vivo" é o treino que ainda está sendo gravado.
create table if not exists turma.duelo_treinos(
  id uuid primary key default gen_random_uuid(),
  duelo uuid not null references turma.duelos(id) on delete cascade,
  pessoa uuid not null references turma.pessoas(id) on delete cascade,
  dia date not null,
  valor int check (valor between 0 and 500000), -- nulo: melhor tempo com a distância ainda incompleta
  vivo boolean not null default false,
  metros int, -- andamento ao vivo, só no melhor tempo; some quando o treino termina
  segundos int,
  atual timestamptz not null default now());
create index if not exists duelo_treinos_duelo on turma.duelo_treinos(duelo, pessoa);
create unique index if not exists duelo_treinos_vivo on turma.duelo_treinos(duelo, pessoa) where vivo;

-- Treino marcado (Ciclo 571): várias pessoas largam na mesma hora, cada uma onde estiver. O "mapa" é um desenho pronto do app, sem lugar de verdade:
-- cada pessoa aparece nele pela distância que já fez. A localização nunca chega aqui.
create table if not exists turma.marcados(
  id uuid primary key default gen_random_uuid(),
  codigo text unique, -- só quando é por convite; no grupo, todo mundo do grupo vê
  dono uuid not null references turma.pessoas(id) on delete cascade,
  grupo uuid references turma.grupos(id) on delete cascade,
  nome text not null check (char_length(nome) between 2 and 40),
  metros int not null check (metros between 1000 and 100000),
  mapa smallint not null check (mapa between 0 and 3),
  largada timestamptz not null,
  semanal boolean not null default false,
  criado timestamptz not null default now(),
  check ((grupo is null) or (codigo is null)));
create index if not exists marcados_grupo on turma.marcados(grupo, largada);
create index if not exists marcados_dono on turma.marcados(dono);
create table if not exists turma.marcado_pessoas(
  marcado uuid not null references turma.marcados(id) on delete cascade,
  pessoa uuid not null references turma.pessoas(id) on delete cascade,
  vai boolean, -- nulo: ainda não respondeu
  esporte text not null default 'run' check (esporte in ('run','walk','ride','wheel','hand')),
  pronto timestamptz, -- entrou na largada
  metros int not null default 0,
  segundos int not null default 0,
  chegou int, -- segundos da largada até completar a distância
  saiu boolean not null default false, -- terminou de gravar
  msg smallint check (msg between 0 and 7),
  em timestamptz,
  atual timestamptz not null default now(),
  primary key (marcado, pessoa));
create index if not exists marcado_pessoas_pessoa on turma.marcado_pessoas(pessoa);

-- Liga (Ciclos 572 e 573): nível por tempo em cada atividade, pontos e temporadas. Só participa quem entra, escolhendo a faixa em que quer competir.
alter table turma.duelos add column if not exists apurado boolean not null default false; -- já contou na liga
alter table turma.marcados add column if not exists apurado boolean not null default false;
create table if not exists turma.temporadas(
  n int primary key,
  nome text not null,
  inicio timestamptz not null default now(),
  fim timestamptz); -- nulo: aberta até o responsável mandar encerrar (turma.encerra)
insert into turma.temporadas(n, nome) values (1, 'Temporada Fundadores') on conflict do nothing;
create table if not exists turma.liga_pessoas(
  pessoa uuid primary key references turma.pessoas(id) on delete cascade,
  faixa text not null check (faixa in ('f','m')),
  cidade text, -- só para o ranking da cidade; a pessoa escreve se quiser
  aparece boolean not null default false, -- nos rankings da cidade e do Brasil
  desde timestamptz not null default now());
create table if not exists turma.liga(
  pessoa uuid not null references turma.liga_pessoas(pessoa) on delete cascade,
  esporte text not null check (esporte in ('run','walk','ride','wheel','hand')),
  pelotao smallint check (pelotao between 0 and 4), -- nulo: em classificação
  divisao smallint not null default 3 check (divisao between 0 and 3),
  pontos int not null default 0,
  abaixo smallint not null default 0, -- disputas seguidas abaixo do tempo do pelotão
  pausa boolean not null default false,
  prova boolean not null default false, -- prova de subida liberada
  tentativas smallint not null default 0,
  disputas int not null default 0, -- nesta temporada
  vitorias int not null default 0,
  melhoras int not null default 0,
  primary key (pessoa, esporte));
create index if not exists liga_esporte on turma.liga(esporte, pelotao);
create table if not exists turma.liga_resultados(
  id uuid primary key default gen_random_uuid(),
  pessoa uuid not null references turma.liga_pessoas(pessoa) on delete cascade,
  esporte text not null,
  origem text not null check (origem in ('d','m','p')), -- duelo, treino marcado ou prova de subida
  ref uuid not null,
  ritmo numeric, -- segundos por km, levado para os 5 km
  metros int,
  vitoria smallint,
  com uuid references turma.pessoas(id) on delete set null,
  delta int not null default 0,
  melhora boolean not null default false,
  ganho int, -- segundos mais rápido que o normal da pessoa, na distância feita
  conta boolean not null default true,
  evento text,
  pelotao smallint,
  divisao smallint,
  pontos int,
  em timestamptz not null default clock_timestamp(),
  unique (pessoa, origem, ref));
create table if not exists turma.liga_fins(
  pessoa uuid not null references turma.liga_pessoas(pessoa) on delete cascade,
  temporada int not null references turma.temporadas(n),
  esporte text not null,
  pelotao smallint not null,
  divisao smallint not null,
  pontos int not null,
  disputas int not null,
  vitorias int not null,
  melhoras int not null,
  primary key (pessoa, temporada, esporte));

-- As políticas de linha ficam ligadas e vazias: mesmo que alguém publique o esquema por engano, nada aparece.
do $$ declare t record; begin
  for t in select tablename from pg_tables where schemaname = 'turma' loop
    execute format('alter table turma.%I enable row level security', t.tablename);
  end loop;
end $$;

-- ---------- internas ----------
create or replace function turma.limpo(t text, n int) returns text language sql immutable set search_path = '' as $$
  select left(btrim(regexp_replace(coalesce(t, ''), '[[:cntrl:][:space:]]+', ' ', 'g')), n) $$;
create or replace function turma.sorteia(n int) returns text language sql volatile set search_path = '' as $$
  -- 32 letras e números sem os que se confundem (0, O, 1, I)
  select string_agg(substr('ABCDEFGHJKLMNPQRSTUVWXYZ23456789', (get_byte(b, i) & 31) + 1, 1), '')
  from (select decode(replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', ''), 'hex') b) x,
       -- pula os bytes 6 e 8 de cada uuid, que não são sorteados por inteiro
       lateral (select i from generate_series(0, 31) i where i % 16 not in (6, 8) order by i limit n) y $$;
create or replace function turma.resumo(c text) returns text language sql immutable set search_path = '' as $$
  select encode(sha256(convert_to(upper(regexp_replace(coalesce(c, ''), '[^A-Za-z0-9]', '', 'g')), 'UTF8')), 'hex') $$;
create or replace function turma.eu() returns uuid language plpgsql stable set search_path = '' as $$
declare v uuid; begin
  if auth.uid() is null then raise exception 'sem_conta'; end if;
  select id into v from turma.pessoas where conta = auth.uid();
  if v is null then raise exception 'sem_perfil'; end if;
  return v;
end $$;
create or replace function turma.no_grupo(g uuid, p uuid) returns void language plpgsql stable set search_path = '' as $$
begin
  if not exists (select 1 from turma.membros where grupo = g and pessoa = p) then raise exception 'fora_do_grupo'; end if;
end $$;
create or replace function turma.bloqueado(a uuid, b uuid) returns boolean language sql stable set search_path = '' as $$
  select exists (select 1 from turma.bloqueios where (quem = a and alvo = b) or (quem = b and alvo = a)) $$;
-- no máximo 10 códigos errados por hora em cada conta
create or replace function turma.pode_tentar() returns void language plpgsql set search_path = '' as $$
begin
  delete from turma.tentativas where em < now() - interval '1 hour';
  if (select count(*) from turma.tentativas where conta = auth.uid()) >= 10 then raise exception 'muitas_tentativas'; end if;
end $$;
-- escondida de todos: 2 pessoas denunciaram e quem cuida do grupo ainda não conferiu
create or replace function turma.escondida(p uuid) returns boolean language sql stable set search_path = '' as $$
  select (select count(*) from turma.denuncias where publicacao = p and situacao = 'nova') >= 2 $$;
create or replace function turma.sai(g uuid, p uuid) returns void language plpgsql set search_path = '' as $$
declare novo uuid; begin
  perform 1 from turma.grupos where id = g for update;
  delete from turma.publicacoes where grupo = g and autor = p;
  delete from turma.marcados where grupo = g and dono = p;
  delete from turma.marcado_pessoas x using turma.marcados m where m.id = x.marcado and m.grupo = g and x.pessoa = p;
  delete from turma.membros where grupo = g and pessoa = p;
  if exists (select 1 from turma.grupos where id = g and dono = p) then
    select pessoa into novo from turma.membros where grupo = g order by entrou, pessoa limit 1;
    if novo is null then delete from turma.grupos where id = g; else update turma.grupos set dono = novo where id = g; end if;
  end if;
end $$;

-- ---------- conta ----------
create or replace function public.tm_criar(apelido text, avatar jsonb, regras text, maior boolean) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c text; n text := turma.limpo(apelido, 24); begin
  if auth.uid() is null then raise exception 'sem_conta'; end if;
  if maior is not true then raise exception 'idade'; end if;
  if char_length(n) < 2 then raise exception 'apelido'; end if;
  if char_length(coalesce(regras, '')) not between 1 and 20 then raise exception 'regras'; end if;
  if exists (select 1 from turma.pessoas p where p.conta = auth.uid()) then raise exception 'ja_tem'; end if;
  c := turma.sorteia(20);
  insert into turma.pessoas(conta, chave, apelido, avatar, regras) values (auth.uid(), turma.resumo(c), n, null, tm_criar.regras);
  perform public.tm_perfil(n, avatar);
  return jsonb_build_object('codigo', c);
end $$;

create or replace function public.tm_perfil(apelido text, avatar jsonb) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); n text := turma.limpo(apelido, 24); a jsonb := avatar; begin
  if char_length(n) < 2 then raise exception 'apelido'; end if;
  if a is not null then
    if jsonb_typeof(a) = 'null' then a := null;
    elsif jsonb_typeof(a) <> 'object' then raise exception 'avatar'; end if;
    a := a - 'foto'; -- a foto da camiseta nunca sobe
    if char_length(a::text) > 3000 then raise exception 'avatar'; end if;
  end if;
  update turma.pessoas p set apelido = n, avatar = a where p.id = v;
end $$;

-- Celular novo: a conta anônima de agora assume o perfil do código. O celular antigo perde o acesso.
create or replace function public.tm_recuperar(codigo text) returns boolean
language plpgsql security definer set search_path = '' as $$
declare v uuid; begin
  if auth.uid() is null then raise exception 'sem_conta'; end if;
  perform turma.pode_tentar();
  if exists (select 1 from turma.pessoas where conta = auth.uid()) then raise exception 'ja_tem'; end if;
  select id into v from turma.pessoas where chave = turma.resumo(codigo) for update;
  -- devolve falso em vez de erro, para a tentativa ficar contada
  if v is null then insert into turma.tentativas(conta) values (auth.uid()); return false; end if;
  update turma.pessoas set conta = auth.uid() where id = v;
  return true;
end $$;

-- Apaga perfil, publicações, incentivos e a conta. Grupos com outras pessoas passam para quem entrou primeiro.
create or replace function public.tm_apagar() returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); g uuid; begin
  for g in select grupo from turma.membros where pessoa = v loop perform turma.sai(g, v); end loop;
  update turma.denuncias set texto = '' where autor = v and situacao <> 'nova';
  delete from turma.pessoas where id = v;
  delete from auth.users where id = auth.uid();
end $$;

create or replace function public.tm_estado() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  return (select jsonb_build_object('id', p.id, 'apelido', p.apelido, 'avatar', p.avatar, 'regras', p.regras,
    'grupos', coalesce((select jsonb_agg(jsonb_build_object('id', g.id, 'nome', g.nome, 'dono', g.dono = v, 'ranking', m.ranking,
        'codigo', case when g.dono = v then g.codigo end,
        'pessoas', (select count(*) from turma.membros x where x.grupo = g.id),
        'denuncias', case when g.dono = v then (select count(distinct d.publicacao) from turma.denuncias d where d.grupo = g.id and d.situacao = 'nova' and d.publicacao is not null) else 0 end
      ) order by m.entrou, g.id) from turma.membros m join turma.grupos g on g.id = m.grupo where m.pessoa = v), '[]'::jsonb),
    'bloqueados', coalesce((select jsonb_agg(jsonb_build_object('id', b.alvo, 'apelido', q.apelido) order by q.apelido)
      from turma.bloqueios b join turma.pessoas q on q.id = b.alvo where b.quem = v), '[]'::jsonb))
    from turma.pessoas p where p.id = v);
end $$;

-- ---------- grupos ----------
create or replace function public.tm_grupo(nome text) returns uuid
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); g uuid; n text := turma.limpo(nome, 40); begin
  perform 1 from turma.pessoas where id = v for update;
  if char_length(n) < 2 then raise exception 'nome'; end if;
  if (select count(*) from turma.membros where pessoa = v) >= 5 then raise exception 'limite_grupos'; end if;
  insert into turma.grupos(nome, codigo, dono) values (n, turma.sorteia(8), v) returning id into g;
  insert into turma.membros(grupo, pessoa) values (g, v);
  return g;
end $$;

-- Mostra o nome antes de entrar. Nulo: código errado (contado) ou grupo de quem bloqueou a pessoa.
create or replace function public.tm_convite(codigo text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); g turma.grupos; c text := upper(regexp_replace(coalesce(codigo, ''), '[^A-Za-z0-9]', '', 'g')); begin
  perform turma.pode_tentar();
  select * into g from turma.grupos x where x.codigo = c;
  if g.id is null or turma.bloqueado(g.dono, v) then insert into turma.tentativas(conta) values (auth.uid()); return null; end if;
  return jsonb_build_object('id', g.id, 'nome', g.nome, 'pessoas', (select count(*) from turma.membros where grupo = g.id),
    'dentro', exists (select 1 from turma.membros where grupo = g.id and pessoa = v));
end $$;
create or replace function public.tm_entrar(codigo text) returns uuid
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); c jsonb := public.tm_convite(codigo); g uuid := (c->>'id')::uuid; begin
  if g is null then return null; end if;
  if (c->>'dentro')::boolean then return g; end if;
  perform 1 from turma.pessoas where id = v for update;
  perform 1 from turma.grupos where id = g for update;
  if (select count(*) from turma.membros where pessoa = v) >= 5 then raise exception 'limite_grupos'; end if;
  if (select count(*) from turma.membros where grupo = g) >= 50 then raise exception 'grupo_cheio'; end if;
  insert into turma.membros(grupo, pessoa) values (g, v);
  return g;
end $$;
create or replace function public.tm_sair(grupo uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  perform turma.no_grupo(grupo, v); perform turma.sai(grupo, v);
end $$;
-- Quem cuida do grupo tira alguém; o código do convite muda, para a pessoa não voltar com o antigo.
create or replace function public.tm_tirar(grupo uuid, pessoa uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  if pessoa = v or not exists (select 1 from turma.grupos g where g.id = grupo and g.dono = v) then raise exception 'sem_permissao'; end if;
  perform turma.no_grupo(grupo, pessoa); perform turma.sai(grupo, pessoa);
  update turma.grupos g set codigo = turma.sorteia(8) where g.id = grupo;
end $$;
create or replace function public.tm_novo_codigo(grupo uuid) returns text
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); c text := turma.sorteia(8); begin
  update turma.grupos g set codigo = c where g.id = grupo and g.dono = v;
  if not found then raise exception 'sem_permissao'; end if;
  return c;
end $$;
create or replace function public.tm_pessoas(grupo uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  perform turma.no_grupo(grupo, v);
  return coalesce((select jsonb_agg(jsonb_build_object('id', p.id, 'apelido', p.apelido, 'avatar', p.avatar, 'eu', p.id = v, 'dono', p.id = g.dono) order by m.entrou, p.id)
    from turma.membros m join turma.pessoas p on p.id = m.pessoa join turma.grupos g on g.id = m.grupo
    where m.grupo = tm_pessoas.grupo and not turma.bloqueado(v, p.id)), '[]'::jsonb);
end $$;

-- ---------- publicações ----------
create or replace function public.tm_publicar(grupo uuid, texto text, dados jsonb) returns uuid
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); t text := turma.limpo(texto, 280); d jsonb := '{}'; k text; n numeric; r uuid; begin
  perform turma.no_grupo(grupo, v);
  perform 1 from turma.pessoas where id = v for update;
  if (select count(*) from turma.publicacoes p where p.autor = v and p.criado > now() - interval '1 day') >= 20 then raise exception 'limite_dia'; end if;
  if jsonb_typeof(dados) = 'object' then
    if dados->>'esporte' ~ '^[a-z]{2,12}$' then d := d || jsonb_build_object('esporte', dados->>'esporte'); end if;
    foreach k in array array['metros', 'segundos', 'ritmo'] loop
      if jsonb_typeof(dados->k) = 'number' then
        n := round((dados->>k)::numeric);
        if n between 1 and 1000000 then d := d || jsonb_build_object(k, n); end if;
      end if;
    end loop;
    -- só o desenho: pares de 0 a 1000 em um quadro, sem latitude, longitude nem escala
    if jsonb_typeof(dados->'traco') = 'array' and jsonb_array_length(dados->'traco') between 4 and 400
       and not exists (select 1 from jsonb_array_elements(dados->'traco') e where e::text !~ '^(-1|[0-9]{1,3}|1000)$') then
      d := d || jsonb_build_object('traco', dados->'traco');
    end if;
  end if;
  if t = '' and not d ? 'segundos' and not d ? 'metros' then raise exception 'vazia'; end if;
  insert into turma.publicacoes(grupo, autor, texto, dados) values (tm_publicar.grupo, v, t, d) returning id into r;
  -- guarda 6 meses; denúncias resolvidas, 1 ano
  delete from turma.publicacoes p where p.criado < now() - interval '180 days';
  delete from turma.denuncias x where x.criado < now() - interval '1 year' and x.situacao <> 'nova';
  delete from turma.denuncias_pessoas x where x.criado < now() - interval '1 year' and x.situacao <> 'nova';
  return r;
end $$;
create or replace function public.tm_feed(grupo uuid, antes timestamptz default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  perform turma.no_grupo(grupo, v);
  return coalesce((select jsonb_agg(to_jsonb(x) order by x.criado desc) from (
    select p.id, p.texto, p.dados, p.criado, p.autor = v as meu, q.id as autor, q.apelido, q.avatar,
      (select count(*) from turma.incentivos i where i.publicacao = p.id) as incentivos,
      (select i.tipo from turma.incentivos i where i.publicacao = p.id and i.pessoa = v) as dei,
      p.autor = v and turma.escondida(p.id) as analise
    from turma.publicacoes p join turma.pessoas q on q.id = p.autor
    where p.grupo = tm_feed.grupo and (antes is null or p.criado < antes) and not turma.bloqueado(v, p.autor)
      and not exists (select 1 from turma.denuncias d where d.publicacao = p.id and d.quem = v)
      and (p.autor = v or not turma.escondida(p.id))
    order by p.criado desc limit 20) x), '[]'::jsonb);
end $$;
create or replace function turma.vejo(p uuid, v uuid) returns turma.publicacoes language plpgsql stable set search_path = '' as $$
declare r turma.publicacoes; begin
  select x.* into r from turma.publicacoes x join turma.membros m on m.grupo = x.grupo and m.pessoa = v where x.id = p and not turma.bloqueado(v, x.autor);
  if r.id is null then raise exception 'nao_achei'; end if;
  return r;
end $$;
create or replace function public.tm_incentivar(publicacao uuid, tipo int) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); r turma.publicacoes := turma.vejo(publicacao, v); begin
  if r.autor = v then raise exception 'sem_permissao'; end if;
  if tipo is null then delete from turma.incentivos i where i.publicacao = r.id and i.pessoa = v;
  else insert into turma.incentivos values (r.id, v, tipo) on conflict on constraint incentivos_pkey do update set tipo = excluded.tipo; end if;
end $$;
-- apaga quem publicou ou quem cuida do grupo
create or replace function public.tm_apagar_publicacao(publicacao uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); r turma.publicacoes; begin
  select * into r from turma.publicacoes where id = publicacao;
  if r.id is null then return; end if;
  if r.autor <> v and not exists (select 1 from turma.grupos g where g.id = r.grupo and g.dono = v) then raise exception 'sem_permissao'; end if;
  if r.autor <> v then update turma.denuncias d set situacao = 'removida' where d.publicacao = r.id; end if;
  delete from turma.publicacoes where id = r.id;
end $$;

-- ---------- cuidado com as pessoas ----------
create or replace function public.tm_denunciar(publicacao uuid, motivo text) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); r turma.publicacoes := turma.vejo(publicacao, v); begin
  if r.autor = v then raise exception 'sem_permissao'; end if;
  insert into turma.denuncias(publicacao, grupo, autor, quem, motivo, texto, situacao)
    values (r.id, r.grupo, r.autor, v, tm_denunciar.motivo, r.texto, case when r.revista then 'mantida' else 'nova' end)
    on conflict on constraint denuncias_publicacao_quem_key do nothing;
end $$;
-- a pessoa v vê a pessoa p em alguma tela: mesmo grupo, dupla, duelo, treino marcado ou ranking aberto
create or replace function turma.conhece(v uuid, p uuid) returns boolean language sql stable set search_path = '' as $$
  select v <> p and (exists (select 1 from turma.membros a join turma.membros b on b.grupo = a.grupo where a.pessoa = v and b.pessoa = p)
    or exists (select 1 from turma.duplas d where (d.a = v and d.b = p) or (d.b = v and d.a = p))
    or exists (select 1 from turma.duelos d where (d.a = v and p in (d.b, d.para)) or (d.a = p and v in (d.b, d.para)))
    or exists (select 1 from turma.marcado_pessoas a join turma.marcado_pessoas b on b.marcado = a.marcado where a.pessoa = v and b.pessoa = p)
    or exists (select 1 from turma.liga_pessoas q join turma.liga l on l.pessoa = q.pessoa where q.pessoa = p and q.aparece and l.pelotao is not null)) $$;
create or replace function public.tm_denunciar_pessoa(pessoa uuid, motivo text) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  -- quem acabou de bloquear ainda pode denunciar
  if turma.conhece(v, pessoa) is not true and not exists (select 1 from turma.bloqueios b where b.quem = v and b.alvo = tm_denunciar_pessoa.pessoa) then raise exception 'sem_pessoa'; end if;
  insert into turma.denuncias_pessoas(alvo, quem, motivo, apelido) select p.id, v, tm_denunciar_pessoa.motivo, p.apelido from turma.pessoas p where p.id = tm_denunciar_pessoa.pessoa
    on conflict on constraint denuncias_pessoas_alvo_quem_key do update set motivo = excluded.motivo, apelido = excluded.apelido, situacao = 'nova', criado = now();
end $$;
create or replace function public.tm_bloquear(pessoa uuid, sim boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  if sim is not true then delete from turma.bloqueios where quem = v and alvo = tm_bloquear.pessoa; return; end if;
  if turma.conhece(v, pessoa) is not true then raise exception 'nao_achei'; end if;
  insert into turma.bloqueios values (v, tm_bloquear.pessoa) on conflict do nothing;
  delete from turma.duplas d where (d.a = v and d.b = tm_bloquear.pessoa) or (d.b = v and d.a = tm_bloquear.pessoa);
  delete from turma.duelos d where (d.a = v and tm_bloquear.pessoa in (d.b, d.para)) or (d.a = tm_bloquear.pessoa and v in (d.b, d.para));
  delete from turma.incentivos i using turma.publicacoes p where p.id = i.publicacao
    and ((i.pessoa = v and p.autor = tm_bloquear.pessoa) or (i.pessoa = tm_bloquear.pessoa and p.autor = v));
end $$;
-- Para quem cuida do grupo. Quem denunciou não aparece. A pessoa vê também quando a publicação é dela.
create or replace function public.tm_denuncias(grupo uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  if not exists (select 1 from turma.grupos g where g.id = grupo and g.dono = v) then raise exception 'sem_permissao'; end if;
  return coalesce((select jsonb_agg(to_jsonb(x) order by x.criado) from (
    select p.id, p.texto, p.criado, q.apelido, p.autor = v as meu, count(*) as vezes, jsonb_agg(distinct d.motivo) as motivos
    from turma.denuncias d join turma.publicacoes p on p.id = d.publicacao join turma.pessoas q on q.id = p.autor
    where d.grupo = tm_denuncias.grupo and d.situacao = 'nova' group by p.id, q.apelido) x), '[]'::jsonb);
end $$;
create or replace function public.tm_manter(publicacao uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); r turma.publicacoes; begin
  select p.* into r from turma.publicacoes p join turma.grupos g on g.id = p.grupo where p.id = publicacao and g.dono = v;
  -- ninguém absolve a própria publicação: esse caso fica para o responsável pelo app
  if r.id is null or r.autor = v then raise exception 'sem_permissao'; end if;
  update turma.publicacoes set revista = true where id = r.id;
  update turma.denuncias d set situacao = 'mantida' where d.publicacao = r.id;
end $$;

-- ---------- semana do grupo: 10 pontos por dia ativo, só de quem ligou ----------
create or replace function turma.segunda() returns date language sql stable set search_path = '' as $$
  select date_trunc('week', now() at time zone 'America/Sao_Paulo')::date $$;
create or replace function public.tm_ranking(grupo uuid, sim boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  perform turma.no_grupo(grupo, v);
  update turma.membros m set ranking = coalesce(sim, false) where m.grupo = tm_ranking.grupo and m.pessoa = v;
  if not exists (select 1 from turma.membros m where m.pessoa = v and m.ranking) then delete from turma.dias where pessoa = v; end if;
end $$;
-- O app manda só as datas desta semana em que houve atividade.
create or replace function public.tm_dias(dias date[]) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); hoje date := (now() at time zone 'America/Sao_Paulo')::date; begin
  delete from turma.dias where pessoa = v;
  if not exists (select 1 from turma.membros m where m.pessoa = v and m.ranking) then return; end if;
  insert into turma.dias select v, d from (select distinct unnest(tm_dias.dias) d) x where d between turma.segunda() and hoje;
end $$;
create or replace function public.tm_semana(grupo uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  perform turma.no_grupo(grupo, v);
  return coalesce((select jsonb_agg(to_jsonb(x) order by x.pontos desc, x.apelido) from (
    select p.id, p.apelido, p.avatar, p.id = v as eu, 10 * (select count(*) from turma.dias d where d.pessoa = p.id and d.dia >= turma.segunda()) as pontos
    from turma.membros m join turma.pessoas p on p.id = m.pessoa
    where m.grupo = tm_semana.grupo and m.ranking and not turma.bloqueado(v, p.id)) x), '[]'::jsonb);
end $$;

-- ---------- dupla: a semana conta quando as duas pessoas cumprem a meta ----------
create or replace function turma.minha_dupla(v uuid) returns turma.duplas language sql stable set search_path = '' as $$
  select d.* from turma.duplas d where d.a = v or d.b = v limit 1 $$;
-- Nulo: sem dupla. Sem "par": convite esperando a outra pessoa.
create or replace function public.tm_dupla() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v uuid := turma.eu(); d turma.duplas := turma.minha_dupla(v); s turma.dupla_semanas; souA boolean; begin
  if d.id is null then return null; end if;
  souA := d.a = v;
  select * into s from turma.dupla_semanas x where x.dupla = d.id and x.semana = turma.segunda();
  return jsonb_build_object('codigo', d.codigo, 'meta', d.meta, 'semanas', d.semanas, 'semana', turma.segunda(),
    'dias', coalesce(case when souA then s.dias_a else s.dias_b end, 0), 'dei', case when souA then s.inc_a else s.inc_b end,
    'par', (select jsonb_build_object('id', p.id, 'apelido', p.apelido, 'avatar', p.avatar,
        'dias', coalesce(case when souA then s.dias_b else s.dias_a end, 0), 'mandou', case when souA then s.inc_b else s.inc_a end)
      from turma.pessoas p where p.id = case when souA then d.b else d.a end));
end $$;
create or replace function public.tm_dupla_criar(meta int) returns text
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); c text := turma.sorteia(8); begin
  if meta is null or meta not between 2 and 5 then raise exception 'meta'; end if;
  perform 1 from turma.pessoas where id = v for update;
  if (turma.minha_dupla(v)).id is not null then raise exception 'ja_tem_dupla'; end if;
  insert into turma.duplas(codigo, a, meta) values (c, v, tm_dupla_criar.meta);
  return c;
end $$;
-- Mostra quem convidou antes de aceitar. Nulo: código errado ou já usado (contado), ou alguém bloqueou o outro.
create or replace function public.tm_dupla_convite(codigo text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); d turma.duplas; begin
  perform turma.pode_tentar();
  select * into d from turma.duplas x where x.codigo = upper(regexp_replace(coalesce(tm_dupla_convite.codigo, ''), '[^A-Za-z0-9]', '', 'g'));
  if d.id is null or turma.bloqueado(d.a, v) then insert into turma.tentativas(conta) values (auth.uid()); return null; end if;
  if d.a = v then raise exception 'propria'; end if;
  return (select jsonb_build_object('id', d.id, 'meta', d.meta, 'apelido', p.apelido, 'avatar', p.avatar) from turma.pessoas p where p.id = d.a);
end $$;
create or replace function public.tm_dupla_aceitar(codigo text) returns boolean
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); c jsonb := public.tm_dupla_convite(codigo); begin
  if c is null then return false; end if;
  perform 1 from turma.pessoas where id = v for update;
  if (turma.minha_dupla(v)).b is not null then raise exception 'ja_tem_dupla'; end if;
  delete from turma.duplas d where d.a = v; -- o próprio convite, que ninguém aceitou
  update turma.duplas d set b = v, codigo = null, inicio = turma.segunda() where d.id = (c->>'id')::uuid and d.b is null;
  return found;
end $$;
create or replace function public.tm_dupla_meta(meta int) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  if meta is null or meta not between 2 and 5 then raise exception 'meta'; end if;
  update turma.duplas d set meta = tm_dupla_meta.meta where d.a = v or d.b = v;
end $$;
-- O app manda quantos dias teve atividade nesta semana e na anterior, para o domingo contar mesmo se o app só abrir na segunda.
create or replace function public.tm_dupla_dias(semana date, dias int, antes int) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); d turma.duplas; s date; n int; begin
  select * into d from turma.duplas x where (x.a = v or x.b = v) and x.b is not null for update;
  if d.id is null or semana is distinct from turma.segunda() then return; end if;
  foreach s in array array[semana, semana - 7] loop
    continue when s < d.inicio;
    n := least(greatest(coalesce(case when s = semana then dias else antes end, 0), 0), 7);
    insert into turma.dupla_semanas as x (dupla, semana, dias_a, dias_b) values (d.id, s, case when d.a = v then n else 0 end, case when d.b = v then n else 0 end)
      on conflict on constraint dupla_semanas_pkey do update set
        dias_a = case when d.a = v then n else x.dias_a end, dias_b = case when d.b = v then n else x.dias_b end;
    update turma.dupla_semanas x set contada = true where x.dupla = d.id and x.semana = s and not x.contada and least(x.dias_a, x.dias_b) >= d.meta;
    if found then update turma.duplas x set semanas = x.semanas + 1 where x.id = d.id; end if;
  end loop;
  delete from turma.dupla_semanas x where x.dupla = d.id and x.semana < turma.segunda() - 28;
end $$;
create or replace function public.tm_dupla_incentivar(tipo int) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); d turma.duplas := turma.minha_dupla(v); begin
  if d.b is null then raise exception 'nao_achei'; end if;
  insert into turma.dupla_semanas as x (dupla, semana, inc_a, inc_b) values (d.id, turma.segunda(), case when d.a = v then tipo end, case when d.b = v then tipo end)
    on conflict on constraint dupla_semanas_pkey do update set
      inc_a = case when d.a = v then tipo else x.inc_a end, inc_b = case when d.b = v then tipo else x.inc_b end;
end $$;
-- Desfaz a dupla ou cancela o convite: apaga tudo dela.
create or replace function public.tm_dupla_sair() returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  delete from turma.duplas d where d.a = v or d.b = v;
end $$;

-- ---------- duelo: mais km, melhor tempo ou mais pontos, até o prazo ----------
-- Depois do fim, os celulares têm 12 horas para mandar o que faltou. Se os dois já mandaram, o resultado sai antes.
create or replace function turma.fechado(d turma.duelos) returns boolean language sql stable set search_path = '' as $$
  select d.fim is not null and (now() >= d.fim + interval '12 hours' or (now() >= d.fim and d.visto_a and d.visto_b)) $$;
-- Um treino de cada vez, com no máximo 120 pontos por dia. Nulo: ainda sem tempo.
create or replace function turma.placar(d turma.duelos, p uuid) returns int language sql stable set search_path = '' as $$
  select case d.tipo
    when 'tempo' then (select min(t.valor) from turma.duelo_treinos t where t.duelo = d.id and t.pessoa = p)
    when 'evol' then (select max(t.valor) from turma.duelo_treinos t where t.duelo = d.id and t.pessoa = p)
    when 'km' then (select coalesce(sum(t.valor), 0) from turma.duelo_treinos t where t.duelo = d.id and t.pessoa = p)
    else (select coalesce(sum(x.n), 0) from (select least(sum(t.valor), 120) n from turma.duelo_treinos t where t.duelo = d.id and t.pessoa = p group by t.dia) x) end::int $$;
create or replace function turma.duelos_abertos(v uuid) returns int language sql stable set search_path = '' as $$
  select count(*)::int from turma.duelos d where (d.a = v or d.b = v) and (d.fim is null or now() < d.fim) $$;
create or replace function turma.duelo_meu(duelo uuid, v uuid) returns turma.duelos language plpgsql stable set search_path = '' as $$
declare d turma.duelos; begin
  select * into d from turma.duelos x where x.id = duelo and (x.a = v or x.b = v or x.para = v);
  if d.id is null then raise exception 'sem_duelo'; end if;
  return d;
end $$;
-- Em andamento, convites e os 10 últimos terminados.
create or replace function public.tm_duelos() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  return coalesce((select jsonb_agg(x.j order by x.fechado, x.ordem desc) from (
    select turma.fechado(d) as fechado, coalesce(d.fim, d.criado) as ordem, row_number() over (partition by turma.fechado(d) order by coalesce(d.fim, d.criado) desc) as n,
      jsonb_build_object('id', d.id, 'tipo', d.tipo, 'esporte', d.esporte, 'metros', d.metros, 'prazo', d.prazo, 'inicio', d.inicio, 'fim', d.fim, 'fechado', turma.fechado(d),
        'codigo', case when d.b is null then d.codigo end, 'chamado', d.b is null and d.para = v, 'eu', turma.placar(d, v),
        'par', (select jsonb_build_object('id', p.id, 'apelido', p.apelido, 'avatar', p.avatar, 'valor', turma.placar(d, p.id), 'msg', case when d.a = v then d.msg_b else d.msg_a end, 'em', case when d.a = v then d.em_b else d.em_a end,
            'vivo', exists (select 1 from turma.duelo_treinos t where t.duelo = d.id and t.pessoa = p.id and t.vivo and t.atual > now() - interval '90 seconds'))
          from turma.pessoas p where p.id = case when d.a = v then coalesce(d.b, d.para) else d.a end),
        'treinos', coalesce((select jsonb_agg(jsonb_build_object('meu', t.pessoa = v, 'dia', t.dia, 'valor', t.valor, 'vivo', t.vivo and t.atual > now() - interval '90 seconds') order by t.dia desc, t.atual desc)
          from (select * from turma.duelo_treinos y where y.duelo = d.id and (y.valor > 0 or d.tipo = 'evol' and y.valor = 0) order by y.dia desc, y.atual desc limit 6) t), '[]'::jsonb)) as j
    from turma.duelos d where (d.a = v or d.b = v or d.para = v) and (d.b is not null or d.criado > now() - interval '7 days')) x where not x.fechado or x.n <= 10), '[]'::jsonb);
end $$;
create or replace function public.tm_duelo_criar(tipo text, esporte text, metros int, prazo int) returns text
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); c text := turma.sorteia(8); begin
  perform 1 from turma.pessoas where id = v for update;
  delete from turma.duelos d where (d.b is null and d.criado < now() - interval '7 days') or d.fim < now() - interval '180 days';
  if turma.duelos_abertos(v) >= 3 then raise exception 'limite_duelos'; end if;
  insert into turma.duelos(codigo, a, tipo, esporte, metros, prazo) values (c, v, tm_duelo_criar.tipo, tm_duelo_criar.esporte, tm_duelo_criar.metros, tm_duelo_criar.prazo);
  return c;
end $$;
-- Mostra o desafio antes de aceitar. Nulo: código errado, vencido ou já usado (contado), ou alguém bloqueou o outro.
create or replace function public.tm_duelo_convite(codigo text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); d turma.duelos; begin
  perform turma.pode_tentar();
  select * into d from turma.duelos x where x.codigo = upper(regexp_replace(coalesce(tm_duelo_convite.codigo, ''), '[^A-Za-z0-9]', '', 'g')) and x.criado > now() - interval '7 days';
  if d.id is null or (d.para is not null and v not in (d.a, d.para)) or turma.bloqueado(d.a, v) then insert into turma.tentativas(conta) values (auth.uid()); return null; end if;
  if d.a = v then raise exception 'propria'; end if;
  return (select jsonb_build_object('id', d.id, 'tipo', d.tipo, 'esporte', d.esporte, 'metros', d.metros, 'prazo', d.prazo, 'apelido', p.apelido, 'avatar', p.avatar) from turma.pessoas p where p.id = d.a);
end $$;
create or replace function public.tm_duelo_aceitar(codigo text) returns boolean
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); c jsonb := public.tm_duelo_convite(codigo); hoje date := (now() at time zone 'America/Sao_Paulo')::date; begin
  if c is null then return false; end if;
  perform 1 from turma.pessoas where id = v for update;
  if turma.duelos_abertos(v) >= 3 then raise exception 'limite_duelos'; end if;
  -- termina à meia-noite de Brasília; aceito no domingo, "até domingo" vai até o seguinte
  update turma.duelos d set b = v, codigo = null, para = null, inicio = now(),
      fim = (hoje + case when d.prazo = 0 then 8 - extract(isodow from hoje)::int + case when extract(isodow from hoje) = 7 then 7 else 0 end else d.prazo end)::timestamp at time zone 'America/Sao_Paulo'
    where d.id = (c->>'id')::uuid and d.b is null;
  return found;
end $$;
-- O app manda a lista inteira dos treinos que valem, e ela troca a anterior: treino apagado ou corrigido se acerta sozinho.
-- gravando: há um treino ao vivo em andamento, que fica como está.
-- Devolve se foi a última vez: o relógio que decide é o do servidor, porque o do celular pode estar adiantado.
create or replace function public.tm_duelo_treinos(duelo uuid, treinos jsonb, gravando boolean) returns boolean
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); d turma.duelos; begin
  select * into d from turma.duelos x where x.id = duelo and v in (x.a, x.b) for update;
  if d.id is null or d.b is null or turma.fechado(d) then return true; end if;
  if jsonb_typeof(treinos) is distinct from 'array' or jsonb_array_length(treinos) > 100 then raise exception 'treinos'; end if;
  delete from turma.duelo_treinos t where t.duelo = d.id and t.pessoa = v and not (t.vivo and coalesce(gravando, false));
  insert into turma.duelo_treinos(duelo, pessoa, dia, valor)
    select d.id, v, x.dia, x.valor from jsonb_to_recordset(treinos) x(dia date, valor int)
    where x.dia between (d.inicio at time zone 'America/Sao_Paulo')::date - 1 and (d.fim at time zone 'America/Sao_Paulo')::date and turma.valor_ok(d, x.valor);
  if now() >= d.fim and gravando is not true then
    update turma.duelos x set visto_a = x.visto_a or x.a = v, visto_b = x.visto_b or x.b = v where x.id = d.id;
    return true;
  end if;
  return false;
end $$;
-- Recusa o impossível: mais de 400 km em um treino, tempo mais rápido que os recordes mundiais ou pontos acima do limite do dia.
create or replace function turma.valor_ok(d turma.duelos, n int) returns boolean language sql immutable set search_path = '' as $$
  select n >= case d.tipo when 'evol' then 0 else 1 end and case d.tipo when 'evol' then n <= 86400 when 'km' then n <= 400000 when 'pontos' then n <= 120
    else n >= d.metros / case when d.esporte in ('ride', 'hand') then 20.0 when d.esporte = 'wheel' then 11.0 else 7.5 end and n <= 172800 end $$;
-- Treino em andamento: grava o meu e devolve, na mesma chamada, só os números do outro.
-- vivos: [{duelo, valor, metros, segundos}]. Lista vazia ou nula só lê; assim quem não mostra os seus ao vivo ainda acompanha.
create or replace function public.tm_duelo_vivo(dia date, vivos jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); r record; d turma.duelos; hoje date := (now() at time zone 'America/Sao_Paulo')::date; begin
  if jsonb_typeof(vivos) = 'array' and jsonb_array_length(vivos) <= 3 and dia between hoje - 1 and hoje + 1 then
    for r in select * from jsonb_to_recordset(vivos) x(duelo uuid, valor int, metros int, segundos int) order by x.duelo loop
      select * into d from turma.duelos x where x.id = r.duelo and v in (x.a, x.b) and x.b is not null for update;
      continue when d.id is null or turma.fechado(d);
      if not turma.valor_ok(d, r.valor) then r.valor := null; end if;
      if d.tipo in ('km', 'pontos') then r.valor := coalesce(r.valor, 0); end if;
      if d.tipo <> 'tempo' or r.metros is null or r.segundos is null or r.metros not between 0 and 400000 or r.segundos not between 0 and 172800 then r.metros := null; r.segundos := null; end if;
      insert into turma.duelo_treinos as t (duelo, pessoa, dia, valor, vivo, metros, segundos) values (d.id, v, tm_duelo_vivo.dia, r.valor, true, r.metros, r.segundos)
        on conflict (duelo, pessoa) where vivo do update set dia = excluded.dia, valor = excluded.valor, metros = excluded.metros, segundos = excluded.segundos, atual = now();
    end loop;
  end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', e.id, 'valor', turma.placar(e, o.p), 'msg', case when e.a = v then e.msg_b else e.msg_a end, 'em', case when e.a = v then e.em_b else e.em_a end,
      'vivo', t.id is not null, 'metros', t.metros, 'segundos', t.segundos, 'idade', extract(epoch from now() - t.atual)::int))
    from turma.duelos e cross join lateral (select case when e.a = v then e.b else e.a end as p) o
    left join turma.duelo_treinos t on t.duelo = e.id and t.pessoa = o.p and t.vivo and t.atual > now() - interval '90 seconds'
    where v in (e.a, e.b) and e.b is not null and not turma.fechado(e)), '[]'::jsonb);
end $$;
-- Mensagem pronta, lida em voz alta no treino do outro. Só o número dela passa pelo servidor. Uma a cada 15 segundos.
create or replace function public.tm_duelo_mensagem(duelo uuid, msg int) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); d turma.duelos; begin
  select * into d from turma.duelos x where x.id = duelo and x.b is not null and v in (x.a, x.b) for update;
  if d.id is null then raise exception 'sem_duelo'; end if;
  if msg is null or msg not between 0 and 7 then raise exception 'msg'; end if;
  if (case when d.a = v then d.em_a else d.em_b end) > now() - interval '15 seconds' then raise exception 'espera'; end if;
  if d.a = v then update turma.duelos x set msg_a = msg, em_a = now() where x.id = d.id;
  else update turma.duelos x set msg_b = msg, em_b = now() where x.id = d.id; end if;
end $$;
-- O mesmo duelo de novo, sem código: aparece direto para a outra pessoa, que aceita ou não.
create or replace function public.tm_duelo_revanche(duelo uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); d turma.duelos; o uuid; begin
  perform 1 from turma.pessoas where id = v for update;
  d := turma.duelo_meu(duelo, v); o := case when d.a = v then d.b else d.a end;
  if o is null or not turma.fechado(d) then raise exception 'sem_duelo'; end if;
  if turma.duelos_abertos(v) >= 3 then raise exception 'limite_duelos'; end if;
  if exists (select 1 from turma.duelos x where x.b is null and x.criado > now() - interval '7 days' and ((x.a = v and x.para = o) or (x.a = o and x.para = v))) then raise exception 'ja_chamou'; end if;
  insert into turma.duelos(codigo, a, para, tipo, esporte, metros, prazo) values (turma.sorteia(8), v, o, d.tipo, d.esporte, d.metros, d.prazo);
end $$;
-- Cancela o convite, recusa a revanche ou sai do duelo: apaga para as duas pessoas.
create or replace function public.tm_duelo_sair(duelo uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  -- apagar um duelo terminado não desfaz o que ele valeu na liga
  perform turma.apura(v);
  delete from turma.duelos d where d.id = duelo and (d.a = v or d.b = v or d.para = v);
end $$;

-- ---------- treino marcado: várias pessoas, a mesma largada ----------
create or replace function turma.vejo_marcado(marcado uuid, v uuid) returns turma.marcados language plpgsql stable set search_path = '' as $$
declare m turma.marcados; begin
  select * into m from turma.marcados x where x.id = marcado and not turma.bloqueado(v, x.dono)
    and (x.dono = v or exists (select 1 from turma.marcado_pessoas p where p.marcado = x.id and p.pessoa = v) or exists (select 1 from turma.membros b where b.grupo = x.grupo and b.pessoa = v));
  if m.id is null then raise exception 'sem_marcado'; end if;
  return m;
end $$;
-- Acaba quando todos que largaram terminaram (depois dos 15 minutos de tolerância) ou 8 horas depois da largada.
create or replace function turma.marcado_fim(m turma.marcados) returns boolean language sql stable set search_path = '' as $$
  select now() > m.largada + interval '8 hours' or (now() > m.largada + interval '15 minutes'
    and exists (select 1 from turma.marcado_pessoas p where p.marcado = m.id and p.pronto is not null)
    and not exists (select 1 from turma.marcado_pessoas p where p.marcado = m.id and p.pronto is not null and p.chegou is null and not p.saiu)) $$;
-- escudo que as outras pessoas veem: nível, moldura da última temporada e quem é da Temporada Fundadores
create or replace function turma.placa(p uuid, e text) returns jsonb language sql stable set search_path = '' as $$
  select jsonb_build_object('pelotao', l.pelotao, 'divisao', l.divisao, 'pontos', l.pontos, 'moldura', (select f.pelotao from turma.liga_fins f where f.pessoa = p order by f.temporada desc, f.pelotao desc limit 1),
    'fundador', exists (select 1 from turma.liga_fins f where f.pessoa = p and f.temporada = 1)) from turma.liga l where l.pessoa = p and l.esporte = e and l.pelotao is not null $$;
create or replace function turma.marcado_json(m turma.marcados, v uuid, todos boolean) returns jsonb language sql stable set search_path = '' as $$
  select jsonb_build_object('id', m.id, 'nome', m.nome, 'metros', m.metros, 'mapa', m.mapa, 'largada', m.largada, 'semanal', m.semanal, 'codigo', m.codigo, 'dono', m.dono = v, 'agora', clock_timestamp(),
    'grupo', (select g.nome from turma.grupos g where g.id = m.grupo), 'fechado', turma.marcado_fim(m),
    'vai', (select p.vai from turma.marcado_pessoas p where p.marcado = m.id and p.pessoa = v), 'esporte', (select p.esporte from turma.marcado_pessoas p where p.marcado = m.id and p.pessoa = v),
    'vao', (select count(*) from turma.marcado_pessoas p where p.marcado = m.id and p.vai and not turma.bloqueado(v, p.pessoa)),
    'pessoas', coalesce((select jsonb_agg(jsonb_build_object('id', x.pessoa, 'apelido', q.apelido, 'avatar', q.avatar, 'eu', x.pessoa = v, 'marcou', x.pessoa = m.dono, 'esporte', x.esporte, 'pronto', x.pronto is not null,
          'metros', x.metros, 'segundos', x.segundos, 'chegou', x.chegou, 'saiu', x.saiu, 'nivel', turma.placa(x.pessoa, x.esporte), 'ganho', case when x.chegou is not null then (select greatest(0, z.ganho) from turma.liga_resultados z where z.pessoa = x.pessoa and z.origem = 'm' and z.ref = m.id) end, 'vivo', x.pronto is not null and not x.saiu and x.atual > now() - interval '90 seconds', 'idade', extract(epoch from now() - x.atual)::int)
        order by x.chegou nulls last, x.metros desc, x.pessoa = m.dono desc, q.apelido, x.pessoa)
      from (select * from turma.marcado_pessoas p where p.marcado = m.id and p.vai and not turma.bloqueado(v, p.pessoa) order by p.pessoa = v desc, p.chegou nulls last, p.metros desc limit case when todos then 50 else 6 end) x
      join turma.pessoas q on q.id = x.pessoa), '[]'::jsonb)) $$;
-- Os que ainda vão acontecer e os 10 últimos. O que se repete toda semana ganha a próxima data aqui, com quem já participava.
create or replace function public.tm_marcados() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); m turma.marcados; n uuid; begin
  for m in select x.* from turma.marcados x where x.semanal and x.largada < now() - interval '8 hours'
      and (x.dono = v or exists (select 1 from turma.marcado_pessoas p where p.marcado = x.id and p.pessoa = v) or exists (select 1 from turma.membros b where b.grupo = x.grupo and b.pessoa = v)) for update skip locked loop
    update turma.marcados x set semanal = false, codigo = null where x.id = m.id;
    insert into turma.marcados(codigo, dono, grupo, nome, metros, mapa, largada, semanal)
      values (m.codigo, m.dono, m.grupo, m.nome, m.metros, m.mapa, m.largada + interval '7 days' * ceil(extract(epoch from now() - m.largada) / 604800), true) returning id into n;
    insert into turma.marcado_pessoas(marcado, pessoa, vai, esporte) select n, p.pessoa, case when p.pessoa = m.dono then true end, p.esporte from turma.marcado_pessoas p where p.marcado = m.id;
  end loop;
  return coalesce((select jsonb_agg(z.j order by z.fim, case when z.fim then -extract(epoch from z.largada) else extract(epoch from z.largada) end) from (
    select turma.marcado_json(y, v, false) j, turma.marcado_fim(y) fim, y.largada, row_number() over (partition by turma.marcado_fim(y) order by case when turma.marcado_fim(y) then -extract(epoch from y.largada) else extract(epoch from y.largada) end) k
    from turma.marcados y where not turma.bloqueado(v, y.dono) and (y.dono = v or exists (select 1 from turma.marcado_pessoas p where p.marcado = y.id and p.pessoa = v) or exists (select 1 from turma.membros b where b.grupo = y.grupo and b.pessoa = v))) z
    where z.k <= case when z.fim then 10 else 30 end), '[]'::jsonb);
end $$;
create or replace function public.tm_marcado(marcado uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  if exists (select 1 from turma.marcados m where m.id = marcado and not m.apurado and turma.marcado_fim(m)) then perform turma.apura(v); end if;
  return turma.marcado_json(turma.vejo_marcado(marcado, v), v, true);
end $$;
create or replace function public.tm_marcado_criar(grupo uuid, nome text, metros int, mapa int, largada timestamptz, semanal boolean, esporte text) returns uuid
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); n text := turma.limpo(nome, 40); i uuid; begin
  perform 1 from turma.pessoas where id = v for update;
  if grupo is not null then perform turma.no_grupo(grupo, v); end if;
  if char_length(n) < 2 then raise exception 'nome_marcado'; end if;
  if largada is null or largada < now() + interval '1 minute' or largada > now() + interval '90 days' then raise exception 'data'; end if;
  delete from turma.marcados x where x.largada < now() - interval '180 days';
  if (select count(*) from turma.marcados x where x.dono = v and x.largada > now()) >= 5 then raise exception 'limite_marcados'; end if;
  insert into turma.marcados(codigo, dono, grupo, nome, metros, mapa, largada, semanal)
    values (case when tm_marcado_criar.grupo is null then turma.sorteia(8) end, v, tm_marcado_criar.grupo, n, tm_marcado_criar.metros, tm_marcado_criar.mapa, tm_marcado_criar.largada, coalesce(tm_marcado_criar.semanal, false)) returning id into i;
  insert into turma.marcado_pessoas(marcado, pessoa, vai, esporte) values (i, v, true, tm_marcado_criar.esporte);
  return i;
end $$;
-- Mostra o treino antes de responder. Nulo: código errado (contado), treino que já passou ou de quem bloqueou a pessoa.
create or replace function public.tm_marcado_convite(codigo text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); m turma.marcados; begin
  perform turma.pode_tentar();
  select * into m from turma.marcados x where x.codigo = upper(regexp_replace(coalesce(tm_marcado_convite.codigo, ''), '[^A-Za-z0-9]', '', 'g')) and x.largada > now() - interval '15 minutes';
  if m.id is null or turma.bloqueado(m.dono, v) then insert into turma.tentativas(conta) values (auth.uid()); return null; end if;
  return turma.marcado_json(m, v, true);
end $$;
-- Responde se vai. Quem recebeu o código manda junto; no grupo, basta ser do grupo.
create or replace function public.tm_marcado_ir(marcado uuid, codigo text, vai boolean, esporte text) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); m turma.marcados; begin
  if codigo is not null then
    if (public.tm_marcado_convite(codigo)->>'id')::uuid is distinct from marcado then raise exception 'sem_marcado'; end if;
    select * into m from turma.marcados x where x.id = marcado for update;
  else
    perform 1 from turma.marcados x where x.id = marcado for update;
    m := turma.vejo_marcado(marcado, v);
  end if;
  if m.largada < now() - interval '15 minutes' then raise exception 'atrasado'; end if;
  if vai and (select count(*) from turma.marcado_pessoas p where p.marcado = m.id and p.vai and p.pessoa <> v) >= 50 then raise exception 'marcado_cheio'; end if;
  insert into turma.marcado_pessoas as p (marcado, pessoa, vai, esporte) values (m.id, v, coalesce(tm_marcado_ir.vai, false), tm_marcado_ir.esporte)
    on conflict on constraint marcado_pessoas_pkey do update set vai = excluded.vai, esporte = case when p.pronto is null then excluded.esporte else p.esporte end;
end $$;
-- Da largada à chegada: grava o meu andamento e devolve, na mesma chamada, só os números de cada pessoa.
-- Entra quem disse que vai, de 20 minutos antes a 15 minutos depois da largada. A chegada vale uma vez só.
create or replace function public.tm_marcado_vivo(marcado uuid, metros int, segundos int, chegou int, saiu boolean) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); m turma.marcados := turma.vejo_marcado(marcado, v); p turma.marcado_pessoas; begin
  select * into p from turma.marcado_pessoas x where x.marcado = m.id and x.pessoa = v for update;
  if p.vai is not true then raise exception 'sem_marcado'; end if;
  if p.pronto is null and (now() < m.largada - interval '20 minutes' or now() > m.largada + interval '15 minutes') then raise exception 'atrasado'; end if;
  if now() < m.largada + interval '8 hours' then
    update turma.marcado_pessoas x set pronto = coalesce(x.pronto, now()), atual = now(), saiu = coalesce(tm_marcado_vivo.saiu, false),
        metros = case when now() >= m.largada - interval '5 seconds' and tm_marcado_vivo.metros between 0 and 400000 then tm_marcado_vivo.metros else x.metros end,
        segundos = case when now() >= m.largada - interval '5 seconds' and tm_marcado_vivo.segundos between 0 and 86400 then tm_marcado_vivo.segundos else x.segundos end,
        chegou = coalesce(x.chegou, case when tm_marcado_vivo.metros >= m.metros and tm_marcado_vivo.chegou between m.metros / 20 and 86400 then tm_marcado_vivo.chegou end)
      where x.marcado = m.id and x.pessoa = v;
  end if;
  return jsonb_build_object('agora', clock_timestamp(), 'pessoas', (select jsonb_agg(jsonb_build_object('id', x.pessoa, 'metros', x.metros, 'segundos', x.segundos, 'chegou', x.chegou, 'saiu', x.saiu, 'msg', x.msg, 'em', x.em,
      'vivo', not x.saiu and x.atual > now() - interval '90 seconds', 'idade', extract(epoch from now() - x.atual)::int))
    from turma.marcado_pessoas x where x.marcado = m.id and x.pronto is not null and x.pessoa <> v and not turma.bloqueado(v, x.pessoa)));
end $$;
create or replace function public.tm_marcado_mensagem(marcado uuid, msg int) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); m turma.marcados := turma.vejo_marcado(marcado, v); begin
  if msg is null or msg not between 0 and 7 then raise exception 'msg'; end if;
  if exists (select 1 from turma.marcado_pessoas x where x.marcado = m.id and x.pessoa = v and x.em > now() - interval '15 seconds') then raise exception 'espera'; end if;
  update turma.marcado_pessoas x set msg = tm_marcado_mensagem.msg, em = now() where x.marcado = m.id and x.pessoa = v and x.pronto is not null;
  if not found then raise exception 'sem_marcado'; end if;
end $$;
-- Quem marcou cancela para todos; os outros só saem da lista.
create or replace function public.tm_marcado_sair(marcado uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  perform turma.apura(v);
  delete from turma.marcados m where m.id = marcado and m.dono = v;
  if not found then delete from turma.marcado_pessoas p where p.marcado = tm_marcado_sair.marcado and p.pessoa = v; end if;
end $$;

-- ---------- liga: níveis por tempo, pontos, temporada e ranking (Ciclos 572 e 573) ----------
-- Pelotões: 0 Branco, 1 Verde, 2 Azul, 3 Sub-elite, 4 ELITE. Dentro deles, divisões 3, 2 e 1; a ELITE não tem divisões (0) e soma pontos sem limite.
-- Valem os treinos marcados, os duelos de melhor tempo e os de evolução. Os pontos mudam a divisão; só o tempo muda o pelotão.
-- Tempo da faixa, em segundos por km nos 5 km, para entrar em cada pelotão. São os números a ajustar quando houver gente treinando: mudar só aqui.
create or replace function turma.cortes(faixa text, esporte text) returns int[] language sql immutable set search_path = '' as $$
  select case faixa when 'm' then case esporte
      when 'run' then array[420,360,300,240] when 'walk' then array[690,600,540,480] when 'ride' then array[200,157,129,106] when 'wheel' then array[420,330,240,170] else array[240,180,135,105] end
    else case esporte
      when 'run' then array[465,400,335,270] when 'walk' then array[720,630,565,505] when 'ride' then array[225,176,144,120] when 'wheel' then array[470,370,270,190] else array[270,200,150,118] end end $$;
create or replace function turma.pelotao(faixa text, esporte text, ritmo numeric) returns int language sql immutable set search_path = '' as $$
  select count(*)::int from unnest(turma.cortes(faixa, esporte)) c where ritmo <= c $$;
-- Tempo em qualquer distância, levado para os 5 km (fórmula de Riegel), em segundos por km
create or replace function turma.ritmo5(metros int, segundos int) returns numeric language sql immutable set search_path = '' as $$
  select round((segundos * power(5000.0 / metros, 1.06) / 5)::numeric, 1) $$;
create or replace function turma.semana() returns date language sql stable set search_path = '' as $$
  select date_trunc('week', now() at time zone 'America/Sao_Paulo')::date $$;
-- A primeira temporada fica aberta até o responsável pelo app mandar encerrar: select turma.encerra('2027-06-06');
-- O aviso aparece no app nas duas últimas semanas. Da segunda em diante, cada uma dura 8 semanas.
create or replace function turma.encerra(dia date) returns timestamptz language plpgsql set search_path = '' as $$
declare f timestamptz := (dia + 1)::timestamp at time zone 'America/Sao_Paulo'; begin
  if f < now() + interval '14 days' then raise exception 'avise as pessoas com pelo menos 14 dias'; end if;
  update turma.temporadas t set fim = f where t.n = (select max(n) from turma.temporadas);
  return f;
end $$;
-- Vira a temporada quando ela acaba: guarda como cada pessoa terminou e desce todo mundo uma divisão, no mesmo pelotão.
create or replace function turma.vira() returns turma.temporadas language plpgsql set search_path = '' as $$
declare t turma.temporadas; begin
  loop
    select * into t from turma.temporadas x order by x.n desc limit 1;
    exit when t.fim is null or now() < t.fim;
    insert into turma.temporadas(n, nome, inicio, fim) values (t.n + 1, 'Temporada ' || (t.n + 1), t.fim, t.fim + interval '56 days');
    insert into turma.liga_fins(pessoa, esporte, temporada, pelotao, divisao, pontos, disputas, vitorias, melhoras)
      select l.pessoa, l.esporte, t.n, l.pelotao, l.divisao, l.pontos, l.disputas, l.vitorias, l.melhoras from turma.liga l where l.pelotao is not null and l.disputas > 0 on conflict do nothing;
    update turma.liga l set divisao = case when l.pelotao = 4 then 0 else least(3, l.divisao + 1) end, pontos = 0, disputas = 0, vitorias = 0, melhoras = 0, prova = false, tentativas = 0 where l.pelotao is not null;
  end loop;
  return t;
end $$;
-- Lança um resultado. vit: 1 venceu, 0 empatou, -1 perdeu, nulo não houve adversário. peso: diferença de pelotão do adversário (positivo: ele está acima).
create or replace function turma.lanca(p uuid, e text, orig text, r uuid, ritmo numeric, vit int, peso int, melhora boolean, com uuid, dist int) returns void language plpgsql set search_path = '' as $$
declare l turma.liga; fx text; normal numeric; d int := 0; conta boolean; ev text; g int; c int[]; m numeric; begin
  if exists (select 1 from turma.liga_resultados x where x.pessoa = p and x.origem = orig and x.ref = r) then return; end if;
  select faixa into fx from turma.liga_pessoas where pessoa = p;
  insert into turma.liga(pessoa, esporte) values (p, e) on conflict do nothing;
  select * into l from turma.liga x where x.pessoa = p and x.esporte = e for update;
  c := turma.cortes(fx, e);
  -- o normal da pessoa: média dos 5 últimos resultados dela com tempo, nesta atividade
  select avg(z.ritmo) into normal from (select x.ritmo from turma.liga_resultados x where x.pessoa = p and x.esporte = e and x.ritmo is not null order by x.em desc limit 5) z;
  if ritmo is not null and normal is not null then g := round((normal - ritmo) * 5 * power(dist / 5000.0, 1.06)); melhora := g >= 1; end if;
  conta := not l.pausa and (select count(*) from turma.liga_resultados x where x.pessoa = p and x.conta and (x.em at time zone 'America/Sao_Paulo')::date >= turma.semana()) < 3;
  if l.pausa then ev := 'pausa';
  elsif not conta then ev := 'semana';
  elsif l.pelotao is null then
    if ritmo is null then conta := false; ev := 'semtempo';
    else
      select avg(z.ritmo), count(*) into m, d from (select ritmo union all (select x.ritmo from turma.liga_resultados x where x.pessoa = p and x.esporte = e and x.conta and x.ritmo is not null order by x.em desc limit 2)) z;
      ev := 'classifica';
      if d >= 3 then
        l.pelotao := turma.pelotao(fx, e, m); l.pontos := 0; ev := 'entrou';
        -- onde a pessoa está dentro da faixa: em cima, no meio ou embaixo
        l.divisao := case when l.pelotao = 4 then 0 when l.pelotao = 0 then 3 else 3 - least(2, floor(3 * (c[l.pelotao] - m) / (c[l.pelotao] - c[l.pelotao + 1]))::int) end;
      end if;
      d := 0;
    end if;
  else
    -- vencer quem está em um pelotão abaixo vale menos, e perder para quem está acima não tira pontos
    d := case when vit = 1 then case when peso < 0 then 10 else 25 end when vit = -1 and peso <= 0 then -10 else 0 end + case when melhora then 15 else 0 end;
    l.pontos := greatest(0, l.pontos + d);
    if orig = 'm' and l.prova and dist >= 5000 and ritmo <= c[l.pelotao + 1] then ev := 'passou';
    elsif l.pelotao < 4 and l.pontos >= 100 then
      if l.divisao > 1 then l.divisao := l.divisao - 1; l.pontos := l.pontos - 100; ev := 'divisao';
      else l.pontos := 100; if not l.prova then l.prova := true; l.tentativas := 3; ev := 'prova'; end if; end if;
    end if;
    if ritmo is not null and l.pelotao > 0 and ev is distinct from 'passou' then
      if turma.pelotao(fx, e, ritmo) < l.pelotao then
        l.abaixo := l.abaixo + 1;
        if l.abaixo >= 3 then l.pelotao := l.pelotao - 1; l.divisao := 1; l.pontos := 50; l.abaixo := 0; l.prova := false; l.tentativas := 0; ev := 'desceu';
        elsif l.abaixo = 2 and ev is null then ev := 'aviso'; end if;
      else l.abaixo := 0; end if;
    end if;
    if ev = 'passou' then l.pelotao := l.pelotao + 1; l.divisao := case when l.pelotao = 4 then 0 else 3 end; l.pontos := 0; l.abaixo := 0; l.prova := false; l.tentativas := 0; end if;
  end if;
  update turma.liga x set pelotao = l.pelotao, divisao = l.divisao, pontos = l.pontos, abaixo = l.abaixo, prova = l.prova, tentativas = l.tentativas,
      disputas = x.disputas + conta::int, vitorias = x.vitorias + (conta and vit is not distinct from 1)::int, melhoras = x.melhoras + (conta and coalesce(melhora, false))::int
    where x.pessoa = p and x.esporte = e;
  insert into turma.liga_resultados(pessoa, esporte, origem, ref, ritmo, metros, vitoria, com, delta, melhora, ganho, conta, evento, pelotao, divisao, pontos)
    values (p, e, orig, r, ritmo, dist, vit, com, case when conta then d else 0 end, coalesce(melhora, false), g, conta, ev, l.pelotao, l.divisao, l.pontos);
end $$;
create or replace function turma.pel(p uuid, e text) returns int language sql stable set search_path = '' as $$ select l.pelotao from turma.liga l where l.pessoa = p and l.esporte = e $$;
-- Um duelo terminado, para as pessoas que estão na liga. Só vale com resultado dos dois lados.
create or replace function turma.apura_duelo(d turma.duelos) returns void language plpgsql set search_path = '' as $$
declare va int := turma.placar(d, d.a); vb int := turma.placar(d, d.b); s int; pa int; pb int; begin
  if d.apurado or d.tipo not in ('tempo', 'evol') or d.b is null or not turma.fechado(d) then return; end if;
  update turma.duelos x set apurado = true where x.id = d.id;
  if va is null or vb is null then return; end if;
  s := case d.tipo when 'tempo' then sign(vb - va) else sign(va - vb) end; pa := turma.pel(d.a, d.esporte); pb := turma.pel(d.b, d.esporte);
  if exists (select 1 from turma.liga_pessoas l where l.pessoa = d.a and l.desde <= d.inicio) then
    perform turma.lanca(d.a, d.esporte, 'd', d.id, case d.tipo when 'tempo' then turma.ritmo5(d.metros, va) end, s, case d.tipo when 'tempo' then coalesce(pb, pa, 0) - coalesce(pa, 0) else 0 end, d.tipo = 'evol' and va > 0, d.b, d.metros); end if;
  if exists (select 1 from turma.liga_pessoas l where l.pessoa = d.b and l.desde <= d.inicio) then
    perform turma.lanca(d.b, d.esporte, 'd', d.id, case d.tipo when 'tempo' then turma.ritmo5(d.metros, vb) end, -s, case d.tipo when 'tempo' then coalesce(pa, pb, 0) - coalesce(pb, 0) else 0 end, d.tipo = 'evol' and vb > 0, d.a, d.metros); end if;
end $$;
-- Um treino marcado terminado. Vence quem chega primeiro no seu pelotão e atividade; ninguém perde pontos em treino de grupo.
create or replace function turma.apura_marcado(m turma.marcados) returns void language plpgsql set search_path = '' as $$
declare r record; begin
  if m.apurado or not turma.marcado_fim(m) then return; end if;
  update turma.marcados x set apurado = true where x.id = m.id;
  for r in select z.*, count(*) over (partition by z.esporte, z.pel) n, rank() over (partition by z.esporte, z.pel order by z.chegou) k from (
      select p.pessoa, p.esporte, p.chegou, turma.pel(p.pessoa, p.esporte) pel from turma.marcado_pessoas p join turma.liga_pessoas l on l.pessoa = p.pessoa and l.desde <= m.largada
      where p.marcado = m.id and p.chegou is not null) z order by z.pessoa loop
    perform turma.lanca(r.pessoa, r.esporte, 'm', m.id, turma.ritmo5(m.metros, r.chegou), case when r.pel is not null and r.n > 1 and r.k = 1 then 1 end, 0, null, null, m.metros);
  end loop;
end $$;
-- Tudo o que terminou e ainda não foi contado, das pessoas que estão com "v". Uma apuração de cada vez.
create or replace function turma.apura(v uuid) returns turma.temporadas language plpgsql set search_path = '' as $$
declare t turma.temporadas; x record; d turma.duelos; m turma.marcados; begin
  perform pg_advisory_xact_lock(572);
  t := turma.vira();
  for x in select * from (
      select e.id, e.fim quando, true du from turma.duelos e where v in (e.a, e.b) and not e.apurado and e.tipo in ('tempo', 'evol') and turma.fechado(e)
      union all select k.id, k.largada, false from turma.marcados k where not k.apurado and exists (select 1 from turma.marcado_pessoas p where p.marcado = k.id and p.pessoa = v) and turma.marcado_fim(k)) z order by z.quando, z.id loop
    if x.du then select * into d from turma.duelos e where e.id = x.id for update; if found then perform turma.apura_duelo(d); end if;
    else select * into m from turma.marcados e where e.id = x.id for update; if found then perform turma.apura_marcado(m); end if; end if;
  end loop;
  delete from turma.liga_resultados z where z.pessoa = v and z.em < now() - interval '1 year';
  return t;
end $$;
create or replace function turma.score(l turma.liga) returns int language sql immutable set search_path = '' as $$ select l.pelotao * 1000 + case when l.pelotao = 4 then 0 else (3 - l.divisao) * 100 end + l.pontos $$;
create or replace function public.tm_liga_entrar(faixa text, cidade text, aparece boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  if tm_liga_entrar.faixa is null or tm_liga_entrar.faixa not in ('f', 'm') then raise exception 'faixa'; end if;
  insert into turma.liga_pessoas as l (pessoa, faixa, cidade, aparece) values (v, tm_liga_entrar.faixa, nullif(turma.limpo(tm_liga_entrar.cidade, 60), ''), coalesce(tm_liga_entrar.aparece, false))
    on conflict (pessoa) do update set faixa = excluded.faixa, cidade = excluded.cidade, aparece = excluded.aparece;
end $$;
-- Tudo da minha liga em uma chamada. Nulo: a pessoa não participa.
create or replace function public.tm_liga() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); t turma.temporadas; q turma.liga_pessoas; begin
  t := turma.apura(v);
  select * into q from turma.liga_pessoas l where l.pessoa = v;
  if q.pessoa is null then return null; end if;
  return jsonb_build_object('faixa', q.faixa, 'cidade', q.cidade, 'aparece', q.aparece,
    'temporada', jsonb_build_object('n', t.n, 'nome', t.nome, 'inicio', t.inicio, 'fim', case when t.n > 1 or t.fim < now() + interval '15 days' then t.fim end),
    'semana', (select count(*) from turma.liga_resultados x where x.pessoa = v and x.conta and (x.em at time zone 'America/Sao_Paulo')::date >= turma.semana()),
    'cortes', (select jsonb_object_agg(e, turma.cortes(q.faixa, e)) from unnest(array['run','walk','ride','wheel','hand']) e),
    'niveis', coalesce((select jsonb_agg(jsonb_build_object('esporte', l.esporte, 'pelotao', l.pelotao, 'divisao', l.divisao, 'pontos', l.pontos, 'abaixo', l.abaixo, 'pausa', l.pausa, 'prova', l.prova, 'tentativas', l.tentativas, 'disputas', l.disputas, 'vitorias', l.vitorias, 'melhoras', l.melhoras) order by l.disputas desc, l.esporte) from turma.liga l where l.pessoa = v), '[]'::jsonb),
    'feitos', coalesce((select jsonb_agg(jsonb_build_object('id', x.id, 'esporte', x.esporte, 'origem', x.origem, 'ritmo', x.ritmo, 'metros', x.metros, 'vitoria', x.vitoria, 'delta', x.delta, 'melhora', x.melhora, 'ganho', x.ganho, 'conta', x.conta, 'evento', x.evento, 'pelotao', x.pelotao, 'divisao', x.divisao, 'pontos', x.pontos, 'em', x.em,
        'com', (select p.apelido from turma.pessoas p where p.id = x.com and not turma.bloqueado(v, p.id))) order by x.em desc, x.id) from (select * from turma.liga_resultados r where r.pessoa = v order by r.em desc, r.id limit 15) x), '[]'::jsonb),
    'fins', coalesce((select jsonb_agg(jsonb_build_object('temporada', f.temporada, 'nome', s.nome, 'esporte', f.esporte, 'pelotao', f.pelotao, 'divisao', f.divisao, 'pontos', f.pontos, 'disputas', f.disputas, 'vitorias', f.vitorias, 'melhoras', f.melhoras) order by f.temporada desc, f.disputas desc) from turma.liga_fins f join turma.temporadas s on s.n = f.temporada where f.pessoa = v), '[]'::jsonb),
    'gente', turma.gente_liga(v));
end $$;
-- Quem está nos meus grupos e na liga, por atividade. O rival é a pessoa mais próxima em pontos, no máximo a um pelotão de distância; a semana desempata.
create or replace function turma.gente_liga(v uuid) returns jsonb language sql stable set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', z.pessoa, 'apelido', p.apelido, 'avatar', p.avatar, 'esporte', z.esporte, 'rival', z.k = 1 and z.longe <= 1000) || turma.placa(z.pessoa, z.esporte) order by z.esporte, z.k), '[]'::jsonb)
  from (select l.pessoa, l.esporte, abs(turma.score(l) - turma.score(eu)) longe, row_number() over (partition by l.esporte order by abs(turma.score(l) - turma.score(eu)) / 25, md5(l.pessoa::text || turma.semana()::text)) k
    from turma.liga l join turma.liga eu on eu.pessoa = v and eu.esporte = l.esporte and eu.pelotao is not null
    where l.pessoa <> v and l.pelotao is not null and not turma.bloqueado(v, l.pessoa)
      and exists (select 1 from turma.membros a join turma.membros b on b.grupo = a.grupo where a.pessoa = v and b.pessoa = l.pessoa)) z join turma.pessoas p on p.id = z.pessoa where z.k <= 20 $$;
create or replace function public.tm_liga_ranking(esporte text, onde text, grupo uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); c text; begin
  perform turma.apura(v);
  if onde = 'turma' then perform turma.no_grupo(tm_liga_ranking.grupo, v); elsif onde is null or onde not in ('cidade', 'brasil') then raise exception 'onde'; end if;
  select lower(l.cidade) into c from turma.liga_pessoas l where l.pessoa = v;
  return coalesce((select jsonb_agg(jsonb_build_object('pos', z.pos, 'id', z.pessoa, 'eu', z.pessoa = v, 'apelido', p.apelido, 'avatar', p.avatar) || turma.placa(z.pessoa, z.esporte) order by z.pos, z.pessoa = v desc, p.apelido)
    from (select l.pessoa, l.esporte, rank() over (order by turma.score(l) desc) pos from turma.liga l join turma.liga_pessoas q on q.pessoa = l.pessoa
      where l.esporte = tm_liga_ranking.esporte and l.pelotao is not null and not turma.bloqueado(v, l.pessoa) and case onde
        when 'turma' then exists (select 1 from turma.membros b where b.grupo = tm_liga_ranking.grupo and b.pessoa = l.pessoa)
        when 'cidade' then c is not null and lower(q.cidade) = c and (q.aparece or l.pessoa = v) else q.aparece or l.pessoa = v end) z
    join turma.pessoas p on p.id = z.pessoa where z.pos <= 50 or z.pessoa = v), '[]'::jsonb);
end $$;
create or replace function public.tm_liga_pausa(esporte text, sim boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  -- o que terminou antes da pausa ainda conta
  perform turma.apura(v);
  update turma.liga l set pausa = coalesce(sim, false), abaixo = case when sim then l.abaixo else 0 end where l.pessoa = v and l.esporte = tm_liga_pausa.esporte;
end $$;
-- Prova de subida: 5 km no ritmo do pelotão seguinte. ref evita contar duas vezes quando a internet falha.
create or replace function public.tm_liga_prova(esporte text, segundos int, ref uuid) returns text
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); l turma.liga; fx text; c int[]; r numeric; ev text; begin
  perform turma.apura(v);
  select x.evento into ev from turma.liga_resultados x where x.pessoa = v and x.origem = 'p' and x.ref = tm_liga_prova.ref;
  if ev is not null then return ev; end if;
  select * into l from turma.liga x where x.pessoa = v and x.esporte = tm_liga_prova.esporte for update;
  if l.prova is not true or l.pausa then raise exception 'sem_prova'; end if;
  if tm_liga_prova.ref is null or segundos is null or segundos not between 200 and 86400 then raise exception 'tempo'; end if;
  select faixa into fx from turma.liga_pessoas where pessoa = v; c := turma.cortes(fx, l.esporte); r := round(segundos / 5.0, 1);
  if r <= c[l.pelotao + 1] then l.pelotao := l.pelotao + 1; l.divisao := case when l.pelotao = 4 then 0 else 3 end; l.pontos := 0; l.abaixo := 0; l.prova := false; l.tentativas := 0; ev := 'passou';
  else l.tentativas := l.tentativas - 1; ev := 'tentou'; if l.tentativas <= 0 then l.prova := false; l.tentativas := 0; l.pontos := 70; ev := 'naopassou'; end if; end if;
  update turma.liga x set pelotao = l.pelotao, divisao = l.divisao, pontos = l.pontos, abaixo = l.abaixo, prova = l.prova, tentativas = l.tentativas where x.pessoa = v and x.esporte = l.esporte;
  insert into turma.liga_resultados(pessoa, esporte, origem, ref, ritmo, metros, delta, melhora, conta, evento, pelotao, divisao, pontos)
    values (v, l.esporte, 'p', tm_liga_prova.ref, r, 5000, 0, false, false, ev, l.pelotao, l.divisao, l.pontos);
  return ev;
end $$;
-- Desafia direto alguém do mesmo grupo, sem código: a pessoa aceita ou não.
create or replace function public.tm_liga_desafiar(pessoa uuid, esporte text, tipo text, metros int, prazo int) returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  perform 1 from turma.pessoas where id = v for update;
  if tipo is null or tipo not in ('tempo', 'evol') then raise exception 'tipo'; end if;
  if turma.bloqueado(v, tm_liga_desafiar.pessoa) or not exists (select 1 from turma.membros a join turma.membros b on b.grupo = a.grupo where a.pessoa = v and b.pessoa = tm_liga_desafiar.pessoa and b.pessoa <> v) then raise exception 'sem_permissao'; end if;
  if turma.duelos_abertos(v) >= 3 then raise exception 'limite_duelos'; end if;
  if exists (select 1 from turma.duelos x where x.b is null and x.criado > now() - interval '7 days' and ((x.a = v and x.para = tm_liga_desafiar.pessoa) or (x.a = tm_liga_desafiar.pessoa and x.para = v))) then raise exception 'ja_chamou'; end if;
  insert into turma.duelos(codigo, a, para, tipo, esporte, metros, prazo) values (turma.sorteia(8), v, tm_liga_desafiar.pessoa, tm_liga_desafiar.tipo, tm_liga_desafiar.esporte, tm_liga_desafiar.metros, tm_liga_desafiar.prazo);
end $$;
-- Sai da liga: apaga nível, pontos, resultados e prêmios. A Turma continua.
create or replace function public.tm_liga_sair() returns void
language plpgsql security definer set search_path = '' as $$
declare v uuid := turma.eu(); begin
  delete from turma.liga where pessoa = v; delete from turma.liga_resultados where pessoa = v; delete from turma.liga_fins where pessoa = v; delete from turma.liga_pessoas where pessoa = v;
end $$;

-- ---------- mensagens para o responsável pelo app ----------
-- No máximo 300 por dia, somando todo mundo, para ninguém encher o banco. Somem depois de 1 ano, conforme o uso.
create or replace function public.tm_mensagem(ref uuid, tipo text, texto text, contato text default '', aparelho text default '') returns void
language plpgsql security definer set search_path = '' as $$
declare t text := left(btrim(regexp_replace(coalesce(texto, ''), '[\u0001-\u0009\u000b-\u001f\u007f]+', ' ', 'g'), E' \n'), 1500); begin
  if ref is null or tipo is null or tipo not in ('problema','ideia','duvida') then raise exception 'tipo'; end if;
  if t = '' then raise exception 'vazia'; end if;
  delete from turma.mensagens m where m.criado < now() - interval '1 year';
  if exists (select 1 from turma.mensagens m where m.ref = tm_mensagem.ref) then return; end if;
  if (select count(*) from turma.mensagens m where m.criado > now() - interval '1 day') >= 300 then raise exception 'limite_dia'; end if;
  insert into turma.mensagens(ref, tipo, texto, contato, aparelho)
    values (tm_mensagem.ref, tm_mensagem.tipo, t, turma.limpo(contato, 80), turma.limpo(aparelho, 300)) on conflict do nothing;
end $$;

-- ---------- ao vivo na prova (Ciclo 670) ----------
-- Quem corre manda, quem tem o link vê. O conteúdo chega cifrado e a chave fica só no link: nem o banco nem a MR conseguem ler o nome, a prova ou o lugar.
-- Fica só o último envio. Sem conta: não há ligação com a Turma. O endereço e o segredo ficam em sha256.
create table if not exists turma.aovivo(
  ref text primary key,
  segredo text not null,
  base text not null check (char_length(base) between 40 and 20000), -- nome, prova e percurso, enviados uma vez
  dados text check (char_length(dados) between 40 and 2000), -- último envio, com as parciais
  em timestamptz,
  fim boolean not null default false,
  vence timestamptz not null);
create index if not exists aovivo_vence on turma.aovivo(vence);
-- Torcida e palpites de quem acompanha: nome e mensagem também cifrados com a chave do link. Somem junto com ele.
create table if not exists turma.aovivo_torcida(
  id bigint generated always as identity primary key,
  link text not null references turma.aovivo(ref) on delete cascade,
  palpite boolean not null,
  dados text not null check (char_length(dados) between 40 and 200),
  entregue boolean not null default false,
  criado timestamptz not null default now());
create index if not exists aovivo_torcida_link on turma.aovivo_torcida(link, palpite, id);

create or replace function turma.cifra(t text) returns text language sql immutable set search_path = '' as $$
  select encode(sha256(convert_to(t, 'UTF8')), 'hex') $$;

create or replace function public.tm_aovivo_abre(ref text, segredo text, base text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if coalesce(tm_aovivo_abre.ref, '') !~ '^[A-Za-z0-9_-]{22}$' or coalesce(tm_aovivo_abre.segredo, '') !~ '^[A-Za-z0-9_-]{22}$'
    or char_length(coalesce(tm_aovivo_abre.base, '')) not between 40 and 20000 or tm_aovivo_abre.base !~ '^[A-Za-z0-9_-]+$' then raise exception 'formato'; end if;
  delete from turma.aovivo a where a.vence < now();
  if (select count(*) from turma.aovivo) >= 2000 then raise exception 'cheio'; end if;
  insert into turma.aovivo as a (ref, segredo, base, vence) values (turma.cifra(tm_aovivo_abre.ref), turma.cifra(tm_aovivo_abre.segredo), tm_aovivo_abre.base, now() + interval '36 hours')
    on conflict on constraint aovivo_pkey do nothing;
end $$;

-- dados nulo apaga na hora. Sem envio por 3 horas, vence; o aviso de chegada, que não leva o lugar, fica 2 horas.
create or replace function public.tm_aovivo_manda(ref text, segredo text, dados text, fim boolean default false) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare r text := turma.cifra(tm_aovivo_manda.ref); novas jsonb; begin
  delete from turma.aovivo a where a.vence < now();
  if tm_aovivo_manda.dados is null then
    delete from turma.aovivo a where a.ref = r and a.segredo = turma.cifra(tm_aovivo_manda.segredo);
    return jsonb_build_object('ok', found);
  end if;
  if char_length(tm_aovivo_manda.dados) not between 40 and 2000 or tm_aovivo_manda.dados !~ '^[A-Za-z0-9_-]+$' then raise exception 'formato'; end if;
  update turma.aovivo a set dados = tm_aovivo_manda.dados, em = now(), fim = coalesce(tm_aovivo_manda.fim, false),
      vence = now() + case when tm_aovivo_manda.fim then interval '2 hours' else interval '3 hours' end
    where a.ref = r and a.segredo = turma.cifra(tm_aovivo_manda.segredo) and not a.fim;
  if not found then return jsonb_build_object('ok', false); end if;
  -- as mensagens da torcida que quem corre ainda não ouviu, uma vez só
  with n as (update turma.aovivo_torcida t set entregue = true where t.link = r and not t.palpite and not t.entregue returning t.id, t.dados)
    select jsonb_agg(n.dados order by n.id) into novas from (select * from n order by n.id desc limit 10) n;
  return jsonb_build_object('ok', true, 'torcida', coalesce(novas, '[]'));
end $$;

create or replace function public.tm_aovivo_torce(ref text, palpite boolean, dados text) returns void
language plpgsql security definer set search_path = '' as $$
declare r text := turma.cifra(tm_aovivo_torce.ref); begin
  if tm_aovivo_torce.palpite is null or char_length(coalesce(tm_aovivo_torce.dados, '')) not between 40 and 200 or tm_aovivo_torce.dados !~ '^[A-Za-z0-9_-]+$' then raise exception 'formato'; end if;
  -- um pedido de cada vez por link: os limites valem mesmo com muita gente junto
  perform 1 from turma.aovivo a where a.ref = r and a.vence > now() and not a.fim for update;
  if not found then raise exception 'terminou'; end if;
  if (select count(*) from turma.aovivo_torcida t where t.link = r and t.palpite = tm_aovivo_torce.palpite) >= (case when tm_aovivo_torce.palpite then 50 else 500 end) then raise exception 'cheio'; end if;
  if (select count(*) from turma.aovivo_torcida t where t.link = r and t.criado > now() - interval '10 seconds') >= 10 then raise exception 'espera'; end if;
  insert into turma.aovivo_torcida(link, palpite, dados) values (r, tm_aovivo_torce.palpite, tm_aovivo_torce.dados);
end $$;

create or replace function public.tm_aovivo_ve(ref text, tudo boolean default false) returns jsonb
language sql security definer set search_path = '' as $$
  select jsonb_build_object('dados', a.dados, 'idade', floor(extract(epoch from now() - a.em)), 'fim', a.fim,
      'torcida', (select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'dados', t.dados) order by t.id desc), '[]') from (select x.id, x.dados from turma.aovivo_torcida x where x.link = a.ref and not x.palpite order by x.id desc limit 8) t),
      'np', (select count(*) from turma.aovivo_torcida t where t.link = a.ref and t.palpite))
    || case when tudo then jsonb_build_object('base', a.base) else '{}' end
    || case when tudo or a.fim then jsonb_build_object('palpites', (select coalesce(jsonb_agg(t.dados order by t.id), '[]') from turma.aovivo_torcida t where t.link = a.ref and t.palpite)) else '{}' end
  from turma.aovivo a where a.ref = turma.cifra(tm_aovivo_ve.ref) and a.vence > now() $$;

-- ---------- quem pode chamar ----------
revoke all on all tables in schema turma from public, anon, authenticated;
revoke all on all functions in schema turma from public, anon, authenticated;
do $$ declare f record; begin
  for f in select p.oid::regprocedure as nome from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.proname like 'tm\_%' loop
    execute format('revoke all on function %s from public, anon', f.nome);
    execute format('grant execute on function %s to authenticated', f.nome);
  end loop;
end $$;
-- "Problema ou sugestão", aberta a quem não tem conta: só grava, nunca lê
grant execute on function public.tm_mensagem(uuid, text, text, text, text) to anon;
-- ao vivo na prova: também sem conta. Só devolve texto cifrado, e só a quem já tem o endereço
grant execute on function public.tm_aovivo_abre(text, text, text), public.tm_aovivo_manda(text, text, text, boolean), public.tm_aovivo_torce(text, boolean, text), public.tm_aovivo_ve(text, boolean) to anon;
notify pgrst, 'reload schema';
