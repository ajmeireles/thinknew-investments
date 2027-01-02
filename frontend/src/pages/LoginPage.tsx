import { useEffect } from "react";
import { useAccount } from "../features/auth/Account";

export function LoginPage() {
  const account = useAccount();

  useEffect(() => {
    document.title = "Iniciar sessão — ThinkNew Financial";
  }, []);

  return <div className="tn-login-page">
    <section className="tn-login-visual">
      <a className="tn-brand" href="#inicio" aria-label="Voltar ao site institucional">
        <img src={`${import.meta.env.BASE_URL}tni_insignia.svg`} alt="" />
        <span>thinkNew<small>FINANCIAL</small></span>
      </a>
      <div className="tn-login-copy">
        <div className="institutional-eyebrow">Global Wealth Management Platform</div>
        <h1>Todas as carteiras, numa só visão.</h1>
        <p>Junta os teus investimentos e acompanha o teu património com clareza, memória e controlo.</p>
      </div>
      <div className="tn-login-note">A tua informação financeira, organizada para o próximo passo.</div>
    </section>
    <section className="tn-login-form-side">
      <div className="tn-login-topline"><a href="#inicio" className="tn-back"><span>‹</span>Início</a><span className="tn-language">◎ PT</span></div>
      <main className="tn-login-form">
        <h2>Bem-vindo de volta</h2>
        <p className="tn-login-intro">Inicia sessão para veres como estão os teus investimentos.</p>
        {account.status === "authenticated" ? <div className="tn-login-ready">
          <p>Já tens sessão iniciada como <strong>{account.email}</strong>.</p>
          <a className="tn-submit" href="#/app">Abrir plataforma</a>
          <button className="tn-create" disabled={account.pending} onClick={account.signOut}>Terminar sessão</button>
        </div> : <>
          {account.status === "loading" && <p role="status">A verificar a sessão…</p>}
          <p className="tn-login-info">O acesso, os métodos de autenticação e a recuperação da palavra-passe são geridos na página segura WorkOS.</p>
          <button className="tn-submit" type="button" disabled={account.pending || account.status === "unconfigured" || account.status === "loading" || account.status === "unsupported" || account.status === "expired"} onClick={account.signIn}>Iniciar sessão</button>
          {account.status === "unsupported" && <><p role="alert">Esta sessão não é suportada.</p><button disabled={account.pending} onClick={account.signOut}>Terminar sessão</button></>}
          {account.status === "expired" && <p role="alert">A sessão expirou. Recarrega a página antes de iniciar sessão.</p>}
          {account.status === "unconfigured" && <p className="tn-login-info">O acesso seguro será ativado quando o ambiente de autenticação DEV for configurado.</p>}
          {account.error && <p className="tn-login-error" role="alert">Não foi possível concluir a operação. Recarrega a página antes de tentar novamente.</p>}
          <p className="tn-create">Novo na ThinkNew Financial? <button type="button" onClick={account.signUp} disabled={account.pending || account.status === "unconfigured" || account.status === "loading" || account.status === "unsupported" || account.status === "expired"}>Criar uma conta</button></p>
        </>}
      </main>
    </section>
  </div>;
}
