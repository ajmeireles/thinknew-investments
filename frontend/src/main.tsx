import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";
import { AccountProvider, returningFromAuth, useAccount } from "./features/auth/AccountSession";
import { InstitutionalHome } from "./pages/InstitutionalHome";
import { LoginPage } from "./pages/LoginPage";
import { InvestmentsApp } from "./InvestmentsApp";

type Route = "institutional" | "login" | "app";

function routeFromHash(): Route {
  if (window.location.hash === "#/login") return "login";
  if (window.location.hash === "#/app") return "app";
  return "institutional";
}

function App() {
  const account = useAccount();
  const [route, setRoute] = useState<Route>(() => returningFromAuth ? "app" : routeFromHash());

  useEffect(() => {
    const onHashChange = () => setRoute(routeFromHash());
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  if (route === "institutional") return <InstitutionalHome />;
  if (route === "login") return <LoginPage />;
  if (account.status !== "authenticated" && account.status !== "unconfigured") return <LoginPage />;
  return <InvestmentsApp />;
}

createRoot(document.getElementById("root")!).render(<AccountProvider><App /></AccountProvider>);

