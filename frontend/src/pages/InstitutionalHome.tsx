import { useEffect, type MouseEvent } from "react";
import { useAccount } from "../features/auth/Account";

export function InstitutionalHome() {
  const account = useAccount();
  const busy = account.status === "loading" || account.pending;
  const entryHref = account.status === "authenticated" ? "#/app" : "#/login";
  function enter(event: MouseEvent<HTMLAnchorElement>) {
    if (busy) { event.preventDefault(); return; }
    if (account.status === "anonymous" && !account.error && account.signIn) {
      event.preventDefault();
      account.signIn();
    }
  }

  useEffect(() => {
    document.title = "ThinkNew Financial — O seu património, finalmente com memória.";
  }, []);

  return <div className="institutional">
    <header className="institutional-header">
      <div className="institutional-shell institutional-nav">
        <a className="tn-brand" href="#inicio" aria-label="ThinkNew Financial">
          <img src={`${import.meta.env.BASE_URL}tni_insignia.svg`} alt="" />
          <span>thinkNew<small>FINANCIAL</small></span>
        </a>
        <nav className="institutional-links" aria-label="Navegação principal">
          <a href="#solucao">A solução</a>
          <a href="#funcionalidades">Funcionalidades</a>
          <a href="#seguranca">Visão</a>
          <a href="#apoio">Apoio</a>
        </nav>
        <a className="institutional-nav-cta" href={entryHref} onClick={enter} aria-disabled={busy || undefined}>{account.status === "authenticated" ? "Abrir plataforma" : "Entrar"}</a>
      </div>
    </header>

    <main id="inicio">
      <section className="institutional-hero">
        <div className="institutional-shell institutional-hero-grid">
          <div>
            <div className="institutional-eyebrow">Global Wealth Management Platform</div>
            <h1>O seu património, finalmente com memória.</h1>
            <p className="institutional-copy">A ThinkNew Financial está a desenvolver uma plataforma para organizar informação financeira dispersa, preservar o histórico e apoiar decisões. Esta versão DEV contém apenas dados fictícios.</p>
            <div className="institutional-actions">
              <a className="tn-button tn-primary" href={entryHref} onClick={enter} aria-disabled={busy || undefined}>Conhecer a plataforma</a>
              <a className="tn-button tn-secondary" href="#funcionalidades">Ver como funciona</a>
            </div>
            {busy && <p role="status">A preparar o acesso seguro…</p>}
            {account.error && <p role="alert">Não foi possível iniciar sessão. <a href="#/login">Tentar novamente</a>.</p>}
            <div className="institutional-trust"><span>Construído pela <b>thinkNew</b></span><span>•</span><span>Portugal first</span></div>
          </div>
          <div className="institutional-terminal" aria-label="Pré-visualização da plataforma">
            <div className="institutional-terminal-bar"><span className="tn-dot"></span><span className="tn-dot"></span><span className="tn-dot"></span><span>thinknew-financial / overview</span></div>
            <div className="institutional-terminal-body">
              <span className="tn-dash-label">Demonstração · dados fictícios</span><span className="tn-dash-label">Património acompanhado</span>
              <strong className="tn-dash-number">€ 48.620,34</strong>
              <span className="tn-dash-change">+6,24% este ano</span>
              <div className="tn-chart"></div>
              <div className="tn-dash-grid">
                <div><span>Carteiras</span><b>3</b></div>
                <div><span>Dividendos</span><b>€ 842,16</b></div>
                <div><span>Eventos</span><b>126</b></div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="institutional-section" id="solucao">
        <div className="institutional-shell">
          <div className="institutional-section-head">
            <div className="institutional-eyebrow">Visão do produto · funcionalidades em desenvolvimento</div>
            <h2>Menos folhas soltas. Mais controlo.</h2>
            <p>Uma base preparada para acompanhar carteiras, património e decisões com clareza, memória e continuidade.</p>
          </div>
          <div className="institutional-features" id="funcionalidades">
            {[
              ["↗", "Ledger auditável", "Os factos financeiros ficam organizados numa cadeia com origem, histórico e contexto preservados."],
              ["F", "FIFO e fiscalidade", "Custos, lotes e mais-valias explicados de forma transparente e verificável."],
              ["↔", "Reconciliação", "Detete duplicados, omissões e divergências antes de confiar num relatório."],
              ["€", "Dividendos e retenções", "Rendimentos e impostos acompanhados a partir dos movimentos que realmente aconteceram."],
              ["▣", "Portugal first", "Uma base preparada para o contexto português, sem fechar a porta à expansão global."],
              ["✓", "Factos separados de análise", "O sistema distingue o que aconteceu, o que foi calculado e o que pode ser interpretado."]
            ].map(([icon, title, copy]) => <article className="institutional-feature" key={title}><div className="tn-feature-icon">{icon}</div><h3>{title}</h3><p>{copy}</p></article>)}
          </div>
        </div>
      </section>

      <section className="institutional-statement" id="seguranca">
        <div className="institutional-shell institutional-statement-grid">
          <h2>Start small, think big.</h2>
          <div><p>O futuro financeiro começa quando a informação deixa de se perder.</p><a className="tn-button tn-dark" href={entryHref} onClick={enter} aria-disabled={busy || undefined}>Explorar a visão</a></div>
        </div>
      </section>

      <section className="institutional-bottom" id="apoio">
        <div className="institutional-shell institutional-bottom-grid">
          <div><a className="tn-brand" href="#inicio"><img src={`${import.meta.env.BASE_URL}tni_insignia.svg`} alt="" /><span>thinkNew<small>FINANCIAL</small></span></a><p>Gestão financeira com clareza, controlo e continuidade.</p></div>
          <div><h3>Produto</h3><a href="#funcionalidades">Funcionalidades</a><a href="#seguranca">Visão</a><a href={entryHref} onClick={enter} aria-disabled={busy || undefined}>Área reservada</a></div>
          <div><h3>Conhecimento</h3><a href="https://github.com/ajmeireles/thinknew-investments">Documentação do projeto</a><span>Notas de versão e FAQ — em preparação</span></div>
          <div><h3>Contacto</h3><span>Contacto — em preparação</span><span>Demonstrações — em preparação</span></div>
        </div>
      </section>
    </main>
    <footer className="institutional-footer"><div className="institutional-shell"><span>© 2027 ThinkNew Financial — pré-visualização DEV</span><span>Neon Green · #34D59A</span></div></footer>
  </div>;
}
