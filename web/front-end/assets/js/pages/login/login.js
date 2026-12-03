(() => {
    // o valor do perfil()do back-end: "AACD" ou "Fornecedor"
    const TELAS_POR_PERFIL = {
        "aacd": "usuario-solicitante",
        "fornecedor": "usuario-empresa",
    };

    const formLogin = document.getElementById("form-login");
    const caixaErro = document.getElementById("erro-login");

    // ---------- telas ----------
    function mostrarTela(id) {
        document.querySelectorAll(".tela").forEach((tela) => tela.classList.add("d-none"));
        const alvo = document.getElementById(id);
        if (alvo) alvo.classList.remove("d-none");
        window.scrollTo(0, 0);

        if (id === "perfil" && window.carregarPerfil) window.carregarPerfil();
    }

    // ---------- mensagens de erro ----------
    function mostrarErro(texto) {
        caixaErro.textContent = texto;
        caixaErro.classList.remove("d-none");
    }

    function marcarInvalido(campo, texto) {
        campo.classList.add("is-invalid");
        campo.parentElement.querySelector(".invalid-feedback").textContent = texto;
    }

    function limparErros() {
        formLogin.querySelectorAll(".is-invalid")
            .forEach((campo) => campo.classList.remove("is-invalid"));
        caixaErro.classList.add("d-none");
    }

    // ---------- empresas (rota GET /users, só para o AACD) ----------
    async function carregarEmpresas() {
        const lista = document.getElementById("lista-empresas");
        const vazio = document.getElementById("vazio-empresas");
        const resultado = await listarEmpresas();

        lista.replaceChildren();

        if (!resultado.ok) {
            vazio.textContent = mensagemDeErro(resultado);
            vazio.classList.remove("d-none");
            return;
        }

        const empresas = resultado.corpo.users;
        vazio.textContent = "Nenhuma empresa cadastrada ainda.";
        vazio.classList.toggle("d-none", empresas.length > 0);

        empresas.forEach((empresa) => {
            const item = document.createElement("li");
            item.className = "card hc-card p-3 d-flex flex-row justify-content-between align-items-center";
            item.dataset.empresaId = empresa.id;

            const nome = document.createElement("strong");
            nome.textContent = empresa.nome;

            const local = document.createElement("span");
            local.className = "text-body-secondary";
            local.textContent = [empresa.cidade, empresa.estado].filter(Boolean).join(" - ");

            const botao = criarBotaoImpressoras(empresa);     // vem do realizarSolicitacao.js

            const direita = document.createElement("div");
            direita.className = "d-flex align-items-center gap-3";
            direita.append(local, botao);

            item.append(nome, direita);
            lista.appendChild(item);
        });
    }

    // ---------- entrar na área do perfil ----------
    function abrirAreaDoUsuario() {
        const usuario = Sessao.usuario();
        const tela = usuario ? TELAS_POR_PERFIL[String(usuario.role).toLowerCase()] : null;

        if (!tela) {
            sair();
            return;
        }

        mostrarTela(tela);
        if (tela === "usuario-solicitante") carregarEmpresas();
        if (tela === "usuario-empresa") carregarMinhasImpressoras();
    }

    // ---------- navegação entre telas sem regra de negócio ----------
    // qualquer elemento com data-tela="sobre-nos | suporte | inicio" troca de tela
    function irPara(tela) {
        if (tela === "inicio") {
            // logado: volta para a área do perfil; deslogado: tela de login
            if (Sessao.usuario()) abrirAreaDoUsuario();
            else mostrarTela("login");
            return;
        }
        mostrarTela(tela);
    }

    document.addEventListener("click", (e) => {
        const link = e.composedPath().find(
            (el) => el.dataset && el.dataset.tela
        );
        if (link) {
            e.preventDefault();
            irPara(link.dataset.tela);
        }
    });

    // ---------- sair ----------
    function sair(mensagem) {
        Sessao.limpar();
        mostrarTela("login");
        if (mensagem) mostrarErro(mensagem);
    }

    // ---------- envio do formulário ----------
    formLogin.addEventListener("submit", async (event) => {
        event.preventDefault();
        limparErros();

        const campoEmail = formLogin.elements["email"];
        const campoSenha = formLogin.elements["senha"];
        const email = campoEmail.value.trim();
        const senha = campoSenha.value;

        let valido = true;
        if (!email) {
            marcarInvalido(campoEmail, "Informe o e-mail.");
            valido = false;
        }
        if (!senha) {
            marcarInvalido(campoSenha, "Informe a senha.");
            valido = false;
        }
        if (!valido) return;

        const botao = formLogin.querySelector("button[type='submit']");
        botao.disabled = true;

        try {
            const resultado = await entrar(email, senha);

            if (!resultado.ok) {
                mostrarErro(resultado.status === 401
                    ? "E-mail ou senha incorretos."
                    : mensagemDeErro(resultado));
                console.error("Erro no login:", resultado.status, resultado.corpo);
                return;
            }

            Sessao.salvar(resultado.corpo.token, resultado.corpo.user);
            formLogin.reset();
            abrirAreaDoUsuario();
        } finally {
            botao.disabled = false;
        }
    });

    // ---------- reabrir a sessão ao recarregar a página ----------
    async function restaurarSessao() {
        const sessao = Sessao.ler();
        if (!sessao || !sessao.token || !sessao.usuario) return;

        // confirma, pelo GET /users/<id>, que o token ainda vale e a conta ainda existe
        const resultado = await buscarUsuario(sessao.usuario.id);

        if (resultado.ok) {
            abrirAreaDoUsuario();
        } else if (resultado.status === 404) {
            Sessao.limpar();       // a conta não existe mais
        }
        // 401 já foi tratado pelo api.js; sem rede, a sessão fica guardada
    }

    // ---------- eventos de logout ----------
    document.addEventListener("hc:sessao-expirada", () => sair("Sua sessão expirou. Entre novamente."));
    document.addEventListener("hc:sair", () => sair());

    // botão "Sair" (qualquer elemento com data-acao="sair", inclusive dentro da sidebar)
    document.addEventListener("click", (e) => {
        const botaoSair = e.composedPath().find(
            (el) => el.matches && el.matches('[data-acao="sair"]')
        );
        if (botaoSair) {
            e.preventDefault();
            sair();
        }
    });

    window.addEventListener("load", restaurarSessao);

    window.mostrarTela = mostrarTela;
    window.irPara = irPara;
    window.sair = () => sair();
})();